import sqlite3
import inspect
import eligibility_engine

connection = sqlite3.connect("schemes.db")
connection.row_factory = sqlite3.Row

scheme = connection.execute(
    "SELECT * FROM schemes WHERE name LIKE ? LIMIT 1",
    ("%Agri-Clinics%",)
).fetchone()

print("DETECTOR MODULE LOCATION:")
print(eligibility_engine.__file__)

print("\nACTUAL DETECTOR FUNCTION:")
print(inspect.getsource(
    eligibility_engine.detect_additional_requirements
))

print("\nDETECTOR OUTPUT:")
print(
    eligibility_engine.detect_additional_requirements(
        scheme["eligibility_text"]
    )
)

connection.close()