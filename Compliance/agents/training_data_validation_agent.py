import pandas as pd

file_path = "data/tax_training_7000.csv"

data = pd.read_csv(file_path)

print("Training Data Validation Agent Started!")
print()

print("Total records:", len(data))
print("Total columns:", len(data.columns))
print()

print("Columns:")
print(data.columns.tolist())
print()

print("Missing values:")
print(data.isnull().sum())
print()

print("Duplicate records:", data.duplicated().sum())
print()

print("Number of categories:")
print(data["Tax Category"].nunique())
print()

print("Records per category:")
print(data["Tax Category"].value_counts())
print()

print("Minimum records in a category:",
      data["Tax Category"].value_counts().min())

print("Maximum records in a category:",
      data["Tax Category"].value_counts().max())

print()

print("Sample training records:")
print(data.sample(20, random_state=42).to_string(index=False))

print()

print("Validation completed.")