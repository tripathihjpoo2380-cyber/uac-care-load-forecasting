from pathlib import Path
import sys
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

ROOT = Path(__file__).parent
sys.path.insert(0, str(ROOT))
from src.forecasting import load_data, weekly_data, forecast_bundle, CARE, DISCHARGE, TRANSFER

st.set_page_config(page_title="UAC Care Load Forecasting", page_icon="📈", layout="wide")
st.title("Predictive Forecasting of Care Load & Placement Demand")
st.caption("UAC Program | Historical analytics and short-term planning support")
st.info("Research prototype only. Forecasts are estimates from the supplied historical dataset, not official HHS forecasts or operational instructions.")

uploaded = st.sidebar.file_uploader("Upload replacement dataset (CSV)", type=["csv"])
data_path = ROOT / "data" / "uac_dataset.csv"
try:
    if uploaded:
        raw = pd.read_csv(uploaded)
        raw["date"] = pd.to_datetime(raw["date"])
    else:
        raw = load_data(str(data_path))
except Exception as exc:
    st.error(f"Could not load dataset: {exc}"); st.stop()

horizon = st.sidebar.slider("Forecast horizon (weeks)", 2, 12, 6)
model_options = ["Gradient Boosting", "Random Forest", "Exponential Smoothing", "ARIMA (1,1,1)", "Naive", "Moving Average (4 weeks)"]
model = st.sidebar.selectbox("Forecast model", model_options, index=5)
threshold = st.sidebar.number_input("Planning threshold for HHS care load", min_value=100, max_value=50000, value=3000, step=100)
scenario_pct = st.sidebar.slider("Scenario adjustment (%)", -20, 20, 0, 5)

try:
    weekly, care_eval, discharge_eval, care_fc, discharge_fc, care_sigma, discharge_sigma = forecast_bundle(raw, horizon, model)
except Exception as exc:
    st.error(f"Forecast could not be calculated: {exc}"); st.stop()

last_care = float(weekly[CARE].iloc[-1]); next_care = float(care_fc.iloc[-1])
net_flow = float(weekly[TRANSFER].tail(4).mean() - weekly[DISCHARGE].tail(4).mean())
col1, col2, col3, col4 = st.columns(4)
col1.metric("Latest reported HHS care load", f"{last_care:,.0f}")
col2.metric(f"Projected care load ({horizon} weeks)", f"{next_care:,.0f}", f"{next_care-last_care:+,.0f}")
col3.metric("Recent net flow signal", f"{net_flow:+.1f}", help="4-week average transfers into HHS minus reported discharges per observation.")
col4.metric("Reported observations", f"{len(raw):,}")

st.subheader("Future HHS care load")
fig = go.Figure()
fig.add_trace(go.Scatter(x=weekly.index, y=weekly[CARE], name="Historical weekly care load", mode="lines", line=dict(color="#2563eb")))
lo = np.maximum(0, care_fc - 1.96 * care_sigma); hi = care_fc + 1.96 * care_sigma
fig.add_trace(go.Scatter(x=care_fc.index, y=hi, name="Approx. upper band", line=dict(width=0), showlegend=False))
fig.add_trace(go.Scatter(x=care_fc.index, y=lo, name="Approx. 95% band", fill="tonexty", fillcolor="rgba(37,99,235,0.15)", line=dict(width=0)))
fig.add_trace(go.Scatter(x=care_fc.index, y=care_fc * (1 + scenario_pct/100), name=f"Forecast ({scenario_pct:+d}% scenario)", line=dict(color="#dc7c26", dash="dash", width=3), mode="lines+markers"))
fig.add_hline(y=threshold, line_dash="dot", line_color="red", annotation_text="Planning threshold")
fig.update_layout(height=430, xaxis_title="Week", yaxis_title="Children in HHS care", hovermode="x unified", legend=dict(orientation="h", y=1.12))
st.plotly_chart(fig, use_container_width=True)

left, right = st.columns(2)
with left:
    st.subheader("Discharge demand forecast")
    st.caption("Weekly mean number discharged per reported observation; not a weekly total.")
    fig2 = go.Figure()
    fig2.add_trace(go.Scatter(x=weekly.index, y=weekly[DISCHARGE], name="Historical reported mean", mode="lines"))
    fig2.add_trace(go.Scatter(x=discharge_fc.index, y=discharge_fc, name="Forecast", mode="lines+markers", line=dict(dash="dash")))
    fig2.add_trace(go.Scatter(x=discharge_fc.index, y=discharge_fc+1.96*discharge_sigma, showlegend=False, line=dict(width=0)))
    fig2.add_trace(go.Scatter(x=discharge_fc.index, y=np.maximum(0,discharge_fc-1.96*discharge_sigma), fill="tonexty", name="Approx. 95% band", line=dict(width=0), fillcolor="rgba(16,185,129,0.15)"))
    fig2.update_layout(height=350, yaxis_title="Discharges per reported observation", xaxis_title="Week")
    st.plotly_chart(fig2, use_container_width=True)
with right:
    st.subheader("Model comparison")
    st.caption("Chronological holdout; lower MAE/RMSE is better. Walk-forward ML predictions use prior actual test observations.")
    st.dataframe(care_eval.metrics.round(2), use_container_width=True, hide_index=True)
    st.caption("Care-load target evaluation")
    st.dataframe(discharge_eval.metrics.round(2), use_container_width=True, hide_index=True)
    st.caption("Discharge target evaluation")

st.subheader("Capacity early-warning indicator")
scenario_next_care = next_care * (1 + scenario_pct/100)
prob = 1 - (0.5 * (1 + __import__('math').erf((threshold - scenario_next_care) / (max(care_sigma,1e-6)*np.sqrt(2)))))
prob = float(np.clip(prob,0,1))
if scenario_next_care >= threshold:
    st.warning(f"The selected forecast reaches or exceeds the planning threshold. Approximate exceedance probability: {prob:.1%}.")
else:
    st.success(f"The selected point forecast remains below the planning threshold. Approximate exceedance probability: {prob:.1%}.")
first_cross = next((i+1 for i,v in enumerate(care_fc.to_numpy()*(1+scenario_pct/100)) if v >= threshold), None)
st.write("Estimated lead time to threshold:", f"{first_cross} week(s)" if first_cross else "No threshold crossing within the selected horizon")
st.caption("Probability uses a normal approximation based on holdout residual standard deviation; it is a prototype indicator, not a calibrated operational risk probability.")

with st.expander("Data quality and methodology notes"):
    st.write(f"Source records: {len(raw)}. Date range: {raw.date.min().date()} to {raw.date.max().date()}.")
    st.write("The source file has selected reporting dates rather than a complete daily panel. Weekly HHS care is the last observed stock in each week. Flow measures are weekly means of available reported observations; gaps of up to two weeks are interpolated for the modeling series. No missing daily flow is silently converted to zero.")
    st.write("Confidence bands are approximate residual-based bands. They do not include structural breaks, policy changes, sudden humanitarian events, or data publication delays.")

st.download_button("Download cleaned source data", raw.to_csv(index=False).encode("utf-8"), "uac_cleaned_data.csv", "text/csv")
st.download_button("Download weekly modeling data", weekly.reset_index().to_csv(index=False).encode("utf-8"), "uac_weekly_model_data.csv", "text/csv")
st.markdown("---\n**Project note:** This dashboard is an academic analytics prototype. Do not use it to make decisions about individual children or substitute it for official child-welfare, legal, clinical, or government planning processes.")
