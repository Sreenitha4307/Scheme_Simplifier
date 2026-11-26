import sqlite3
import json

conn = sqlite3.connect("schemes.db")
cursor = conn.cursor()

fields = [
    "eligibility_gender",
    "eligibility_caste",
    "eligibility_residence",
    "eligibility_state",
    "eligibility_disability",
    "eligibility_bpl"
]

for field in fields:
    print("\n" + "=" * 50)
    print("FIELD:", field)
    print("=" * 50)

    cursor.execute(f"""
        SELECT {field}, COUNT(*)
        FROM schemes
        GROUP BY {field}
        ORDER BY COUNT(*) DESC
        LIMIT 15
    """)

    for value, count in cursor.fetchall():
        print(value, ":", count)

print("\nSAMPLE ELIGIBILITY RECORDS")
print("=" * 50)

cursor.execute("""
    SELECT name, eligibility_text,
           eligibility_age_min, eligibility_age_max,
           eligibility_income_max, eligibility_caste,
           eligibility_state
    FROM schemes
    LIMIT 5
""")

for row in cursor.fetchall():
    print("\nScheme:", row[0])
    print("Eligibility:", row[1])
    print("Minimum age:", row[2])
    print("Maximum age:", row[3])
    print("Income limit:", row[4])
    print("Caste:", row[5])
    print("State:", row[6])

conn.close()