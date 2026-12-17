"""Streamlit app: hit the economy with shocks and watch it respond.

Run with:  streamlit run app.py
"""

import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from plotly.subplots import make_subplots

from shocksim import Params, impulse_response, is_determinate, policy_tradeoff

st.set_page_config(page_title="Economic Shock Simulator", layout="wide")
st.title("Economic Shock Simulator")
st.caption("A three-equation New Keynesian model (IS curve, Phillips curve, Taylor rule). "
           "All results are deviations from normal, by quarter.")

PRESETS = {
    "Custom": None,
    "Fed hikes 1 point by surprise": {"monetary": 1.0, "cost_push": 0.0, "demand": 0.0},
    "Oil price spike (supply shock)": {"monetary": 0.0, "cost_push": 2.0, "demand": 0.0},
    "Stimulus checks (demand boom)": {"monetary": 0.0, "cost_push": 0.0, "demand": 1.0},
    "Supply shock + Fed leans against it": {"monetary": 1.0, "cost_push": 2.0, "demand": 0.0},
}

with st.sidebar:
    st.header("Shocks")
    preset = st.selectbox("Scenario", list(PRESETS), index=1)
    vals = PRESETS[preset] or {"monetary": 0.0, "cost_push": 0.0, "demand": 0.0}
    monetary = st.slider("Surprise rate change (pp, annualized)", -2.0, 2.0, vals["monetary"], 0.25)
    cost_push = st.slider("Supply shock to inflation (pp, annualized)", -3.0, 3.0, vals["cost_push"], 0.25)
    demand = st.slider("Demand shock (% of GDP)", -2.0, 2.0, vals["demand"], 0.25)

    st.header("Central bank")
    phi_pi = st.slider("Response to inflation (phi_pi)", 0.5, 4.0, 1.5, 0.05)
    phi_x = st.slider("Response to output gap (phi_x, quarterly)", 0.0, 1.0, 0.125, 0.025)

    with st.expander("Economy parameters"):
        kappa = st.slider("Phillips curve slope (kappa)", 0.01, 0.5, 0.17, 0.01)
        sigma = st.slider("sigma (1 / intertemporal substitution)", 0.5, 5.0, 1.0, 0.1)

params = Params(kappa=kappa, sigma=sigma, phi_pi=phi_pi, phi_x=phi_x)

if not is_determinate(params):
    st.error("This policy breaks the **Taylor principle**: the central bank doesn't raise rates enough when "
             "inflation rises, so real rates fall and the model has no unique stable outcome. Try phi_pi above 1.")
    st.stop()

irf = impulse_response(params, {"monetary": monetary, "cost_push": cost_push, "demand": demand}, quarters=16)

panels = [
    ("output_gap_pct", "Output gap (% of GDP)"),
    ("inflation_annual_pct", "Inflation (pp, annualized)"),
    ("unemployment_change_pct", "Unemployment rate (pp)"),
    ("policy_rate_annual_pct", "Policy rate (pp, annualized)"),
]
fig = make_subplots(rows=2, cols=2, subplot_titles=[t for _, t in panels])
for k, (col, _) in enumerate(panels):
    fig.add_trace(go.Scatter(x=irf["quarter"], y=irf[col], mode="lines+markers", showlegend=False),
                  row=k // 2 + 1, col=k % 2 + 1)
fig.add_hline(y=0, line_color="gray", line_width=1)
fig.update_xaxes(title_text="Quarters after shock")
fig.update_layout(height=600)
st.plotly_chart(fig, width="stretch")

c1, c2, c3 = st.columns(3)
c1.metric("Peak output gap", f"{irf['output_gap_pct'].iloc[irf['output_gap_pct'].abs().idxmax()]:+.2f}%")
c2.metric("Peak inflation change", f"{irf['inflation_annual_pct'].iloc[irf['inflation_annual_pct'].abs().idxmax()]:+.2f} pp")
c3.metric("Peak unemployment change", f"{irf['unemployment_change_pct'].iloc[irf['unemployment_change_pct'].abs().idxmax()]:+.2f} pp")

st.subheader("How aggressive should the central bank be?")
shock = st.radio("Shock type", ["cost_push", "demand"], horizontal=True,
                 format_func=lambda s: "Supply shock" if s == "cost_push" else "Demand shock")
t = policy_tradeoff(params, shock, 1.0)
st.plotly_chart(
    px.line(t, x="inflation_loss", y="output_loss", hover_data=["phi_pi"], markers=True,
            labels={"inflation_loss": "Inflation volatility (sum of squares)",
                    "output_loss": "Output volatility (sum of squares)"}),
    width="stretch",
)
st.caption(
    "Each point is a different phi_pi. For a **supply shock**, a tougher central bank buys lower inflation "
    "at the cost of a deeper recession: a real trade-off. For a **demand shock**, being tougher lowers both "
    "(economists call this the 'divine coincidence')."
)
