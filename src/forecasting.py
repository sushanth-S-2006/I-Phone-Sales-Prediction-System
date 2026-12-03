"""Chronological monthly revenue forecasting with a simple baseline."""

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

from src.analysis import monthly_sales

MINIMUM_MODEL_MONTHS = 18
RANDOM_SEED = 42


def _add_time_features(monthly: pd.DataFrame) -> pd.DataFrame:
    """Create predictors using only the current date and earlier revenue."""
    featured = monthly.copy().sort_values("date").reset_index(drop=True)
    featured["month_number"] = featured["date"].dt.month
    featured["year"] = featured["date"].dt.year
    featured["trend"] = np.arange(len(featured))
    featured["lag_1"] = featured["revenue"].shift(1)
    featured["lag_2"] = featured["revenue"].shift(2)
    featured["rolling_mean_3"] = featured["revenue"].shift(1).rolling(3).mean()
    return featured.dropna().reset_index(drop=True)


def _metrics(actual: np.ndarray, predicted: np.ndarray) -> dict:
    """Return common regression metrics, guarding R-squared on short tests."""
    return {
        "mae": float(mean_absolute_error(actual, predicted)),
        "rmse": float(np.sqrt(mean_squared_error(actual, predicted))),
        "r2": float(r2_score(actual, predicted)) if len(actual) >= 2 else None,
    }


def forecast_monthly_revenue(data: pd.DataFrame, horizon: int = 3) -> dict:
    """Compare a random-forest model with a last-month baseline and forecast ahead."""
    if horizon < 1:
        raise ValueError("Forecast horizon must be at least one month.")

    monthly = monthly_sales(data)
    empty_forecast = pd.DataFrame(columns=["date", "forecast_revenue", "method"])
    if monthly.empty:
        return {
            "monthly": monthly,
            "evaluation": {},
            "test_predictions": pd.DataFrame(),
            "forecast": empty_forecast,
            "method": "baseline",
            "warning": "There are no dated sales records to forecast.",
        }

    featured = _add_time_features(monthly)
    if len(monthly) < MINIMUM_MODEL_MONTHS or len(featured) < 6:
        last_revenue = float(monthly["revenue"].iloc[-1])
        future_dates = pd.date_range(
            monthly["date"].iloc[-1] + pd.offsets.MonthBegin(1),
            periods=horizon,
            freq="MS",
        )
        return {
            "monthly": monthly,
            "evaluation": {},
            "test_predictions": pd.DataFrame(),
            "forecast": pd.DataFrame(
                {"date": future_dates, "forecast_revenue": last_revenue, "method": "Baseline"}
            ),
            "method": "baseline",
            "warning": (
                f"At least {MINIMUM_MODEL_MONTHS} months are recommended; "
                "showing a previous-month baseline instead."
            ),
        }

    feature_columns = [
        "month_number",
        "year",
        "trend",
        "lag_1",
        "lag_2",
        "rolling_mean_3",
    ]
    split_index = max(1, int(len(featured) * 0.8))
    if len(featured) - split_index < 2:
        split_index = len(featured) - 2
    train = featured.iloc[:split_index]
    test = featured.iloc[split_index:]
    model = RandomForestRegressor(
        n_estimators=200,
        min_samples_leaf=2,
        random_state=RANDOM_SEED,
    )
    model.fit(train[feature_columns], train["revenue"])
    model_predictions = model.predict(test[feature_columns])
    baseline_predictions = test["lag_1"].to_numpy()
    actual = test["revenue"].to_numpy()

    test_predictions = pd.DataFrame(
        {
            "date": test["date"].to_numpy(),
            "actual_revenue": actual,
            "model_prediction": model_predictions,
            "baseline_prediction": baseline_predictions,
        }
    )
    evaluation = {
        "model": _metrics(actual, model_predictions),
        "baseline": _metrics(actual, baseline_predictions),
        "test_months": int(len(test)),
    }

    # Refit on all known months, then feed each prediction into the next month.
    final_model = RandomForestRegressor(
        n_estimators=200,
        min_samples_leaf=2,
        random_state=RANDOM_SEED,
    )
    final_model.fit(featured[feature_columns], featured["revenue"])
    history = monthly.copy()
    future_rows = []
    for _ in range(horizon):
        next_date = history["date"].iloc[-1] + pd.offsets.MonthBegin(1)
        previous = history["revenue"].to_numpy()
        if len(previous) >= 3:
            rolling_average = float(np.mean(previous[-3:]))
        else:
            rolling_average = float(np.mean(previous))
        next_features = pd.DataFrame(
            [
                {
                    "month_number": next_date.month,
                    "year": next_date.year,
                    "trend": len(history),
                    "lag_1": float(previous[-1]),
                    "lag_2": float(previous[-2]) if len(previous) >= 2 else float(previous[-1]),
                    "rolling_mean_3": rolling_average,
                }
            ]
        )
        prediction = max(0.0, float(final_model.predict(next_features[feature_columns])[0]))
        future_rows.append(
            {"date": next_date, "forecast_revenue": prediction, "method": "Random Forest"}
        )
        history = pd.concat(
            [history, pd.DataFrame([{"date": next_date, "revenue": prediction, "units_sold": 0}])],
            ignore_index=True,
        )

    return {
        "monthly": monthly,
        "evaluation": evaluation,
        "test_predictions": test_predictions,
        "forecast": pd.DataFrame(future_rows),
        "method": "random_forest",
        "warning": None,
    }
