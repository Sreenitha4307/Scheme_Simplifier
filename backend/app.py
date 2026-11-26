import os
import sys
import json
import uuid
import subprocess

from pathlib import Path
from flask import Flask, request, jsonify
from werkzeug.utils import secure_filename

BACKEND_DIR = Path(__file__).resolve().parent
PROJECT_DIR = BACKEND_DIR.parent

DATASET_DIR = PROJECT_DIR / "dataset"
DOCUMENT_FOLDER = DATASET_DIR / "pdfs"

PROFILE_FILE = DATASET_DIR / "citizen_profile.json"
RECOMMENDATIONS_FILE = DATASET_DIR / "scheme_recommendations.json"

DOCUMENT_FOLDER.mkdir(parents=True, exist_ok=True)

os.chdir(BACKEND_DIR)
sys.path.insert(0, str(BACKEND_DIR))

from document_processor import process_documents

app = Flask(__name__)

app.config["MAX_CONTENT_LENGTH"] = 20 * 1024 * 1024


@app.after_request
def add_cors_headers(response):
    response.headers["Access-Control-Allow-Origin"] = "*"
    response.headers["Access-Control-Allow-Headers"] = "Content-Type"
    response.headers["Access-Control-Allow-Methods"] = "GET, POST, OPTIONS"
    return response


def read_json_file(file_path, default=None):

    if default is None:
        default = {}

    if not file_path.exists():
        return default

    try:
        with open(file_path, "r", encoding="utf-8") as file:
            return json.load(file)

    except (json.JSONDecodeError, OSError):
        return default


@app.route("/", methods=["GET"])
def home():

    return jsonify({
        "success": True,
        "message": "Welcome to SchemeSimplify Backend!",
        "available_routes": [
            "/",
            "/health",
            "/upload",
            "/profile",
            "/recommendations"
        ]
    })


@app.route("/health", methods=["GET"])
def health():

    return jsonify({
        "success": True,
        "message": "SchemeSimplify backend is running."
    })


@app.route("/upload", methods=["POST"])
def upload_documents():

    saved_paths = []

    try:

        if "files" not in request.files:
            return jsonify({
                "success": False,
                "message": "No files received."
            }), 400

        uploaded_files = request.files.getlist("files")

        if not uploaded_files:
            return jsonify({
                "success": False,
                "message": "Please select PDF documents."
            }), 400

        for file in uploaded_files:

            if not file or not file.filename:
                continue

            filename = secure_filename(file.filename)

            if not filename or not filename.lower().endswith(".pdf"):
                return jsonify({
                    "success": False,
                    "message": "Only PDF documents are supported."
                }), 400

            unique_filename = f"{uuid.uuid4().hex}_{filename}"

            save_path = DOCUMENT_FOLDER / unique_filename

            file.save(save_path)

            saved_paths.append(save_path)

        if not saved_paths:
            return jsonify({
                "success": False,
                "message": "No valid PDF documents were uploaded."
            }), 400

        print("\n========== DOCUMENT UPLOAD ==========")

        for path in saved_paths:
            print("Uploaded:", path.name)

        print("\n========== DOCUMENT PROCESSING ==========")

        profile = process_documents(saved_paths)

        if not PROFILE_FILE.exists():
            raise Exception("Citizen profile was not generated.")

        print("\n========== ELIGIBILITY ASSESSMENT ==========")

        engine_path = BACKEND_DIR / "eligibility_engine.py"

        if not engine_path.exists():
            raise Exception("eligibility_engine.py was not found.")

        result = subprocess.run(
            [sys.executable, str(engine_path)],
            cwd=str(BACKEND_DIR),
            capture_output=True,
            text=True,
            timeout=600
        )

        print(result.stdout)

        if result.returncode != 0:
            print(result.stderr)

            raise Exception(
                "Eligibility engine failed. Check the backend terminal."
            )

        return jsonify({
            "success": True,
            "message": "Documents uploaded and analyzed successfully.",
            "uploaded_files": [path.name for path in saved_paths],
            "profile": profile
        })

    except subprocess.TimeoutExpired:

        return jsonify({
            "success": False,
            "message": "Document analysis took too long."
        }), 500

    except Exception as error:

        print("ERROR:", str(error))

        return jsonify({
            "success": False,
            "message": str(error)
        }), 500


@app.route("/profile", methods=["GET"])
def get_profile():

    profile = read_json_file(
        PROFILE_FILE,
        {}
    )

    return jsonify(profile)


@app.route("/recommendations", methods=["GET"])
def get_recommendations():

    recommendations = read_json_file(
        RECOMMENDATIONS_FILE,
        []
    )

    if isinstance(recommendations, dict):
        recommendations = recommendations.get(
            "recommendations", []
        )

    return jsonify(recommendations)


@app.errorhandler(413)
def file_too_large(error):

    return jsonify({
        "success": False,
        "message": "Upload size exceeds the 20 MB limit."
    }), 413


if __name__ == "__main__":

    print("\n======================================")
    print("       SCHEMESIMPLIFY BACKEND")
    print("======================================")
    print("Backend directory:", BACKEND_DIR)
    print("Dataset directory:", DATASET_DIR)
    print("Server: http://127.0.0.1:5000")
    print("======================================\n")

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=True
    )