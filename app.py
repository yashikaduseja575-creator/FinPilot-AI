import io
from datetime import datetime

import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(
    page_title="FinPilot AI | Financial Intelligence",
    page_icon="📊",
    layout="wide",
)

REQUIRED_METRICS = [
    "revenue", "cost_of_goods_sold", "gross_profit", "operating_expenses",
    "ebitda", "ebit", "interest_expense", "profit_before_tax", "tax_expense",
    "profit_after_tax", "cash_and_bank", "trade_receivables", "inventory",
    "current_assets", "total_assets", "trade_payables", "short_term_debt",
    "long_term_debt", "current_liabilities", "total_liabilities", "equity",
]

DISPLAY_NAMES = {
    "revenue": "Revenue",
    "cost_of_goods_sold": "Cost of goods sold",
    "gross_profit": "Gross profit",
    "operating_expenses": "Operating expenses",
    "ebitda": "EBITDA",
    "ebit": "EBIT",
    "interest_expense": "Interest expense",
    "profit_before_tax": "Profit before tax",
    "tax_expense": "Tax expense",
    "profit_after_tax": "Profit after tax",
    "cash_and_bank": "Cash and bank",
    "trade_receivables": "Trade receivables",
    "inventory": "Inventory",
    "current_assets": "Current assets",
    "total_assets": "Total assets",
    "trade_payables": "Trade payables",
    "short_term_debt": "Short-term debt",
    "long_term_debt": "Long-term debt",
    "current_liabilities": "Current liabilities",
    "total_liabilities": "Total liabilities",
    "equity": "Equity",
}

st.markdown("""
<style>
.block-container {padding-top: 2rem; padding-bottom: 3rem; max-width: 1400px;}
.hero {padding: 1.4rem 1.6rem; border-radius: 18px; background: linear-gradient(115deg,#10243b,#174b61); color: white; margin-bottom: 1rem;}
.hero h1 {margin:0; font-size:2.1rem;}
.hero p {margin:.4rem 0 0 0; color:#d8e7ef;}
.small-note {color:#7b8794; font-size:.88rem;}
.metric-card {padding: 1rem; border:1px solid rgba(128,128,128,.25); border-radius:14px;}
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="hero">
  <h1>FinPilot AI</h1>
  <p>Financial Statement Analysis · Decision Support · Automation</p>
</div>
""", unsafe_allow_html=True)

st.caption("Prototype 01 · Financial analysis engine · Uses the figures you provide; it does not replace professional review.")

with st.sidebar:
    st.header("FinPilot workspace")
    st.markdown("**Module 01**")
    st.write("Financial statement analysis")
    st.divider()
    st.markdown("**How to use**")
    st.write("1. Download the input template.")
    st.write("2. Enter current and prior-period figures.")
    st.write("3. Upload the completed CSV.")
    st.write("4. Review the ratios and observations.")
    st.divider()
    st.caption("For this prototype, use anonymised or synthetic data. Do not upload confidential client information.")

template = pd.DataFrame({
    "metric": REQUIRED_METRICS,
    "current_period": [0] * len(REQUIRED_METRICS),
    "prior_period": [0] * len(REQUIRED_METRICS),
})
template_bytes = template.to_csv(index=False).encode("utf-8")
st.download_button(
    "⬇ Download financial input template",
    data=template_bytes,
    file_name="finpilot_financial_input_template.csv",
    mime="text/csv",
)

uploaded = st.file_uploader("Upload your completed financial data (CSV)", type=["csv"])

if uploaded is None:
    st.info("Start by downloading the template, entering figures and uploading the completed CSV.")
    st.subheader("What this prototype analyses")
    c1, c2, c3 = st.columns(3)
    c1.markdown("**Profitability**\n\nGross margin, EBITDA margin and net profit margin.")
    c2.markdown("**Liquidity**\n\nCurrent ratio, quick ratio and working capital.")
    c3.markdown("**Solvency**\n\nDebt-equity and total liabilities to assets.")
    st.stop()

try:
    raw = pd.read_csv(uploaded)
except Exception as exc:
    st.error(f"We could not read this CSV file: {exc}")
    st.stop()

expected_columns = {"metric", "current_period", "prior_period"}
if not expected_columns.issubset(set(raw.columns)):
    st.error("The CSV must contain these exact columns: metric, current_period, prior_period.")
    st.stop()

raw["metric"] = raw["metric"].astype(str).str.strip().str.lower()
if raw["metric"].duplicated().any():
    duplicates = raw.loc[raw["metric"].duplicated(), "metric"].tolist()
    st.error(f"Duplicate metric names found: {', '.join(duplicates)}. Keep one row per metric.")
    st.stop()

for col in ["current_period", "prior_period"]:
    raw[col] = pd.to_numeric(raw[col], errors="coerce")

missing_metrics = [m for m in REQUIRED_METRICS if m not in set(raw["metric"])]
if missing_metrics:
    st.error("The following required metrics are missing: " + ", ".join(missing_metrics))
    st.stop()

data = raw.set_index("metric")
if data[["current_period", "prior_period"]].isna().any().any():
    st.error("Some financial values are blank or non-numeric. Please enter numeric values (use 0 where not applicable).")
    st.stop()

current = data["current_period"].to_dict()
prior = data["prior_period"].to_dict()

def safe_divide(numerator, denominator):
    if denominator is None or denominator == 0:
        return None
    return numerator / denominator

def pct(value):
    return None if value is None else value * 100

def fmt_percent(value):
    return "N/A" if value is None else f"{value:.2f}%"

def fmt_ratio(value):
    return "N/A" if value is None else f"{value:.2f}x"

def fmt_amount(value):
    return "N/A" if value is None else f"{value:,.2f}"

def calculate(v):
    total_debt = v["short_term_debt"] + v["long_term_debt"]
    return {
        "Revenue growth": safe_divide(v["revenue"] - prior["revenue"], abs(prior["revenue"])) if v is current else None,
        "Gross profit margin": safe_divide(v["gross_profit"], v["revenue"]),
        "EBITDA margin": safe_divide(v["ebitda"], v["revenue"]),
        "Net profit margin": safe_divide(v["profit_after_tax"], v["revenue"]),
        "Current ratio": safe_divide(v["current_assets"], v["current_liabilities"]),
        "Quick ratio": safe_divide(v["current_assets"] - v["inventory"], v["current_liabilities"]),
        "Debt-equity ratio": safe_divide(total_debt, v["equity"]),
        "Liabilities to assets": safe_divide(v["total_liabilities"], v["total_assets"]),
        "Return on equity": safe_divide(v["profit_after_tax"], v["equity"]),
        "Working capital": v["current_assets"] - v["current_liabilities"],
        "Total debt": total_debt,
    }

current_metrics = calculate(current)
prior_metrics = calculate(prior)
current_metrics["Revenue growth"] = safe_divide(current["revenue"] - prior["revenue"], abs(prior["revenue"]))

st.success("Financial data loaded successfully.")
st.caption("Amounts are shown in the same currency and unit as your uploaded file. Ratios are calculated from the supplied figures.")

st.subheader("Financial snapshot")
a, b, c, d = st.columns(4)
a.metric("Revenue", fmt_amount(current["revenue"]),
         delta=(f"{current_metrics['Revenue growth']*100:.2f}%" if current_metrics["Revenue growth"] is not None else None))
b.metric("Gross profit", fmt_amount(current["gross_profit"]))
c.metric("EBITDA", fmt_amount(current["ebitda"]))
d.metric("Profit after tax", fmt_amount(current["profit_after_tax"]))

st.subheader("Key financial ratios")
ratio_names = [
    "Gross profit margin", "EBITDA margin", "Net profit margin",
    "Current ratio", "Quick ratio", "Debt-equity ratio",
    "Liabilities to assets", "Return on equity",
]
ratio_rows = []
for name in ratio_names:
    cv, pv = current_metrics[name], prior_metrics[name]
    ratio_rows.append({
        "Metric": name,
        "Current period": fmt_percent(pct(cv)) if "margin" in name.lower() or name == "Return on equity" or name == "Liabilities to assets" else fmt_ratio(cv),
        "Prior period": fmt_percent(pct(pv)) if "margin" in name.lower() or name == "Return on equity" or name == "Liabilities to assets" else fmt_ratio(pv),
    })
st.dataframe(pd.DataFrame(ratio_rows), use_container_width=True, hide_index=True)

st.subheader("Period comparison")
chart_data = pd.DataFrame({
    "Financial metric": ["Revenue", "Gross profit", "EBITDA", "Profit after tax"],
    "Current period": [current[k] for k in ["revenue", "gross_profit", "ebitda", "profit_after_tax"]],
    "Prior period": [prior[k] for k in ["revenue", "gross_profit", "ebitda", "profit_after_tax"]],
})
chart_long = chart_data.melt(id_vars="Financial metric", var_name="Period", value_name="Amount")
fig = px.bar(chart_long, x="Financial metric", y="Amount", color="Period", barmode="group",
             title="Selected financial metrics")
fig.update_layout(legend_title_text="", margin=dict(l=10, r=10, t=55, b=10))
st.plotly_chart(fig, use_container_width=True)

st.subheader("Automated observations")
observations = []
growth = current_metrics["Revenue growth"]
if growth is not None:
    if growth > 0:
        observations.append(f"Revenue increased by {growth*100:.2f}% compared with the prior period.")
    elif growth < 0:
        observations.append(f"Revenue decreased by {abs(growth)*100:.2f}% compared with the prior period.")
    else:
        observations.append("Revenue remained unchanged compared with the prior period.")

gpm_now, gpm_prev = current_metrics["Gross profit margin"], prior_metrics["Gross profit margin"]
if gpm_now is not None and gpm_prev is not None:
    change_pp = (gpm_now - gpm_prev) * 100
    observations.append(f"Gross profit margin {'improved' if change_pp > 0 else 'declined' if change_pp < 0 else 'was unchanged'} by {abs(change_pp):.2f} percentage points.")

cr = current_metrics["Current ratio"]
if cr is not None:
    if cr < 1:
        observations.append("Current ratio is below 1.0x; current liabilities exceed current assets. Review near-term liquidity.")
    else:
        observations.append(f"Current ratio is {cr:.2f}x. Assess this alongside the quality and timing of current assets and liabilities.")

qr = current_metrics["Quick ratio"]
if qr is not None and qr < 1:
    observations.append("Quick ratio is below 1.0x; liquidity excluding inventory may require attention.")

de = current_metrics["Debt-equity ratio"]
if de is not None:
    observations.append(f"Debt-equity ratio is {de:.2f}x. Consider debt maturity, interest cost and cash-flow capacity when assessing leverage.")

if not observations:
    observations.append("No observations could be generated from the available values.")

for item in observations:
    st.markdown(f"- {item}")

st.warning("These are rule-based observations, not an audit conclusion, credit opinion or investment recommendation. Interpret ratios in the context of the entity, industry, accounting policies and source data.")

report = [
    "# FinPilot AI – Financial Analysis Summary",
    f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}",
    "",
    "## Key figures",
    f"- Revenue: {fmt_amount(current['revenue'])}",
    f"- Gross profit: {fmt_amount(current['gross_profit'])}",
    f"- EBITDA: {fmt_amount(current['ebitda'])}",
    f"- Profit after tax: {fmt_amount(current['profit_after_tax'])}",
    "",
    "## Observations",
] + [f"- {x}" for x in observations] + [
    "",
    "Note: Rule-based prototype output. Subject to professional review and validation."
]
st.download_button(
    "⬇ Download analysis summary",
    data="\n".join(report).encode("utf-8"),
    file_name="finpilot_analysis_summary.md",
    mime="text/markdown",
)

with st.expander("View uploaded data"):
    display = raw.copy()
    display["Metric"] = display["metric"].map(DISPLAY_NAMES).fillna(display["metric"])
    st.dataframe(display[["Metric", "current_period", "prior_period"]], use_container_width=True, hide_index=True)
