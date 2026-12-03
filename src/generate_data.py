"""Create a reproducible synthetic iPhone sales dataset for demonstrations."""

from pathlib import Path

import numpy as np
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = PROJECT_ROOT / "data" / "iphone_sales.csv"
RANDOM_SEED = 42

COUNTRY_REGIONS = {
    "United States": "North America",
    "Canada": "North America",
    "United Kingdom": "Europe",
    "Germany": "Europe",
    "Japan": "Asia Pacific",
    "Australia": "Asia Pacific",
}
MODELS = {
    "iPhone 13": 699,
    "iPhone 14": 799,
    "iPhone 15": 899,
    "iPhone 16": 999,
}
STORAGE_OPTIONS = [128, 256, 512]
CHANNELS = ["Online Store", "Retail Store", "Mobile Carrier"]
DATA_NOTICE = "Synthetic demonstration data — not official Apple sales figures"


def generate_synthetic_data(seed: int = RANDOM_SEED) -> pd.DataFrame:
    """Return simulated monthly sales by country and model, using a fixed seed."""
    random = np.random.default_rng(seed)
    rows = []
    months = pd.date_range("2021-01-01", "2025-12-01", freq="MS")

    for month_index, date in enumerate(months):
        seasonal_factor = 1.0 + (0.25 if date.month in (9, 10, 11, 12) else 0.0)
        market_growth = 1.0 + month_index * 0.008
        for country, region in COUNTRY_REGIONS.items():
            country_factor = {
                "United States": 1.5,
                "Japan": 1.15,
                "United Kingdom": 1.0,
                "Germany": 0.95,
                "Canada": 0.85,
                "Australia": 0.8,
            }[country]
            for model, base_price in MODELS.items():
                model_start_index = int(model[-2:]) - 13
                availability = min(1.0, max(0.25, (month_index - model_start_index * 8 + 1) / 8))
                mean_units = (
                    110
                    * country_factor
                    * seasonal_factor
                    * market_growth
                    * availability
                    * random.uniform(0.85, 1.15)
                )
                units = max(0, int(random.poisson(mean_units)))
                storage = int(random.choice(STORAGE_OPTIONS, p=[0.58, 0.32, 0.10]))
                storage_multiplier = {128: 1.0, 256: 1.14, 512: 1.34}[storage]
                unit_price = round(base_price * storage_multiplier, 2)

                rows.append(
                    {
                        "date": date.strftime("%Y-%m-%d"),
                        "country": country,
                        "region": region,
                        "iphone_model": model,
                        "storage_gb": storage,
                        "units_sold": units,
                        "unit_price": unit_price,
                        "revenue": round(units * unit_price, 2),
                        "sales_channel": str(random.choice(CHANNELS, p=[0.45, 0.30, 0.25])),
                        "customer_rating": round(float(np.clip(random.normal(4.35, 0.35), 2.5, 5.0)), 1),
                        "data_source": DATA_NOTICE,
                    }
                )

    return pd.DataFrame(rows)


def save_synthetic_data(path: Path = DATA_PATH, seed: int = RANDOM_SEED) -> pd.DataFrame:
    """Generate the demo data and save it as a CSV file."""
    data = generate_synthetic_data(seed)
    path.parent.mkdir(parents=True, exist_ok=True)
    data.to_csv(path, index=False)
    return data


if __name__ == "__main__":
    dataset = save_synthetic_data()
    print(f"Saved {len(dataset):,} synthetic rows to {DATA_PATH}")
    print(DATA_NOTICE)
