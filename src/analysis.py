"""Small, reusable summaries for exploratory sales analysis."""

import pandas as pd


def summarize_sales(data: pd.DataFrame) -> dict:
    """Calculate headline KPIs and the best-selling model."""
    total_units = float(data["units_sold"].sum())
    best_model = "Not available"
    if not data.empty:
        model_units = data.groupby("iphone_model")["units_sold"].sum()
        if not model_units.empty:
            best_model = str(model_units.idxmax())

    return {
        "rows": int(len(data)),
        "columns": int(len(data.columns)),
        "start_date": data["date"].min() if not data.empty else pd.NaT,
        "end_date": data["date"].max() if not data.empty else pd.NaT,
        "total_units": total_units,
        "total_revenue": float(data["revenue"].sum()),
        "average_selling_price": (
            float(data["revenue"].sum() / total_units) if total_units else 0.0
        ),
        "best_selling_model": best_model,
    }


def monthly_sales(data: pd.DataFrame) -> pd.DataFrame:
    """Aggregate revenue and units into calendar months in date order."""
    if data.empty:
        return pd.DataFrame(columns=["date", "revenue", "units_sold"])

    monthly = (
        data.assign(date=pd.to_datetime(data["date"]).dt.to_period("M").dt.to_timestamp())
        .groupby("date", as_index=False)
        .agg(revenue=("revenue", "sum"), units_sold=("units_sold", "sum"))
        .sort_values("date")
        .reset_index(drop=True)
    )
    return monthly


def yearly_sales(data: pd.DataFrame) -> pd.DataFrame:
    """Aggregate revenue and units into calendar years."""
    if data.empty:
        return pd.DataFrame(columns=["year", "revenue", "units_sold"])

    dated_data = data.assign(date=pd.to_datetime(data["date"]))
    yearly = (
        dated_data.assign(year=dated_data["date"].dt.year)
        .groupby("year", as_index=False)
        .agg(revenue=("revenue", "sum"), units_sold=("units_sold", "sum"))
        .sort_values("year")
        .reset_index(drop=True)
    )
    return yearly
