# Executive Summary

## Predictive Forecasting of Care Load & Placement Demand

### Purpose
This project explores whether historical UAC program reporting can support short-term forecasts of the number of children reported in HHS care and the average discharge activity per reported observation. The intended audience is analysts and planners evaluating data-driven approaches to capacity awareness.

### Data
The supplied PDF contains 720 dated observations from 12 January 2023 to 21 December 2025. Measures include children apprehended and placed in CBP custody, children in CBP custody, transfers into HHS care, children in HHS care, and children discharged from HHS care.

### Approach
The source dates are irregular rather than a complete daily sequence. To avoid treating unreported days as zero, the prototype constructs weekly observations. HHS care is represented by the last reported weekly stock. Flow measures are represented by their mean per available report in each week, not weekly totals. Candidate methods include naive persistence, a four-week moving average, Exponential Smoothing, ARIMA, Random Forest, and Gradient Boosting. Models are compared with chronological holdout MAE, RMSE, and MAPE.

### Dashboard
The Streamlit dashboard allows an analyst to choose a forecast horizon and model, inspect historical and projected care load, view average discharge activity, compare model errors, and adjust a planning threshold and scenario percentage.

### Interpretation and limitations
Forecasts are exploratory estimates. The supplied dataset does not contain explicit shelter capacity, staffing, placement pipeline, case complexity, policy-event, or clinical variables. Consequently, the prototype cannot validate actual capacity adequacy, explain causal drivers, or produce a calibrated government operational risk probability. Residual-based bands and threshold exceedance indicators are illustrative only.

### Recommendation
Use the prototype as a reproducible analytical demonstration. Before any operational use, obtain an authoritative, documented daily dataset, confirm reporting cadence and definitions with the data owner, add capacity and staffing variables, establish governance and privacy controls, and validate forecasts prospectively with domain experts.
