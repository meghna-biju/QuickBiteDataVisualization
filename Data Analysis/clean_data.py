import pandas as pd
import re
from pathlib import Path

# Project directories
BASE_DIR = Path(__file__).resolve().parent.parent

RAW_FILE = BASE_DIR / "orders_raw.csv"
CLEAN_FILE = BASE_DIR / "orders_clean.csv"

def clean_phone(number):
    if pd.isna(number):
        return None
    number = str(number).strip()
    if number.upper() in {"", "N/A", "NA", "NONE", "NULL", "NAN"}:
        return None
    # Handle phone values serialized as floating-point numbers.
    if re.fullmatch(r"\\d+\\.0", number):
        number = number[:-2]
    number = re.sub(r"[\\s()\\-]", "", number)
    if number.startswith("+91"):
        number = number[3:]
    elif number.startswith("91") and len(number) == 12:
        number = number[2:]
    elif number.startswith("0") and len(number) == 11:
        number = number[1:]

    if re.fullmatch(r"\\d{10}", number) and number != "0000000000":
        return number
    return None

def clean_data():

    df = pd.read_csv(RAW_FILE, dtype={"phone": "string"})

    print("Original dataset shape:", df.shape)

    # Remove whitespace from column names
    df.columns = df.columns.str.strip()

    # Remove completely identical rows
    df = df.drop_duplicates()

    # Remove duplicate order IDs, keeping the first occurrence
    df = df.drop_duplicates(subset=["order_id"], keep="first")

    print("After duplicate removal:", df.shape)


    # Handle three different date formats
    dates = df["order_date"].astype(str).str.strip()

    iso = dates.str.match(r"^\d{4}-\d{2}-\d{2}$")
    slash = dates.str.match(r"^\d{2}/\d{2}/\d{4}$")
    text = dates.str.match(r"^\d{2}-[A-Za-z]{3}-\d{4}$")

    parsed_dates = pd.Series(
        pd.NaT, index=df.index, dtype="datetime64[ns]"
    )

    parsed_dates.loc[iso] = pd.to_datetime(
        dates.loc[iso], format="%Y-%m-%d", errors="coerce"
    )

    parsed_dates.loc[slash] = pd.to_datetime(
        dates.loc[slash], format="%d/%m/%Y", errors="coerce"
    )

    parsed_dates.loc[text] = pd.to_datetime(
        dates.loc[text], format="%d-%b-%Y", errors="coerce"
    )

    df["order_date"] = parsed_dates

    # Keep orders from 2025 only
    df = df[
        df["order_date"].notna()
        & (df["order_date"].dt.year == 2025)
    ]


    # Standardize city names
    city_mapping = {
        "bangalore": "Bengaluru",
        "bengaluru": "Bengaluru",
        "bombay": "Mumbai",
        "mumbai": "Mumbai",
        "new delhi": "Delhi",
        "delhi": "Delhi",
        "hyd": "Hyderabad",
        "hyderabad": "Hyderabad",
        "chennai": "Chennai",
        "pune": "Pune"
    }

    df["city"] = (
        df["city"].astype(str).str.strip().str.lower()
        .map(city_mapping)
    )

    # Standardize category names
    df["category"] = (
        df["category"].astype(str).str.strip().str.title()
    )


    df["payment_method"] = (
        df["payment_method"].str.strip().str.upper()
    )

    df["payment_method"] = df["payment_method"].replace({
        "NAN": None,
        "": None
    })

    df["order_status"] = (
        df["order_status"].str.strip().str.lower()
        .replace({
            "delivered": "Delivered",
            "cancelled": "Cancelled",
            "canceled": "Cancelled"
        })
    )

    # Clean unit prices
    df["unit_price"] = (
        df["unit_price"].astype(str)
        .str.replace("₹", "", regex=False)
        .str.replace("Rs.", "", regex=False)
        .str.replace(",", "", regex=False)
        .str.strip()
    )

    numeric_columns = [
        "quantity",
        "unit_price",
        "discount_pct",
        "order_total",
        "delivery_time_min",
        "rating"
    ]

    for col in numeric_columns:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    # Remove records with invalid quantities
    df = df[df["quantity"] > 0]

    # Invalid prices are treated as missing
    df.loc[df["unit_price"] <= 0, "unit_price"] = None

    # Invalid discounts
    df.loc[
        ~df["discount_pct"].between(0, 100),
        "discount_pct"
    ] = None

    # Invalid ratings
    df.loc[
        ~df["rating"].between(1, 5),
        "rating"
    ] = None

    # Invalid delivery times
    df.loc[
        df["delivery_time_min"] <= 0,
        "delivery_time_min"
    ] = None

    df["phone"] = df["phone"].apply(clean_phone)

    # Ensure output directory exists
    CLEAN_FILE.parent.mkdir(parents=True, exist_ok=True)

    # Save cleaned dataset
    df.to_csv(CLEAN_FILE, index=False)

    print("\nData cleaning completed!")
    print("Final dataset shape:", df.shape)
    print("Saved to:", CLEAN_FILE)


if __name__ == "__main__":
    clean_data()
