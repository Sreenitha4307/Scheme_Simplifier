import pymupdf as fitz
import pytesseract
from PIL import Image
from pathlib import Path

pytesseract.pytesseract.tesseract_cmd = (
    r"C:\Program Files\Tesseract-OCR\tesseract.exe"
)


def extract_text_from_pdf(pdf_path):

    pdf_path = Path(pdf_path)

    if not pdf_path.exists():
        raise FileNotFoundError(f"PDF not found: {pdf_path}")

    document = fitz.open(pdf_path)
    extracted_text = []

    for page_number, page in enumerate(document):

        text = page.get_text().strip()

        if len(text) < 30:

            print(f"Applying OCR on page {page_number + 1}")

            pix = page.get_pixmap(
                matrix=fitz.Matrix(2, 2),
                alpha=False
            )

            image = Image.frombytes(
                "RGB",
                [pix.width, pix.height],
                pix.samples
            )

            text = pytesseract.image_to_string(image)

        extracted_text.append(text)

    document.close()

    return "\n".join(extracted_text)


if __name__ == "__main__":

    pdf_path = input("Enter PDF path: ")

    text = extract_text_from_pdf(pdf_path)

    print("\nPDF TEXT EXTRACTION COMPLETED")
    print("\nExtracted Text:\n")
    print(text)

    print("\nTotal Characters:", len(text))