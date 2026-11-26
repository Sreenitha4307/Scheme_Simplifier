import sqlite3
import json
from pathlib import Path

DATABASE_PATH = Path("schemes.db")
RECOMMENDATIONS_PATH = Path("../dataset/scheme_recommendations.json")

with open(RECOMMENDATIONS_PATH, "r", encoding="utf-8") as file:
    data = json.load(file)

if isinstance(data, list):
    recommendations = data
else:
    recommendations = data.get("recommendations", [])

missing_schemes = [
    scheme for scheme in recommendations
    if scheme.get("status") == "More Information Required"
]

connection = sqlite3.connect(DATABASE_PATH)
cursor = connection.cursor()

print("\n========== SCHEME ELIGIBILITY CONDITIONS ==========")

for index, scheme in enumerate(missing_schemes, 1):

    name = scheme["scheme_name"]

    cursor.execute(
        "SELECT eligibility_text FROM schemes WHERE name = ?",
        (name,)
    )

    result = cursor.fetchone()

    print("\n" + "=" * 80)
    print(f"{index}. {name}")
    print("=" * 80)

    if result and result[0]:
        print(result[0])
    else:
        print("Eligibility information not available.")

connection.close()