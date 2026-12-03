"""Focused tests for generated data, validation, and forecasting safeguards."""

import unittest

import numpy as np
import pandas as pd

from src.analysis import monthly_sales
from src.data_cleaning import validate_sales_data
from src.forecasting import forecast_monthly_revenue
from src.generate_data import generate_synthetic_data
from src.visualization import (
    monthly_line_chart,
    revenue_by_model_chart,
    revenue_distribution_chart,
    sales_channel_chart,
    storage_capacity_chart,
    units_by_country_chart,
    yearly_revenue_chart,
)


class ProjectTests(unittest.TestCase):
    def test_generated_data_is_reproducible_and_revenue_is_consistent(self):
        first = generate_synthetic_data()
        second = generate_synthetic_data()
        pd.testing.assert_frame_equal(first, second)
        self.assertTrue(
            np.allclose(
                first["revenue"],
                first["units_sold"] * first["unit_price"],
                atol=0.01,
                rtol=0,
            )
        )
        self.assertTrue(
            (
                first["data_source"]
                == "Synthetic demonstration data — not official Apple sales figures"
            ).all()
        )

    def test_validation_reports_negative_units_and_revenue_mismatch(self):
        data = generate_synthetic_data().head(2).copy()
        data.loc[data.index[0], "units_sold"] = -1
        data.loc[data.index[1], "revenue"] += 1
        result = validate_sales_data(data)
        self.assertFalse(result.is_valid)
        self.assertTrue(any("Negative units_sold" in error for error in result.errors))
        self.assertTrue(any("revenue different" in error for error in result.errors))

    def test_monthly_aggregation_and_short_history_baseline(self):
        data = generate_synthetic_data().head(12).copy()
        monthly = monthly_sales(data)
        self.assertTrue(monthly["date"].is_monotonic_increasing)
        result = forecast_monthly_revenue(data, horizon=3)
        self.assertEqual(result["method"], "baseline")
        self.assertEqual(len(result["forecast"]), 3)

    def test_long_history_trains_model_and_forecasts_after_last_month(self):
        data = generate_synthetic_data()
        result = forecast_monthly_revenue(data, horizon=3)
        self.assertEqual(result["method"], "random_forest")
        self.assertEqual(len(result["test_predictions"]), result["evaluation"]["test_months"])
        self.assertEqual(len(result["forecast"]), 3)
        self.assertTrue((result["forecast"]["date"] > result["monthly"]["date"].max()).all())

    def test_existing_charts_keep_data_and_interactive_theme_tooltips(self):
        data = generate_synthetic_data()
        charts = [
            monthly_line_chart(data, "revenue", "Monthly revenue", "Revenue", "Midnight"),
            monthly_line_chart(data, "units_sold", "Monthly units sold", "Units sold", "Midnight"),
            revenue_by_model_chart(data, "Midnight"),
            units_by_country_chart(data, "Midnight"),
            sales_channel_chart(data, "Midnight"),
            storage_capacity_chart(data, "Midnight"),
            yearly_revenue_chart(data, "Midnight"),
            revenue_distribution_chart(data, "Midnight"),
        ]
        for chart in charts:
            self.assertTrue(chart.data)
            self.assertTrue(chart.data[0].hovertemplate)
            self.assertEqual(chart.layout.paper_bgcolor, "#0f172a")


if __name__ == "__main__":
    unittest.main()
