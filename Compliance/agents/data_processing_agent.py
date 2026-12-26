import pandas as pd
import re

file_path = "data/dummy_itr_raw.csv"

data = pd.read_csv(file_path)

print("Data Processing Agent Started!")
print()

print("Original records:", len(data))
print()

data["Particulars"] = data["Particulars"].astype(str).str.strip()

data["Amount"] = pd.to_numeric(data["Amount"], errors="coerce")

data["Date"] = pd.to_datetime(data["Date"], errors="coerce")

data["PAN"] = data["PAN"].astype(str).str.strip().str.upper()

data["Financial Year"] = data["Financial Year"].astype(str).str.strip()

data["Missing_Particulars"] = data["Particulars"].eq("")

data["Missing_Amount"] = data["Amount"].isna()

data["Missing_Date"] = data["Date"].isna()

data["Missing_PAN"] = data["PAN"].eq("") | data["PAN"].eq("NAN")

pan_pattern = r"^[A-Z]{5}[0-9]{4}[A-Z]$"

data["Invalid_PAN"] = ~data["PAN"].str.match(pan_pattern, na=False)

data["Duplicate_Record"] = data.duplicated(
    subset=["PAN", "Particulars", "Amount", "Date"],
    keep=False
)

data["Data_Quality_Issue"] = (
    data["Missing_Particulars"]
    | data["Missing_Amount"]
    | data["Missing_Date"]
    | data["Missing_PAN"]
    | data["Invalid_PAN"]
    | data["Duplicate_Record"]
)

def identify_issue(row):

    issues = []

    if row["Missing_Particulars"]:
        issues.append("Missing Particulars")

    if row["Missing_Amount"]:
        issues.append("Missing Amount")

    if row["Missing_Date"]:
        issues.append("Missing Date")

    if row["Missing_PAN"]:
        issues.append("Missing PAN")

    if row["Invalid_PAN"]:
        issues.append("Invalid PAN")

    if row["Duplicate_Record"]:
        issues.append("Duplicate Transaction")

    if len(issues) == 0:
        return "No Issue"

    return ", ".join(issues)


data["Issue_Type"] = data.apply(identify_issue, axis=1)

print("Missing values:")
print(data.isnull().sum())
print()

print("Data quality summary:")
print("Missing particulars:", data["Missing_Particulars"].sum())
print("Missing amount:", data["Missing_Amount"].sum())
print("Missing date:", data["Missing_Date"].sum())
print("Missing PAN:", data["Missing_PAN"].sum())
print("Invalid PAN:", data["Invalid_PAN"].sum())
print("Duplicate records:", data["Duplicate_Record"].sum())
print("Total records requiring review:", data["Data_Quality_Issue"].sum())
print()

data.to_csv("data/cleaned_client_data.csv", index=False)

quality_report = data[
    data["Data_Quality_Issue"] == True
]

quality_report.to_csv(
    "data/data_quality_report.csv",
    index=False
)

print("Cleaned data saved successfully.")
print("Data quality report saved successfully.")