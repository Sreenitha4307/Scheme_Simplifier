import sqlite3
from pathlib import Path


DATABASE_PATH = Path("schemes.db")

SCHEME_NAMES = [
    "“Ishan Uday” Special Scholarship Scheme For North Eastern Region",
    "Assistance to Training Institutions Scheme",
    "Award Winning Tiatr Festival",
    "Certification Program for Goan IT Professionals"
]


def inspect():

    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row

    cursor = connection.cursor()

    for name in SCHEME_NAMES:

        cursor.execute("""
            SELECT name, eligibility_text
            FROM schemes
            WHERE name = ?
        """, (name,))

        row = cursor.fetchone()

        if not row:

            print("\nSCHEME NOT FOUND:", name)

            continue

        print("\n" + "=" * 100)
        print("SCHEME:", row["name"])
        print("=" * 100)

        print("\nORIGINAL ELIGIBILITY TEXT:\n")

        print(row["eligibility_text"])

    connection.close()


if __name__ == "__main__":
    inspect()