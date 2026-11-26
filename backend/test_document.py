from pdf_extractor import extract_text_from_pdf
from document_classifier import classify_document

pdf_path = "../dataset/pdfs/sample.pdf"

print("Extracting text from PDF...")

text = extract_text_from_pdf(pdf_path)

print("\nExtracted Text:")
print(text)

print("\nClassifying Document...")

document_type = classify_document(text)

print("\n========== CLASSIFICATION RESULT ==========")
print("Document Type:", document_type)
print("===========================================")