import sqlite3
from collections import Counter

DATABASE_PATH = "schemes.db"

connection = sqlite3.connect(DATABASE_PATH)
connection.row_factory = sqlite3.Row

cursor = connection.cursor()

cursor.execute("""
    SELECT name, beneficiary_type, eligibility_text
    FROM schemes
""")

schemes = cursor.fetchall()

print("\n========== BENEFICIARY TYPE DISTRIBUTION ==========\n")

beneficiary_counts = Counter()

for scheme in schemes:
    beneficiary = scheme["beneficiary_type"]

    if beneficiary:
        beneficiary_counts[beneficiary.strip()] += 1
    else:
        beneficiary_counts["Not Available"] += 1

for beneficiary, count in beneficiary_counts.most_common(30):
    print(f"{beneficiary}: {count}")

print("\n========== SAMPLE SCHEME DETAILS ==========\n")

for index, scheme in enumerate(schemes[:30], 1):

    print(f"\n{index}. {scheme['name']}")

    print("Beneficiary Type:", scheme["beneficiary_type"])

    print("Eligibility:", scheme["eligibility_text"])

connection.close()