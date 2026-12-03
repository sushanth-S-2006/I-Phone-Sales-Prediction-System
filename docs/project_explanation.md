# Project explanation

## What this project does

This beginner project creates a repeatable, simulated iPhone sales dataset, checks its quality, explores sales patterns, and forecasts monthly revenue. The Streamlit dashboard lets you filter the data or upload a CSV with the required columns.

## Data science, EDA, and forecasting

- **Data science** uses data and code to answer questions. Here, we summarize simulated sales and explore patterns.
- **Exploratory data analysis (EDA)** means inspecting data with totals, group summaries, and charts before modeling.
- **Forecasting** uses earlier observations to estimate later ones. The model here estimates monthly revenue, not actual future Apple sales.

## Modeling workflow

Records are summed into calendar months. The project creates month, year, trend, previous-month revenue, two-month-lag revenue, and a three-month trailing average. A chronological split keeps later months out of model training. A Random Forest regressor is compared with a baseline that predicts the previous month's revenue. At least 18 months are recommended; shorter histories use the baseline and show a warning. Future forecasts are generated one month at a time, feeding each estimate into the next step.

- **MAE** is the average absolute size of prediction errors, in revenue units. Lower is better.
- **RMSE** also measures error size, but penalizes large errors more strongly. Lower is better.
- **R-squared** describes how much variation the predictions explain. It can be unstable and misleading when a test period is short.

## Limitations

The provided values are simulated, and patterns are intentionally simplified. The project has no official Apple sales data, market events, inventory, promotions, or external economic factors. Forecast accuracy on this demonstration data says nothing about real-world performance. A model can also perform worse than the previous-month baseline.

## Using another dataset

Prepare a CSV with every required column listed in `data/data_dictionary.md`, then upload it in the dashboard. The app validates it and reports structural or calculation problems; it does not replace an uploaded file with demo data. For default local use, replace `data/iphone_sales.csv` after keeping a backup. Only use data you are permitted to use, and never describe simulated values as real sales.

## Files and folders

- `app.py`: Streamlit dashboard, filters, charts, forecasts, preview, and downloads.
- `src/generate_data.py`: reproducibly creates the demonstration CSV.
- `src/data_cleaning.py`: required-column checks and CSV validation.
- `src/analysis.py`: KPI, monthly, and yearly aggregation helpers.
- `src/visualization.py`: chart-building functions.
- `src/forecasting.py`: time-ordered evaluation and future revenue estimates.
- `data/`: generated dataset and its data dictionary.
- `tests/`: focused checks for data generation, validation, and short-history forecasting.
- `docs/`: this explanation and quick-start commands.

## Common errors

- **`ModuleNotFoundError`**: activate the project's virtual environment and install `requirements.txt`.
- **Missing required columns**: check spelling against the data dictionary; column names are case-sensitive.
- **Invalid dates or numbers**: use parseable dates such as `2025-03-01` and numeric values without currency symbols.
- **Revenue validation error**: make `revenue` equal to `units_sold × unit_price` (to the nearest cent).
- **Short-history warning**: this is expected with fewer than 18 monthly observations; add more months or use the baseline result.
- **Port already in use**: run Streamlit with another port, for example `streamlit run app.py --server.port 8502`.
