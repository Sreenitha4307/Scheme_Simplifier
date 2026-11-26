import pandas as pd

df = pd.read_csv("../dataset/schemes/indian_government_schemes.csv")

print("TOTAL SCHEMES:", len(df))

print("\nDUPLICATE SCHEMES:")
print(df["name"].duplicated().sum())

print("\nMISSING VALUES:")
print(df.isnull().sum())

print("\nAVAILABLE CATEGORIES:")
print(df["category"].value_counts().head(15))

print("\nSTATE DISTRIBUTION:")
print(df["state"].value_counts().head(15))

print("\nKARNATAKA SCHEMES:")
karnataka = df[df["state"].str.contains("Karnataka", case=False, na=False)]
print("Total:", len(karnataka))
print(karnataka[["name", "category"]].head(10).to_string(index=False))