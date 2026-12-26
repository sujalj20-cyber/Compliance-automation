import pandas as pd
import random

# ---------------------------------------------------------
# RANDOM SEED
# ---------------------------------------------------------
# Keeps the generated dataset reproducible.
random.seed(42)


# ---------------------------------------------------------
# TAX CATEGORIES AND TRAINING PHRASES
# ---------------------------------------------------------

categories = {

    # -----------------------------------------------------
    # 1. TDS
    # -----------------------------------------------------
    "TDS": [
        "TDS deducted by employer",
        "tax deducted from salary",
        "TDS deduction by employer",
        "tax deducted at source from salary",
        "employer deducted TDS",
        "TDS deducted from monthly salary",
        "salary TDS deduction",
        "TDS credit received from employer",
        "TDS amount deducted by company",
        "tax withheld by employer",
        "TDS deducted from employment income",
        "tax deducted by company from salary",
        "TDS shown in salary statement",
        "TDS withheld from monthly pay",
        "income tax deducted by employer"
    ],


    # -----------------------------------------------------
    # 2. CAPITAL GAINS
    # -----------------------------------------------------
    "Capital Gains": [
        "capital gain on shares sold",
        "profit from sale of shares",
        "gain from selling equity shares",
        "profit earned from stocks",
        "capital gain from equity",
        "profit from sale of stocks",
        "shares sold at a profit",
        "equity capital gain",
        "capital profit from shares",
        "gain from stock sale",
        "profit from selling listed shares",
        "capital gain from stock transaction",
        "gain on sale of equity",
        "profit earned from sale of securities",
        "capital gain from shares sold"
    ],


    # -----------------------------------------------------
    # 3. ADVANCE TAX
    # -----------------------------------------------------
    "Advance Tax": [
        "advance tax paid",
        "advance income tax payment",
        "income tax paid in advance",
        "advance tax installment paid",
        "advance tax payment",
        "advance income tax installment",
        "tax payment made in advance",
        "advance tax deposited",
        "income tax advance payment",
        "advance tax challan payment",
        "advance tax installment deposited",
        "income tax advance installment",
        "advance tax paid through challan",
        "tax paid as advance tax",
        "advance income tax deposited"
    ],


    # -----------------------------------------------------
    # 4. HOUSE PROPERTY
    # -----------------------------------------------------
    "House Property": [
        "rent received from property",
        "rental income received",
        "house rent received",
        "income from rented property",
        "rental income from house",
        "property rent received",
        "monthly rent received",
        "residential property income",
        "income from house property",
        "rent received from tenant",
        "rent received from residential property",
        "rental income from house",
        "income received from rented property",
        "monthly rent received from tenant",
        "property rental income",
        "rent received from house property",
        "rental income received from property",
        "house rent received from tenant",
        "income from rented house",
        "rent received from residential house",
        "rental earnings from property",
        "income earned from letting out property",
        "rent collected from tenant",
        "residential house rental income",
        "property let out for rent"
    ],


    # -----------------------------------------------------
    # 5. OTHER / UNCLASSIFIED
    # -----------------------------------------------------
    "Other / Unclassified": [
        "miscellaneous payment",
        "misc payment",
        "other payment",
        "miscellaneous transaction",
        "other financial transaction",
        "unclassified payment",
        "general payment",
        "other miscellaneous expense",
        "miscellaneous financial entry",
        "other transaction",
        "general financial entry",
        "miscellaneous account transaction",
        "uncategorized financial transaction",
        "other miscellaneous payment",
        "unknown financial entry"
    ],


    # -----------------------------------------------------
    # 6. 80G DONATION
    # -----------------------------------------------------
    "80G Donation": [
        "donation to PM relief fund 80G",
        "donation eligible under 80G",
        "charitable donation under 80G",
        "donation to approved charity",
        "charitable contribution",
        "donation eligible for 80G deduction",
        "charitable donation payment",
        "donation made to relief fund",
        "eligible charitable donation",
        "donation under section 80G",
        "charity contribution eligible for deduction",
        "80G charitable contribution",
        "donation claimed under section 80G",
        "eligible donation under 80G",
        "charitable payment qualifying for 80G"
    ],


    # -----------------------------------------------------
    # 7. 80D MEDICAL INSURANCE
    # -----------------------------------------------------
    "80D Medical Insurance": [
        "medical insurance premium 80D",
        "health insurance premium under 80D",
        "medical insurance payment",
        "health insurance premium paid",
        "medical insurance deduction",
        "health insurance payment under 80D",
        "medical policy premium",
        "health insurance deduction under 80D",
        "medical insurance premium payment",
        "insurance premium under section 80D",
        "health policy payment eligible under 80D",
        "80D medical insurance deduction",
        "medical insurance expense claimed under 80D",
        "health insurance premium eligible for deduction",
        "insurance payment qualifying for 80D"
    ],


    # -----------------------------------------------------
    # 8. 80C LIC
    # -----------------------------------------------------
    "80C LIC": [
        "LIC premium paid 80C",
        "life insurance premium under 80C",
        "LIC premium payment",
        "life insurance payment",
        "insurance premium eligible under 80C",
        "LIC policy premium",
        "life insurance premium payment",
        "LIC investment under 80C",
        "insurance payment under section 80C",
        "LIC contribution eligible for 80C",
        "LIC premium claimed under 80C",
        "life insurance contribution under 80C",
        "LIC deduction under section 80C",
        "insurance premium deduction under 80C",
        "LIC payment qualifying for 80C"
    ],


    # -----------------------------------------------------
    # 9. 80C PPF
    # -----------------------------------------------------
    "80C PPF": [
        "PPF contribution 80C",
        "PPF investment under 80C",
        "public provident fund contribution",
        "amount invested in PPF",
        "PPF payment under section 80C",
        "PPF investment",
        "public provident fund payment",
        "PPF contribution eligible under 80C",
        "investment in public provident fund",
        "PPF deposit under 80C",
        "PPF contribution claimed under 80C",
        "public provident fund investment under 80C",
        "PPF deduction under section 80C",
        "PPF deposit eligible for 80C",
        "investment qualifying for 80C through PPF"
    ],


    # -----------------------------------------------------
    # 10. OTHER SOURCES - FD INTEREST
    # -----------------------------------------------------
    "Other Sources - FD Interest": [
        "fixed deposit interest",
        "interest earned from fixed deposit",
        "FD interest income",
        "fixed deposit interest received",
        "interest credited on FD",
        "bank fixed deposit interest",
        "interest income from FD",
        "fixed deposit earnings",
        "interest received from bank FD",
        "FD interest payment",
        "interest income from fixed deposit",
        "bank FD interest received",
        "fixed deposit interest credited",
        "interest earned on bank fixed deposit",
        "FD income reported"
    ],


    # -----------------------------------------------------
    # 11. BUSINESS / PROFESSION
    # -----------------------------------------------------
    "Business / Profession": [
        "freelance professional fee received",
        "freelance income received",
        "professional consulting income",
        "consultancy fee received",
        "professional service income",
        "freelance payment received",
        "consulting income",
        "professional fee income",
        "independent professional income",
        "freelance service payment",
        "income from freelance work",
        "professional earnings received",
        "consultancy income earned",
        "business professional income",
        "income from professional services"
    ],


    # -----------------------------------------------------
    # 12. OTHER SOURCES - SAVINGS INTEREST
    # -----------------------------------------------------
    # IMPORTANT:
    # These examples emphasize reporting as other income.
    # Generic 80TTA-style deduction wording is avoided.
    # -----------------------------------------------------
    "Other Sources - Savings Interest": [
        "interest income reported under other sources",
        "savings interest disclosed as other income",
        "bank savings interest reported as taxable income",
        "savings account interest included in other sources",
        "interest income from savings reported in return",
        "bank interest shown under income from other sources",
        "savings interest declared as other income",
        "interest from bank savings included in taxable income",
        "regular savings interest reported as other income",
        "savings interest income disclosed in tax return",
        "interest income classified under other sources",
        "savings interest reported as other income",
        "bank interest declared under other sources",
        "savings interest included in taxable income",
        "interest income disclosed in the income tax return",
        "bank savings interest reported as other income",
        "savings interest shown under other income",
        "interest from bank account reported as other income",
        "taxable savings interest income reported",
        "bank interest income disclosed in tax return"
    ],


    # -----------------------------------------------------
    # 13. SALARY
    # -----------------------------------------------------
    "Salary": [
        "monthly salary received from employer",
        "salary credited by employer",
        "employment income received",
        "basic pay credited to bank account",
        "monthly wages received",
        "income from employment",
        "salary payment received",
        "pay credited into account",
        "employee compensation received",
        "annual employment income",
        "monthly basic salary credited",
        "salary income received from company",
        "regular employment earnings",
        "salary credited for the month",
        "income received from employer",
        "monthly remuneration received",
        "employee salary payment",
        "basic salary received",
        "employment salary credited",
        "salary earnings from employment",
        "gross salary received",
        "salary income credited to bank",
        "monthly pay received from employer",
        "income from salaried employment",
        "salary payment credited by company",
        "employment compensation credited",
        "salary received during financial year",
        "payroll income received",
        "regular salary income",
        "income earned through employment"
    ],


    # -----------------------------------------------------
    # 14. SALARY - HRA
    # -----------------------------------------------------
    # IMPORTANT:
    # HRA is separated from normal Salary.
    # These phrases strongly indicate HRA as part of salary.
    # -----------------------------------------------------
    "Salary - HRA": [
        "house rent allowance received with salary",
        "HRA received from employer",
        "HRA included in monthly salary",
        "house rent allowance included in salary",
        "HRA component of salary",
        "HRA received as part of salary package",
        "house rent allowance paid by employer",
        "HRA allowance credited with salary",
        "salary including house rent allowance",
        "HRA shown in salary slip",
        "house rent allowance received from company",
        "HRA component included in compensation",
        "house rent allowance in monthly compensation",
        "HRA received as employment allowance",
        "house rent allowance credited by employer",
        "HRA amount included in salary",
        "HRA received during financial year",
        "house rent allowance from employer",
        "HRA paid along with monthly salary",
        "salary package includes HRA",
        "HRA mentioned in employee salary",
        "house rent allowance shown in payroll",
        "HRA received with monthly pay",
        "employee house rent allowance",
        "HRA allowance received from company",
        "house rent allowance as part of compensation",
        "HRA credited to employee account",
        "monthly salary includes HRA",
        "HRA benefit received from employer",
        "house rent allowance received as salary component"
    ],


    # -----------------------------------------------------
    # 15. 80TTA SAVINGS INTEREST
    # -----------------------------------------------------
    # Contains:
    # - Explicit 80TTA examples
    # - Deduction examples
    # - Some generic savings-interest examples
    # This helps the model handle unseen descriptions.
    # -----------------------------------------------------
    "80TTA Savings Interest": [
        "interest eligible for deduction under section 80TTA",
        "savings account interest claimed under 80TTA",
        "savings bank interest eligible under section 80TTA",
        "80TTA deduction on savings account interest",
        "interest from savings account eligible for 80TTA",
        "deduction claimed for savings interest under 80TTA",
        "section 80TTA savings interest deduction",
        "savings interest qualifying for 80TTA",
        "eligible savings interest under section 80TTA",
        "80TTA eligible interest income",
        "savings account interest deduction under section 80TTA",
        "interest income eligible for 80TTA deduction",
        "claim for deduction under 80TTA on savings interest",
        "savings bank interest reported for 80TTA deduction",
        "80TTA deduction claimed on bank savings interest",
        "interest earned on savings account eligible under 80TTA",
        "savings interest amount eligible for section 80TTA",
        "section 80TTA deduction for bank interest",
        "savings account interest qualifying for deduction under 80TTA",
        "80TTA savings interest deduction claimed",
        "deduction for interest earned on savings bank account",
        "eligible deduction on savings account interest",
        "savings interest reported under section 80TTA",
        "bank savings interest claimed as 80TTA deduction",
        "interest from savings deposit eligible for 80TTA",
        "section 80TTA benefit claimed on savings interest",
        "deductible savings bank interest under 80TTA",
        "80TTA claim for savings account interest",
        "interest deduction available under section 80TTA",
        "savings account interest eligible for tax deduction",
        "savings interest eligible under 80TTA",
        "savings bank interest eligible for 80TTA",
        "interest income claimed under 80TTA",
        "savings interest deduction under 80TTA",
        "savings account interest qualifying for 80TTA",
        "80TTA deduction on savings interest",
        "interest from savings account eligible under 80TTA",
        "savings bank interest claimed under section 80TTA",
        "eligible savings interest under section 80TTA",
        "80TTA eligible savings interest income",

        # Generic variations for unseen transactions
        "interest earned on savings bank account",
        "savings bank interest earned during the year",
        "interest received from savings bank account",
        "savings account interest earned",
        "interest income from savings bank account",
        "bank savings interest received during the year",
        "interest earned on bank savings account",
        "savings account bank interest income",
        "interest received on savings deposit account",
        "savings bank interest income"
    ]
}


# ---------------------------------------------------------
# PREFIXES AND SUFFIXES
# ---------------------------------------------------------

prefixes = [
    "",
    "monthly",
    "annual",
    "bank",
    "employee",
    "company",
    "personal",
    "received",
    "paid",
    "declared",
    "reported"
]


suffixes = [
    "",
    "payment",
    "income",
    "amount",
    "transaction",
    "entry",
    "received",
    "paid",
    "reported"
]


# ---------------------------------------------------------
# TARGET NUMBER OF RECORDS
# ---------------------------------------------------------

target_rows = 7000


# ---------------------------------------------------------
# GENERATE RECORDS
# ---------------------------------------------------------

records = []

category_names = list(categories.keys())

while len(records) < target_rows:

    # Select a random tax category
    category = random.choice(category_names)

    # Select a base transaction description
    base_text = random.choice(categories[category])

    # Randomly select prefix and suffix
    prefix = random.choice(prefixes)
    suffix = random.choice(suffixes)

    parts = []

    # Add prefix when available
    if prefix:
        parts.append(prefix)

    # Add main transaction description
    parts.append(base_text)

    # Add suffix only if it is not already present
    if suffix and suffix.lower() not in base_text.lower():
        parts.append(suffix)

    # Create final transaction description
    text = " ".join(parts)

    records.append({
        "Particulars": text,
        "Tax Category": category
    })


# ---------------------------------------------------------
# CREATE DATAFRAME
# ---------------------------------------------------------

data = pd.DataFrame(records)


# ---------------------------------------------------------
# REMOVE DUPLICATES
# ---------------------------------------------------------

data = data.drop_duplicates()


# ---------------------------------------------------------
# KEEP GENERATING UNTIL WE HAVE 7,000 UNIQUE RECORDS
# ---------------------------------------------------------

while len(data) < target_rows:

    category = random.choice(category_names)

    base_text = random.choice(categories[category])

    prefix = random.choice(prefixes)
    suffix = random.choice(suffixes)

    parts = []

    if prefix:
        parts.append(prefix)

    parts.append(base_text)

    if suffix and suffix.lower() not in base_text.lower():
        parts.append(suffix)

    text = " ".join(parts)

    new_row = pd.DataFrame([{
        "Particulars": text,
        "Tax Category": category
    }])

    data = pd.concat(
        [data, new_row],
        ignore_index=True
    )

    data = data.drop_duplicates()


# ---------------------------------------------------------
# RANDOMIZE FINAL DATASET
# ---------------------------------------------------------

data = data.sample(
    n=target_rows,
    random_state=42
).reset_index(drop=True)


# ---------------------------------------------------------
# SAVE DATASET
# ---------------------------------------------------------

data.to_csv(
    "data/tax_training_7000.csv",
    index=False
)


# ---------------------------------------------------------
# DISPLAY RESULTS
# ---------------------------------------------------------

print("Training dataset generated successfully!")
print()

print("Total records:", len(data))
print("Total categories:", data["Tax Category"].nunique())
print()

print("Records per category:")
print(data["Tax Category"].value_counts())

print()

print("Duplicate records:", data.duplicated().sum())

print()

print("Missing Particulars:", data["Particulars"].isna().sum())
print("Missing Tax Category:", data["Tax Category"].isna().sum())

print()

print("Saved to:")
print("data/tax_training_7000.csv")