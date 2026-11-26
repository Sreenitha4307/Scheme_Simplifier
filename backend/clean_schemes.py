import pandas as pd

input_file = "../dataset/schemes/indian_government_schemes.csv"
output_file = "../dataset/schemes/cleaned_schemes.csv"

df = pd.read_csv(input_file)

df = df.drop_duplicates(subset=["slug"])

text_columns = df.select_dtypes(include=["object"]).columns

for column in text_columns:
    df[column] = df[column].apply(
        lambda x: x.strip() if isinstance(x, str) else x
    )

df["name"] = df["name"].fillna("Unknown Scheme")
df["description"] = df["description"].fillna("Description not available")
df["benefits"] = df["benefits"].fillna("Benefits not specified")
df["eligibility_text"] = df["eligibility_text"].fillna("Eligibility details not available")
df["documents_required"] = df["documents_required"].fillna("Documents not specified")
df["application_process"] = df["application_process"].fillna("Application procedure not available")

df.to_csv(output_file, index=False)

print("DATA CLEANING COMPLETED")
print("Original records:", len(pd.read_csv(input_file)))
print("Cleaned records:", len(df))
print("Saved to:", output_file)

print("\nMissing values after cleaning:")
print(df.isnull().sum())