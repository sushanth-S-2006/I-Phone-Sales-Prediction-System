# iPhone Sales Analysis and Prediction

A beginner-friendly data science mini project that generates clearly labeled synthetic sales data, validates it, explores sales patterns, and demonstrates monthly revenue forecasting in an interactive Streamlit dashboard.

> **Important:** The included data is **Synthetic demonstration data — not official Apple sales figures**. It is generated for practice and makes no claim to represent Apple's actual sales.

## What you can do

- Inspect dataset size, dates, missing values, and duplicate rows.
- Explore revenue, units, prices, iPhone models, countries, regions, storage, and sales channels.
- Compare a chronological Random Forest forecast with a previous-month baseline.
- Upload your own CSV, validate its required fields, filter it, and download filtered data and forecasts.
- Switch between Light, Dark, and Midnight dashboard themes; your selection persists across Streamlit reruns.
- Navigate between the overview, analysis, forecast, data preview, and data quality views.

## Project layout

```text
iphone-sales-analysis/
|-- app.py
|-- assets/
|   `-- style.css
|-- requirements.txt
|-- README.md
|-- data/
|   |-- iphone_sales.csv
|   `-- data_dictionary.md
|-- src/
|   |-- generate_data.py
|   |-- data_cleaning.py
|   |-- analysis.py
|   |-- forecasting.py
|   `-- visualization.py
|-- tests/
|   `-- test_project.py
`-- docs/
    |-- project_explanation.md
    `-- how_to_run.txt
```

## Run it

Python 3.10+ is required. Run these commands from the project root.

### Windows PowerShell

```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m src.generate_data
python -m src.data_cleaning
python -m unittest discover -s tests
python -m streamlit run app.py
```

If activation is blocked, allow it for the current PowerShell process with `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass`, then activate again.

### macOS / Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m src.generate_data
python -m src.data_cleaning
python -m unittest discover -s tests
python -m streamlit run app.py
```

The generator recreates `data/iphone_sales.csv` from a fixed random seed. Validation and tests return a non-zero exit code if they find an error. Streamlit prints a local URL, usually `http://localhost:8501`.

## Data and validation

The CSV contains monthly simulated records from 2021 through 2025 for several countries, regions, iPhone models, storage capacities, and sales channels. Revenue is calculated as `units_sold × unit_price`. See [data/data_dictionary.md](data/data_dictionary.md) for all field definitions.

The validation script checks required columns, missing values, duplicate rows, invalid dates, numeric values, negative units/prices, and revenue consistency. Missing values and duplicates are reported as warnings; invalid dates, negative units/prices, missing columns, and revenue mismatches are errors.

The dashboard accepts CSV uploads from its sidebar. An uploaded file is never silently replaced with demo data. It must include all ten columns shown in the data dictionary. If a column is missing or values fail critical validation, the app explains the problem rather than proceeding with misleading results.

The interface uses a responsive custom stylesheet in `assets/style.css`; the selected visual theme is stored in Streamlit session state. Google Fonts load from Google Fonts when the dashboard has network access.
Sales charts use interactive hover tooltips and theme-matched Plotly styling; install their dependency with the normal `requirements.txt` setup.

## Analysis and charts

The dashboard summarizes total revenue, units sold, average selling price, best-selling model, highest-revenue country/region, and the filtered date range. Charts show monthly revenue and units, yearly revenue, revenue by iPhone model, units by country, revenue by channel, units by storage capacity, and the distribution of sales-record revenue. Date, country, model, and channel filters apply throughout.

## How forecasting works

The model aggregates records to months and sorts them by date. Predictors include month, year, trend, prior one- and two-month revenue, and a trailing three-month average. Earlier months train the model and later months test it; time observations are never randomly shuffled. The Random Forest is compared with a simple previous-month baseline. After testing, it is retrained on available history and predicts the requested next three or six months recursively.

- **MAE** is the average absolute prediction error; lower is better.
- **RMSE** is an error measure that gives larger mistakes more weight; lower is better.
- **R-squared** measures fit relative to a simple mean prediction. It can be misleading on a short test period.

The app falls back to the baseline when fewer than 18 months are available. All forecasts are estimates, not guaranteed future sales. Demonstrations using synthetic data are only demonstrations; they should not guide business decisions.

## Replace the demo data

Use the sidebar uploader to analyze a permitted CSV, or replace `data/iphone_sales.csv` for default local runs. Preserve the required column names and data types described in the data dictionary. Dates must be parseable, numeric fields must not contain currency symbols, and revenue must agree with units times price. Keep a backup before replacing the generated file.

## Troubleshooting

- **Python version too old:** install Python 3.10 or later and recreate the virtual environment.
- **Missing package:** activate `.venv` and run `python -m pip install -r requirements.txt`.
- **PowerShell activation denied:** use `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` for the current terminal.
- **CSV columns not recognized:** match the exact, case-sensitive names in the data dictionary.
- **Revenue mismatch:** recalculate each row as `units_sold × unit_price`, rounded to cents.
- **Forecast baseline warning:** provide at least 18 monthly periods for the demo model; the baseline is used for shorter histories.
- **Port conflict:** use `python -m streamlit run app.py --server.port 8502`.
