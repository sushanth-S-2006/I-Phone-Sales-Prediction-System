"""Check sales data structure and common data-quality problems."""

from dataclasses import dataclass
from pathlib import Path
from typing import List

import numpy as np
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = PROJECT_ROOT / "data" / "iphone_sales.csv"
REQUIRED_COLUMNS = [
    "date",
    "country",
    "region",
    "iphone_model",
    "storage_gb",
    "units_sold",
    "unit_price",
    "revenue",
    "sales_channel",
    "customer_rating",
]
NUMERIC_COLUMNS = ["storage_gb", "units_sold", "unit_price", "revenue", "customer_rating"]


@dataclass
class ValidationResult:
    """Human-readable validation findings and whether calculations are safe."""

    issues: List[str]
    errors: List[str]

    @property
    def is_valid(self) -> bool:
        return not self.errors


def validate_sales_data(data: pd.DataFrame) -> ValidationResult:
    """Report missing data, duplicates, invalid dates, and inconsistent values."""
    issues = []
    errors = []
    missing_columns = [column for column in REQUIRED_COLUMNS if column not in data.columns]
    if missing_columns:
        errors.append("Missing required columns: " + ", ".join(missing_columns))
        return ValidationResult(issues, errors)

    missing_values = int(data[REQUIRED_COLUMNS].isna().sum().sum())
    if missing_values:
        issues.append(f"{missing_values:,} missing value(s) found in required columns.")

    duplicate_rows = int(data.duplicated().sum())
    if duplicate_rows:
        issues.append(f"{duplicate_rows:,} duplicate row(s) found.")

    dates = pd.to_datetime(data["date"], errors="coerce")
    invalid_dates = int(dates.isna().sum())
    if invalid_dates:
        errors.append(f"{invalid_dates:,} row(s) have missing or invalid dates.")

    numeric_values = {}
    for column in NUMERIC_COLUMNS:
        numeric_values[column] = pd.to_numeric(data[column], errors="coerce")
        invalid_numbers = int((numeric_values[column].isna() & data[column].notna()).sum())
        if invalid_numbers:
            errors.append(f"{invalid_numbers:,} non-numeric value(s) found in '{column}'.")

    units = numeric_values["units_sold"]
    prices = numeric_values["unit_price"]
    if (units.dropna() < 0).any():
        errors.append("Negative units_sold values found; units cannot be negative.")
    if (prices.dropna() < 0).any():
        errors.append("Negative unit_price values found; prices cannot be negative.")

    expected_revenue = units * prices
    actual_revenue = numeric_values["revenue"]
    mismatch = (
        expected_revenue.notna()
        & actual_revenue.notna()
        & ~np.isclose(expected_revenue, actual_revenue, atol=0.01, rtol=0)
    )
    mismatch_count = int(mismatch.sum())
    if mismatch_count:
        errors.append(
            f"{mismatch_count:,} row(s) have revenue different from units_sold × unit_price."
        )

    if data.empty:
        errors.append("The dataset has no rows.")
    return ValidationResult(issues, errors)


def load_sales_csv(path: Path) -> pd.DataFrame:
    """Load a CSV with a clear error if it cannot be read."""
    try:
        return pd.read_csv(path)
    except FileNotFoundError as error:
        raise FileNotFoundError(f"Dataset not found: {path}") from error
    except (pd.errors.ParserError, UnicodeDecodeError) as error:
        raise ValueError(f"Could not read the CSV file: {error}") from error


if __name__ == "__main__":
    try:
        dataset = load_sales_csv(DATA_PATH)
        result = validate_sales_data(dataset)
    except (FileNotFoundError, ValueError) as error:
        print(f"ERROR: {error}")
        raise SystemExit(1)

    print(f"Checked {len(dataset):,} rows and {len(dataset.columns)} columns.")
    for issue in result.issues:
        print(f"WARNING: {issue}")
    for error in result.errors:
        print(f"ERROR: {error}")
    if result.is_valid:
        print("Validation passed.")
    else:
        raise SystemExit(1)
