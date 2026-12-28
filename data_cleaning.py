import pandas as pd
from pathlib import Path

# ---------- 1. Import ----------
folder = Path(__file__).parent   # folder containing this script
df = pd.read_csv(folder / "raw_sales_data.csv")

# ---------- 2. Inspect ----------
print("Shape (rows, columns):", df.shape)
print("\nFirst 5 rows:\n", df.head())
print()
df.info()
print("\nSummary:\n", df.describe(include="all"))

# ---------- 3. Identify problems ----------
print("\nMissing values:\n", df.isnull().sum())
print("\nDuplicate rows:", df.duplicated().sum())
for col in ["city", "product", "quantity", "price"]:
    print(f"\nUnique values in {col}:", df[col].unique())

# ---------- 4. Clean ----------
clean = df.copy()

# Text: trim spaces and use one capitalisation style
for col in ["customer_name", "city", "product"]:
    clean[col] = clean[col].str.strip().str.title()
clean["city"] = clean["city"].replace({"Bombay": "Mumbai"})

# Duplicates
clean = clean.drop_duplicates()

# Data types: invalid entries become NaN / NaT
clean["price"] = pd.to_numeric(
    clean["price"].astype(str).str.replace("[₹,]", "", regex=True), errors="coerce")
clean["quantity"] = pd.to_numeric(clean["quantity"], errors="coerce")
clean.loc[clean["quantity"] <= 0, "quantity"] = float("nan")

# Dates come in two formats, so parse each one explicitly
iso = pd.to_datetime(clean["order_date"], format="%Y-%m-%d", errors="coerce")
dmy = pd.to_datetime(clean["order_date"], format="%d/%m/%Y", errors="coerce")
clean["order_date"] = iso.fillna(dmy)

# Emails that are not valid become missing
valid = clean["email"].str.match(r"^[\w.+-]+@[\w-]+\.\w+$", na=False)
clean["email"] = clean["email"].where(valid)

# Handle nulls
clean["customer_name"] = clean["customer_name"].fillna("Unknown")
clean["city"] = clean["city"].fillna("Unknown")
clean["email"] = clean["email"].fillna("Not Provided")
clean["quantity"] = clean["quantity"].fillna(clean["quantity"].median()).round().astype(int)
# Fill price using the typical price of the same product
clean["price"] = clean["price"].fillna(
    clean.groupby("product")["price"].transform("median"))
clean["price"] = clean["price"].fillna(clean["price"].median())
# Dates are not guessed: missing ones stay empty (NaT)

# ---------- 5. Prepare for analysis ----------
clean["total_amount"] = clean["quantity"] * clean["price"]
clean["month"] = clean["order_date"].dt.month_name()
clean = clean.sort_values("order_id").reset_index(drop=True)

# ---------- 6. Verify and save ----------
print("\n===== AFTER CLEANING =====")
print("Shape:", clean.shape)
print("Missing values:\n", clean.isnull().sum())
print("Duplicate order IDs:", clean["order_id"].duplicated().sum())
print("\nData types:\n", clean.dtypes)
print("\n", clean.to_string())

clean.to_csv(folder / "cleaned_sales_data.csv", index=False)
print("\nSaved cleaned_sales_data.csv")