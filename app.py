"""Interactive Streamlit dashboard for the iPhone sales demonstration project."""

import html
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

from src.analysis import summarize_sales
from src.data_cleaning import DATA_PATH, REQUIRED_COLUMNS, validate_sales_data
from src.forecasting import forecast_monthly_revenue
from src.generate_data import DATA_NOTICE, generate_synthetic_data
from src.visualization import (
    monthly_line_chart,
    revenue_by_model_chart,
    revenue_distribution_chart,
    sales_channel_chart,
    storage_capacity_chart,
    style_forecast_axis,
    units_by_country_chart,
    yearly_revenue_chart,
)

st.set_page_config(page_title="iPhone Sales Analysis and Prediction", page_icon="📱", layout="wide")

THEMES = {
    "Light": {
        "app_bg": "#f3f5f9",
        "surface": "rgba(255, 255, 255, 0.84)",
        "surface_solid": "#ffffff",
        "text": "#152033",
        "muted": "#68758a",
        "line": "rgba(105, 121, 148, 0.18)",
        "accent": "#4968f5",
        "accent_soft": "rgba(73, 104, 245, 0.13)",
        "accent_glow": "rgba(73, 104, 245, 0.22)",
        "chart_bg": "#ffffff",
        "chart_grid": "#e7ebf2",
        "chart_text": "#536176",
        "chart_accent": "#4968f5",
        "chart_secondary": "#16a6a1",
    },
    "Dark": {
        "app_bg": "#111722",
        "surface": "rgba(25, 34, 49, 0.88)",
        "surface_solid": "#192231",
        "text": "#edf2fb",
        "muted": "#a0adc0",
        "line": "rgba(174, 191, 219, 0.17)",
        "accent": "#89a5ff",
        "accent_soft": "rgba(105, 137, 255, 0.13)",
        "accent_glow": "rgba(105, 137, 255, 0.22)",
        "chart_bg": "#192231",
        "chart_grid": "#344154",
        "chart_text": "#c2cede",
        "chart_accent": "#89a5ff",
        "chart_secondary": "#42c5bd",
    },
    "Midnight": {
        "app_bg": "#080d19",
        "surface": "rgba(15, 23, 42, 0.9)",
        "surface_solid": "#0f172a",
        "text": "#f1f5ff",
        "muted": "#9aa9c2",
        "line": "rgba(156, 176, 215, 0.17)",
        "accent": "#9a8cff",
        "accent_soft": "rgba(137, 120, 255, 0.15)",
        "accent_glow": "rgba(137, 120, 255, 0.25)",
        "chart_bg": "#0f172a",
        "chart_grid": "#27344b",
        "chart_text": "#c3cce0",
        "chart_accent": "#a99aff",
        "chart_secondary": "#42c5bd",
    },
}


@st.cache_data
def load_default_data() -> tuple[pd.DataFrame, bool]:
    """Use the project's CSV, or create in-memory demo data if it is missing."""
    if DATA_PATH.exists():
        return pd.read_csv(DATA_PATH), False
    return generate_synthetic_data(), True


def show_validation(data: pd.DataFrame):
    result = validate_sales_data(data)
    for issue in result.issues:
        st.warning(issue)
    for error in result.errors:
        st.error(error)
    if result.is_valid and not result.issues:
        st.success("Validation passed: required columns and key calculations look good.")
    return result


def apply_dashboard_theme(theme_name: str) -> str:
    """Load the dashboard styles and apply the selected session theme."""
    theme = THEMES[theme_name]
    css = (Path(__file__).parent / "assets" / "style.css").read_text(encoding="utf-8")
    variables = "\n".join(f"    --{name.replace('_', '-')}: {value};" for name, value in theme.items())
    themed_css = f"{css}\n:root {{\n{variables}\n}}"
    st.markdown(
        f"<style>{themed_css}</style>",
        unsafe_allow_html=True,
    )
    return themed_css


def show_animated_kpis(kpis: dict, css: str) -> None:
    """Render accessible KPI cards with a short, reduced-motion-aware count-up."""
    cards = [
        ("Total revenue", kpis["total_revenue"], "currency0"),
        ("Units sold", kpis["total_units"], "number0"),
        ("Average selling price", kpis["average_selling_price"], "currency2"),
    ]
    cards_markup = []
    for label, value, number_format in cards:
        cards_markup.append(
            '<article class="metric-card">'
            f'<p class="metric-card-label">{html.escape(label)}</p>'
            f'<div class="metric-card-value" data-value="{float(value):.6f}" '
            f'data-format="{number_format}" aria-label="{html.escape(label)}">'
            "0</div></article>"
        )
    cards_markup.append(
        '<article class="metric-card">'
        '<p class="metric-card-label">Best-selling model</p>'
        f'<div class="metric-card-value">{html.escape(str(kpis["best_selling_model"]))}</div>'
        "</article>"
    )
    script = """
    <script>
    (() => {
      const reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
      document.querySelectorAll(".metric-card-value[data-value]").forEach((node) => {
        const target = Number(node.dataset.value);
        const format = node.dataset.format;
        const decimals = format === "currency2" ? 2 : 0;
        const formatter = new Intl.NumberFormat("en-US", {
          maximumFractionDigits: decimals,
          minimumFractionDigits: decimals
        });
        const render = (value) => {
          const prefix = format.startsWith("currency") ? "$" : "";
          node.textContent = prefix + formatter.format(value);
        };
        if (reducedMotion) {
          render(target);
          return;
        }
        const start = performance.now();
        const duration = 850;
        const animate = (now) => {
          const progress = Math.min((now - start) / duration, 1);
          render(target * (1 - Math.pow(1 - progress, 3)));
          if (progress < 1) window.requestAnimationFrame(animate);
        };
        window.requestAnimationFrame(animate);
      });
    })();
    </script>
    """
    st.iframe(
        f"<style>html, body {{ margin: 0; overflow: hidden; }}{css}</style>"
        f"<div class='metric-grid'>{''.join(cards_markup)}</div>{script}",
        height="content",
        alt="Animated sales KPI metrics",
    )


st.session_state.setdefault("dashboard_theme", "Light")
st.session_state.setdefault("forecast_horizon", 3)
hero, theme_control = st.columns([5, 1.2], vertical_alignment="center")
with theme_control:
    selected_theme = st.selectbox("Appearance", list(THEMES), key="dashboard_theme")
css = apply_dashboard_theme(selected_theme)
with hero:
    st.markdown(
        """
        <div class="hero-copy">
            <div class="eyebrow">Sales intelligence / iPhone portfolio</div>
            <h1>Momentum,<br>made visible.</h1>
            <p>Revenue, demand and future signals—composed into one precise, interactive view.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

st.sidebar.header("Data source")
uploaded_file = st.sidebar.file_uploader("Upload a sales CSV", type=["csv"])

if uploaded_file is not None:
    try:
        source_data = pd.read_csv(uploaded_file)
    except (pd.errors.ParserError, UnicodeDecodeError, ValueError) as error:
        st.error(f"Could not read the uploaded CSV: {error}")
        st.stop()
    data_notice = "Uploaded CSV — provided by you; not independently verified."
    missing_columns = [column for column in REQUIRED_COLUMNS if column not in source_data.columns]
    if missing_columns:
        st.error(
            "This file is missing required columns: "
            + ", ".join(missing_columns)
            + ". See the data dictionary for column names."
        )
        st.stop()
else:
    try:
        source_data, generated_in_memory = load_default_data()
    except (OSError, pd.errors.ParserError, ValueError) as error:
        st.error(f"Could not load the project's demonstration data: {error}")
        st.stop()
    data_notice = DATA_NOTICE
    if generated_in_memory:
        data_notice += " (generated in memory because data/iphone_sales.csv was not found)"

st.info(f"**Data notice:** {data_notice}")
validation = show_validation(source_data)
if not validation.is_valid:
    st.error("Fix the data-quality errors above before using charts or forecasts.")
    st.stop()

source_data = source_data.copy()
source_data["date"] = pd.to_datetime(source_data["date"], errors="coerce")
for column in ["storage_gb", "units_sold", "unit_price", "revenue", "customer_rating"]:
    source_data[column] = pd.to_numeric(source_data[column], errors="coerce")

st.sidebar.header("Filters")
date_min = source_data["date"].min().date()
date_max = source_data["date"].max().date()
date_selection = st.sidebar.date_input(
    "Date range",
    value=(date_min, date_max),
    min_value=date_min,
    max_value=date_max,
)
if isinstance(date_selection, (tuple, list)) and len(date_selection) == 2:
    start_date, end_date = date_selection
else:
    start_date = end_date = date_selection

countries = sorted(source_data["country"].dropna().astype(str).unique())
models = sorted(source_data["iphone_model"].dropna().astype(str).unique())
channels = sorted(source_data["sales_channel"].dropna().astype(str).unique())
selected_countries = st.sidebar.multiselect("Country", countries, default=countries)
selected_models = st.sidebar.multiselect("iPhone model", models, default=models)
selected_channels = st.sidebar.multiselect("Sales channel", channels, default=channels)

filtered_data = source_data[
    source_data["date"].dt.date.between(start_date, end_date)
    & source_data["country"].astype(str).isin(selected_countries)
    & source_data["iphone_model"].astype(str).isin(selected_models)
    & source_data["sales_channel"].astype(str).isin(selected_channels)
].copy()

if filtered_data.empty:
    st.warning("No rows match these filters. Adjust the date range or selections in the sidebar.")
    st.stop()

kpis = summarize_sales(filtered_data)
show_animated_kpis(kpis, css)
insights = [
    f"<strong>{len(filtered_data):,}</strong> records in the current view",
    f"<strong>{filtered_data['date'].min().date()}</strong> — <strong>{filtered_data['date'].max().date()}</strong>",
    f"<strong>{len(selected_countries):,}</strong> countries selected",
    f"<strong>{len(selected_models):,}</strong> iPhone models selected",
]
insight_items = "".join(
    f"<span>{item}</span>" for item in insights + insights
)
st.markdown(
    f'<div class="insight-marquee" aria-label="Sales insights">'
    f'<div class="insight-marquee-track">{insight_items}</div></div>',
    unsafe_allow_html=True,
)

active_view = st.radio(
    "Dashboard navigation",
    ["Overview", "Sales analysis", "Forecast", "Data preview", "Data quality"],
    horizontal=True,
    label_visibility="collapsed",
    key="dashboard_navigation",
)

forecast_result = forecast_monthly_revenue(
    filtered_data, horizon=int(st.session_state["forecast_horizon"])
)

if active_view == "Overview":
    st.subheader("Your sales at a glance")
    st.caption(
        "Use the navigation above to explore sales patterns, run a revenue forecast, "
        "inspect records, or review data quality."
    )
    total_revenue_by_country = filtered_data.groupby(["country", "region"])["revenue"].sum()
    if not total_revenue_by_country.empty:
        top_country_region = total_revenue_by_country.idxmax()
        st.info(
            f"Highest-revenue country/region: **{top_country_region[0]} / {top_country_region[1]}**"
        )
    st.caption(
        f"Current selection: {len(filtered_data):,} rows across "
        f"{filtered_data['date'].min().date()} to {filtered_data['date'].max().date()}."
    )

elif active_view == "Sales analysis":
    st.subheader("Explore the filtered sales")
    st.write(
        f"**Dataset shape:** {len(filtered_data):,} rows × {len(filtered_data.columns)} columns  \n"
        f"**Date range:** {filtered_data['date'].min().date()} to {filtered_data['date'].max().date()}"
    )
    total_revenue_by_country = filtered_data.groupby(["country", "region"])["revenue"].sum()
    if not total_revenue_by_country.empty:
        top_country_region = total_revenue_by_country.idxmax()
        st.caption(
            f"Highest-revenue country/region: {top_country_region[0]} / {top_country_region[1]}"
        )
    first_chart, second_chart = st.columns(2)
    with first_chart:
        st.plotly_chart(
            monthly_line_chart(filtered_data, "revenue", "Monthly revenue", "Revenue", selected_theme),
            width="stretch",
            config={"displayModeBar": False},
        )
    with second_chart:
        st.plotly_chart(
            monthly_line_chart(
                filtered_data, "units_sold", "Monthly units sold", "Units sold", selected_theme
            ),
            width="stretch",
            config={"displayModeBar": False},
        )
    first_chart, second_chart = st.columns(2)
    with first_chart:
        st.plotly_chart(
            revenue_by_model_chart(filtered_data, selected_theme),
            width="stretch",
            config={"displayModeBar": False},
        )
    with second_chart:
        st.plotly_chart(
            units_by_country_chart(filtered_data, selected_theme),
            width="stretch",
            config={"displayModeBar": False},
        )
    first_chart, second_chart = st.columns(2)
    with first_chart:
        st.plotly_chart(
            sales_channel_chart(filtered_data, selected_theme),
            width="stretch",
            config={"displayModeBar": False},
        )
    with second_chart:
        st.plotly_chart(
            storage_capacity_chart(filtered_data, selected_theme),
            width="stretch",
            config={"displayModeBar": False},
        )
    first_chart, second_chart = st.columns(2)
    with first_chart:
        st.plotly_chart(
            yearly_revenue_chart(filtered_data, selected_theme),
            width="stretch",
            config={"displayModeBar": False},
        )
    with second_chart:
        st.plotly_chart(
            revenue_distribution_chart(filtered_data, selected_theme),
            width="stretch",
            config={"displayModeBar": False},
        )

elif active_view == "Forecast":
    st.subheader("Monthly revenue forecast")
    st.caption("Forecasts are estimates, not guaranteed future sales. Synthetic-data forecasts are demonstrations only.")
    st.selectbox("Months to forecast", [3, 6], key="forecast_horizon")
    if forecast_result["warning"]:
        st.warning(forecast_result["warning"])
    if forecast_result["evaluation"]:
        metrics = forecast_result["evaluation"]
        st.write(f"Chronological test period: {metrics['test_months']} months; no random shuffling was used.")
        metric_cols = st.columns(3)
        for index, (name, label) in enumerate(
            [("mae", "MAE"), ("rmse", "RMSE"), ("r2", "R-squared")]
        ):
            model_value = metrics["model"][name]
            baseline_value = metrics["baseline"][name]
            model_text = "N/A" if model_value is None else f"${model_value:,.0f}" if name != "r2" else f"{model_value:.3f}"
            baseline_text = "N/A" if baseline_value is None else f"${baseline_value:,.0f}" if name != "r2" else f"{baseline_value:.3f}"
            metric_cols[index].metric(label, model_text, delta=f"Baseline: {baseline_text}")
        st.caption(
            "MAE and RMSE are typical prediction errors (lower is better). "
            "R-squared measures fit but can mislead on a short time series."
        )
        test = forecast_result["test_predictions"].melt(
            id_vars="date",
            value_vars=["actual_revenue", "model_prediction", "baseline_prediction"],
            var_name="series",
            value_name="revenue",
        )
        test["series"] = test["series"].map(
            {
                "actual_revenue": "Actual",
                "model_prediction": "Random Forest",
                "baseline_prediction": "Previous month baseline",
            }
        )
        figure, axis = plt.subplots(figsize=(10, 4))
        for series_name, series_data in test.groupby("series"):
            axis.plot(series_data["date"], series_data["revenue"], marker="o", label=series_name)
        axis.set(title="Actual vs predicted revenue (test period)", xlabel="Month", ylabel="Revenue")
        style_forecast_axis(figure, axis, selected_theme)
        figure.tight_layout()
        st.pyplot(figure, clear_figure=True)
        plt.close(figure)
    future = forecast_result["forecast"]
    if not future.empty:
        st.write("**Future forecast**")
        st.dataframe(future, width="stretch", hide_index=True)
        figure, axis = plt.subplots(figsize=(10, 4))
        history = forecast_result["monthly"]
        axis.plot(history["date"], history["revenue"], marker="o", label="Historical revenue")
        axis.plot(future["date"], future["forecast_revenue"], marker="o", linestyle="--", label="Forecast")
        axis.set(title="Monthly revenue and forecast", xlabel="Month", ylabel="Revenue")
        style_forecast_axis(figure, axis, selected_theme)
        figure.tight_layout()
        st.pyplot(figure, clear_figure=True)
        plt.close(figure)

elif active_view == "Data preview":
    st.subheader("Filtered data preview")
    st.dataframe(filtered_data.head(100), width="stretch", hide_index=True)

elif active_view == "Data quality":
    st.subheader("Data quality report")
    st.write(f"**Missing values:** {int(source_data[REQUIRED_COLUMNS].isna().sum().sum()):,}")
    st.write(f"**Duplicate rows:** {int(source_data.duplicated().sum()):,}")
    st.write(f"**Validation status:** {'Passed' if validation.is_valid else 'Needs attention'}")
    if validation.issues:
        for issue in validation.issues:
            st.warning(issue)
    if validation.errors:
        for error in validation.errors:
            st.error(error)
    st.caption("Required columns: " + ", ".join(REQUIRED_COLUMNS))

st.sidebar.download_button(
    "Download filtered data (CSV)",
    data=filtered_data.to_csv(index=False).encode("utf-8"),
    file_name="iphone_sales_filtered.csv",
    mime="text/csv",
)
if not forecast_result["forecast"].empty:
    st.sidebar.download_button(
        "Download forecast (CSV)",
        data=forecast_result["forecast"].to_csv(index=False).encode("utf-8"),
        file_name="iphone_monthly_forecast.csv",
        mime="text/csv",
    )
