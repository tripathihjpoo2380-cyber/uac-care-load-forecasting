# Predictive Forecasting of Care Load & Placement Demand

**A time-series and machine-learning prototype using the supplied UAC program dataset**

## Abstract
This project develops an exploratory forecasting workflow for two planning signals in the Unaccompanied Alien Children (UAC) program context: the reported number of children in HHS care and discharge activity. The supplied PDF contains 720 observations between 12 January 2023 and 21 December 2025. Since the observations are reported on selected dates rather than every calendar day, the analysis uses a weekly representation and explicitly distinguishes stock measures from flow measures. Candidate statistical and machine-learning approaches are evaluated using chronological holdout validation and MAE, RMSE, and MAPE. A Streamlit dashboard presents forecasts, model comparisons, approximate residual bands, and a user-defined planning threshold. The prototype is intended for academic demonstration; it does not constitute an official HHS forecast or a calibrated operational decision system.

**Keywords:** time series, forecasting, child welfare analytics, HHS care load, discharge demand, Random Forest, Gradient Boosting, Streamlit.

## 1. Introduction
The assignment brief identifies uncertainty in incoming transfers and sponsor placements as a challenge for planning care capacity. Historical descriptive reporting explains past conditions, while forecasting may help analysts examine plausible short-term trajectories. This project translates the supplied historical measures into a reproducible time-series workflow.

## 2. Objectives
1. Explore historical HHS care-load movement.
2. Forecast short-term HHS care load.
3. Estimate short-term discharge activity.
4. Compare statistical and machine-learning forecasting approaches.
5. Communicate uncertainty and limitations through an interactive dashboard.

## 3. Dataset and variables
The supplied PDF contains 720 unique dates spanning 2023-01-12 to 2025-12-21. The six fields are date, children apprehended and placed in CBP custody, children in CBP custody, children transferred out of CBP custody into HHS care, children in HHS care, and children discharged from HHS care. No duplicate dates were found during extraction.

### Reporting cadence treatment
The source does not provide a row for every calendar day. An absent date is therefore not assumed to mean zero activity. Weekly HHS care is calculated as the last reported value in that week because it is a stock. Weekly flow measures are calculated as the mean of available reported observations, not a sum, because the number of reporting dates varies. Flow gaps of no more than two weekly bins are interpolated for the modeling series; longer gaps remain unavailable. This convention is an explicit modeling assumption and should be confirmed with the data owner.

## 4. Methodology
### 4.1 Preparation
Dates are parsed, rows are sorted chronologically, numeric fields are validated, and duplicate dates are rejected. Weekly aggregation creates a regular time index while preserving the distinction between stock and flow measures.

### 4.2 Feature engineering
For supervised models, features include lags at 1, 2, 4, and 8 weeks; 4- and 8-week rolling means; 4-week rolling standard deviation; and annual week-of-year sine/cosine terms. Rolling features use shifted values to prevent current-target leakage.

### 4.3 Validation
The series is split chronologically into an earlier training segment and a later test segment. Random shuffling is not used. Supervised model test predictions are generated walk-forward: after predicting a test week, the observed value is made available to construct the next week's lag features. This measures one-step-ahead performance under sequential updating; it is not equivalent to a fixed-origin multi-week forecast.

### 4.4 Candidate models
- Naive persistence baseline.
- Four-week moving-average baseline.
- Exponential Smoothing with additive trend.
- ARIMA(1,1,1).
- Random Forest Regressor.
- Gradient Boosting Regressor with Huber loss.

### 4.5 Metrics
MAE measures average absolute error. RMSE gives greater weight to large errors. MAPE expresses error relative to actual values and can be unstable when actual values are near zero; it is therefore interpreted alongside MAE and RMSE.

## 5. Results
The initial chronological holdout run used the final 20% of weekly observations as the test period. The four-week moving-average baseline had the lowest RMSE for both targets in this run.

| HHS care-load model | MAE | RMSE | MAPE (%) |
|---|---:|---:|---:|
| Moving Average (4 weeks) | 174.60 | 207.68 | 8.11 |
| Naive | 203.13 | 251.90 | 9.56 |
| ARIMA (1,1,1) | 240.95 | 296.88 | 11.35 |
| Random Forest | 409.78 | 436.73 | 18.73 |
| Exponential Smoothing | 962.51 | 1074.49 | 43.48 |
| Gradient Boosting | 1008.06 | 1037.52 | 45.69 |

| Discharge-activity model | MAE | RMSE | MAPE (%) |
|---|---:|---:|---:|
| Moving Average (4 weeks) | 3.09 | 4.51 | 21.58 |
| ARIMA (1,1,1) | 3.18 | 4.63 | 21.84 |
| Naive | 3.23 | 4.69 | 22.04 |
| Random Forest | 29.44 | 29.79 | 263.20 |
| Gradient Boosting | 32.18 | 32.93 | 289.35 |
| Exponential Smoothing | 52.97 | 58.84 | 492.72 |

The discharge MAPE values for some models are very high because relative error becomes unstable when observed discharge counts are small. The ML models did not outperform simple baselines in this particular holdout. This is an important finding rather than a reason to select a more complex model. The figures are reproducible preliminary results from this implementation and may vary with revised data or validation choices.

## 6. Dashboard
The Streamlit application provides a care-load forecast chart, discharge-activity forecast panel, model selection, forecast horizon selection, model-comparison tables, approximate residual-based bands, a user-defined planning threshold, and scenario adjustment.

## 7. Discussion
A forecast can provide a useful planning signal only when data definitions and reporting cadence are stable. In this source, irregular reporting dates require an explicit aggregation convention. Weekly means of reported flow observations are not totals, and weekly last-observed HHS care is a stock snapshot. The dashboard labels these quantities to reduce misinterpretation.

## 8. Limitations
- The dataset is historical and irregularly reported; reporting cadence may influence apparent patterns.
- No explicit facility capacity, staffing, medical demand, case complexity, placement pipeline, or policy-event data are supplied.
- A threshold entered by the dashboard user is not an official capacity limit.
- Residual-based uncertainty bands assume a simplified error distribution and are not calibrated prediction intervals.
- Walk-forward one-step test performance may overstate performance relative to fixed-origin multi-step deployment.
- Forecasts cannot identify causal effects or determine individual child outcomes.

## 9. Conclusion and future work
The project demonstrates an end-to-end forecasting workflow from PDF-derived data to a Streamlit interface. Future work should use an authoritative daily source with a data dictionary and reporting calendar, validate the aggregation choices, incorporate facility capacity and staffing measures where authorized, evaluate fixed-origin multi-horizon forecasts, calibrate prediction intervals, and conduct prospective validation with qualified program stakeholders.

## References
1. User-provided technical documentation: *Predictive Forecasting of Care Load & Placement Demand*.
2. User-provided source dataset PDF: *HHS_Unaccompanied_Alien_Children_Program*.
3. Hyndman, R. J., & Athanasopoulos, G. (2021). *Forecasting: Principles and Practice* (3rd ed.). OTexts.
4. Scikit-learn documentation: https://scikit-learn.org/stable/.
5. Statsmodels documentation: https://www.statsmodels.org/.
6. Streamlit documentation: https://docs.streamlit.io/.
