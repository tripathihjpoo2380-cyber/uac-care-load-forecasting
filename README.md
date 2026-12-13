# Predictive Forecasting of Care Load & Placement Demand

A reproducible data-analytics and forecasting prototype built from the supplied UAC program historical dataset. It explores short-term HHS care-load trends and reported discharge-demand patterns with statistical and machine-learning models, then presents the results in Streamlit.

> **Responsible-use note:** This is an academic prototype, not an official HHS forecast or a tool for decisions about individual children. Predictions are uncertain and must not be treated as operational instructions.

## Dataset

`data/uac_dataset.csv` was transcribed programmatically from the 25-page PDF supplied with the project. It contains **720 dated observations** from **2023-01-12 through 2025-12-21**, with six columns: date and five operational measures. The source has selected reporting dates, not a complete daily panel. The project therefore does not convert every unreported day into a zero.

The weekly modeling convention is:
- **HHS care load:** last reported value in each week (a stock measure).
- **Intake, CBP custody, transfers, discharges:** mean per available reported observation in each week (flow measures). These are not weekly totals.
- Flow gaps of at most two weekly bins are interpolated for the modeling series; this is disclosed in the dashboard. Longer gaps remain missing and are excluded.

## Features

- Data validation and exploratory time-series preparation.
- Lag features (1, 2, 4, 8 weeks), rolling means/volatility, and annual calendar signals.
- Chronological holdout evaluation and walk-forward predictions for supervised models.
- Naive, moving-average, Exponential Smoothing, ARIMA, Random Forest, and Gradient Boosting comparisons (models run when their dependencies are available).
- MAE, RMSE, and MAPE comparison tables.
- Interactive Streamlit dashboard with care-load forecast, discharge-demand forecast, approximate uncertainty bands, model selector, horizon selector, threshold indicator, and scenario adjustment.

## Exploratory analysis outputs

Run `python -m src.eda` to regenerate descriptive statistics, weekly modeling data, model comparison CSV, and trend charts in `outputs/`. Initial results are documented in `docs/research_paper.md` and the submission-ready PDF `docs/research_paper.pdf`. The executive summary is also provided as Markdown and PDF.

## Run locally

```bash
# 1. Create and activate a virtual environment
python -m venv .venv
# Windows PowerShell:
.venv\\Scripts\\Activate.ps1
# macOS/Linux:
source .venv/bin/activate

# 2. Install packages
pip install -r requirements.txt

# 3. Launch dashboard
streamlit run app.py
```

## Repository structure

```text
uac-care-forecast/
├── app.py
├── data/uac_dataset.csv
├── docs/
│   ├── executive_summary.md / .pdf
│   └── research_paper.md / .pdf
├── outputs/
├── src/forecasting.py
├── src/eda.py
├── tests/test_forecasting.py
├── .gitignore
├── requirements.txt
└── README.md
```

## Suggested GitHub upload

Create a **public** repository named `uac-care-load-forecasting`, then upload/push this project folder. Do not upload personal information, access tokens, credentials, or unrelated internship documents.

```bash
git init
git add .
git commit -m "Build UAC care load forecasting project"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/uac-care-load-forecasting.git
git push -u origin main
```

## Limitations

1. The source has irregular reporting dates and no explicit reporting calendar; the weekly convention is an analytical choice, not a source guarantee.
2. Flow averages per reported observation must not be interpreted as weekly totals.
3. The source provides no explicit shelter capacity, staffing levels, case complexity, placement pipeline, or policy-event features. Therefore a genuine capacity-breach probability or causal explanation cannot be established from these data alone.
4. The confidence bands are approximate residual-based bands, not calibrated prediction intervals.
5. Model comparisons depend on the selected chronological holdout and may change with new data.

## Citation / provenance

Source dataset: user-provided PDF titled `HHS_Unaccompanied_Alien_Children_Program`. The project code and analysis are original implementation for the supplied assignment brief.
