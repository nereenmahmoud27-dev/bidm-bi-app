"""Executive BI Dashboard - Online Retail (UCI), Dec 2010 - Dec 2011."""
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="Online Retail BI Dashboard", page_icon="📊", layout="wide")

DATA_PATH = Path(__file__).parent / "data" / "online_retail_clean.csv.gz"
DAY_ORDER = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]

# ---- Dark navy palette -------------------------------------------------------
BLUE = "#3B82F6"
CYAN = "#38BDF8"
BLUES = ["#1D4ED8", "#2563EB", "#3B82F6", "#38BDF8", "#22D3EE", "#6366F1", "#818CF8", "#A78BFA", "#7DD3FC", "#93C5FD"]
HEAT = ["#12203A", "#1D4ED8", "#38BDF8", "#E0F2FE"]

st.markdown(
    """
    <style>
    [data-testid="stMetric"] {
        background: #111B2E; border: 1px solid #1E2D4A; border-radius: 12px; padding: 14px 16px;
    }
    [data-testid="stMetricLabel"] { color: #93A4C3; }
    h1, h2, h3 { letter-spacing: -0.3px; }
    </style>
    """,
    unsafe_allow_html=True,
)


def style(fig):
    """Same dark look for every chart: transparent background so it blends with the page."""
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font_color="#E6EDF7",
        margin=dict(l=10, r=10, t=30, b=10),
    )
    fig.update_xaxes(gridcolor="#1E2D4A")
    fig.update_yaxes(gridcolor="#1E2D4A")
    return fig


@st.cache_data
def load_data() -> pd.DataFrame:
    df = pd.read_csv(DATA_PATH, parse_dates=["InvoiceDate"], dtype={"InvoiceNo": str, "StockCode": str})
    df["Date"] = df["InvoiceDate"].dt.date
    return df


def money(x: float) -> str:
    if abs(x) >= 1_000_000:
        return f"£{x / 1_000_000:.2f}M"
    return f"£{x:,.0f}"


df = load_data()

# ------------------------------------------------------------------ Sidebar filters
st.sidebar.header("Filters")
min_d, max_d = df["Date"].min(), df["Date"].max()
date_range = st.sidebar.date_input("Date range", (min_d, max_d), min_value=min_d, max_value=max_d)
countries = sorted(df["Country"].unique())
sel_countries = st.sidebar.multiselect("Country", countries, default=countries)
sel_days = st.sidebar.multiselect("Weekday", DAY_ORDER, default=[d for d in DAY_ORDER if d in df["Weekday"].unique()])
hide_outliers = st.sidebar.checkbox("Exclude extreme orders (> £10,000 per order line)", value=False)

if not isinstance(date_range, tuple) or len(date_range) != 2:
    st.info("Pick both a start and an end date in the sidebar.")
    st.stop()
start, end = date_range


def apply_filters(frame: pd.DataFrame, s, e) -> pd.DataFrame:
    out = frame[(frame["Date"] >= s) & (frame["Date"] <= e)]
    out = out[out["Country"].isin(sel_countries) & out["Weekday"].isin(sel_days)]
    if hide_outliers:
        out = out[out["Revenue"] <= 10_000]
    return out


filtered = apply_filters(df, start, end)
if filtered.empty:
    st.warning("No data matches these filters. Widen the date range or select more countries/weekdays.")
    st.stop()

# Previous period of the same length (for KPI deltas)
span = (end - start).days + 1
prev_end = start - pd.Timedelta(days=1)
prev_start = prev_end - pd.Timedelta(days=span - 1)
previous = apply_filters(df, prev_start, prev_end)


def kpis(frame: pd.DataFrame) -> dict:
    orders = frame["InvoiceNo"].nunique()
    known = frame.dropna(subset=["CustomerID"])
    customers = known["CustomerID"].nunique()
    revenue = frame["Revenue"].sum()
    return {
        "revenue": revenue,
        "orders": orders,
        "customers": customers,
        "aov": revenue / orders if orders else 0,
        "rpc": known["Revenue"].sum() / customers if customers else 0,
    }


cur = kpis(filtered)
prev = kpis(previous) if not previous.empty else None


def delta(key: str):
    if not prev or not prev[key]:
        return None
    return f"{(cur[key] / prev[key] - 1) * 100:+.1f}% vs previous period"


# ------------------------------------------------------------------ Header + KPI cards
st.title("📊 Online Retail - Executive BI Dashboard")
st.caption("UK-based online gift retailer · transactions Dec 2010 - Dec 2011 · cancelled orders removed")

if end >= pd.Timestamp("2011-12-01").date():
    st.info("Note: December 2011 is a partial month (data ends on 9 Dec), so don't compare it with full months.")

c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("Revenue", money(cur["revenue"]), delta("revenue"))
c2.metric("Orders", f"{cur['orders']:,}", delta("orders"))
c3.metric("Customers", f"{cur['customers']:,}", delta("customers"))
c4.metric("Avg Order Value", f"£{cur['aov']:,.2f}", delta("aov"))
c5.metric("Revenue / Customer", money(cur["rpc"]), delta("rpc"))
if prev is None:
    st.caption("No earlier data exists for the previous-period comparison, so deltas are hidden.")

# ------------------------------------------------------------------ Automated insight
monthly = filtered.groupby("YearMonth", as_index=False)["Revenue"].sum()
best_month = monthly.loc[monthly["Revenue"].idxmax()]
by_country = filtered.groupby("Country")["Revenue"].sum().sort_values(ascending=False)
top_country, top_share = by_country.index[0], by_country.iloc[0] / by_country.sum() * 100
by_day = filtered.groupby("Weekday")["Revenue"].sum()
best_day = by_day.idxmax()
st.success(
    f"💡 **Insight:** Peak month is **{best_month['YearMonth']}** ({money(best_month['Revenue'])}). "
    f"**{top_country}** drives **{top_share:.0f}%** of revenue in this selection, "
    f"and **{best_day}** is the strongest trading day."
)

# ------------------------------------------------------------------ Charts
st.subheader("Revenue trend")
fig_trend = px.line(monthly, x="YearMonth", y="Revenue", markers=True, labels={"YearMonth": "Month", "Revenue": "Revenue (£)"}, color_discrete_sequence=[CYAN])
st.plotly_chart(style(fig_trend), width="stretch", theme=None)

left, right = st.columns(2)
with left:
    st.subheader("Comparison")
    view = st.radio("Compare top 10 by", ["Country", "Product"], horizontal=True)
    key = "Country" if view == "Country" else "Description"
    top = filtered.groupby(key)["Revenue"].sum().nlargest(10).sort_values().reset_index()
    fig_bar = px.bar(top, x="Revenue", y=key, orientation="h", labels={"Revenue": "Revenue (£)"}, color_discrete_sequence=[BLUE])
    st.plotly_chart(style(fig_bar), width="stretch", theme=None)
with right:
    st.subheader("When do customers buy?")
    heat = filtered.pivot_table(index="Weekday", columns="Hour", values="Revenue", aggfunc="sum").reindex(
        [d for d in DAY_ORDER if d in filtered["Weekday"].unique()]
    )
    fig_heat = px.imshow(heat, aspect="auto", color_continuous_scale=HEAT, labels={"color": "Revenue (£)", "x": "Hour"})
    st.plotly_chart(style(fig_heat), width="stretch", theme=None)

st.subheader("Relationship: order frequency vs. customer value")
known = filtered.dropna(subset=["CustomerID"])
cust = known.groupby("CustomerID").agg(
    Orders=("InvoiceNo", "nunique"), Revenue=("Revenue", "sum"), Country=("Country", "first")
).reset_index()
fig_sc = px.scatter(
    cust, x="Orders", y="Revenue", color="Country", hover_data=["CustomerID"], log_y=True,
    labels={"Revenue": "Total revenue (£, log scale)"}, color_discrete_sequence=BLUES + px.colors.qualitative.Pastel,
)
st.plotly_chart(style(fig_sc), width="stretch", theme=None)

st.subheader("Drill-down: Country → Product (click a country to zoom in)")
tm = filtered.groupby(["Country", "Description"], as_index=False)["Revenue"].sum()
tm = tm.sort_values("Revenue", ascending=False).groupby("Country").head(15)
fig_tm = px.treemap(tm, path=[px.Constant("All"), "Country", "Description"], values="Revenue", color_discrete_sequence=BLUES)
st.plotly_chart(style(fig_tm), width="stretch", theme=None)

# ------------------------------------------------------------------ Download
invoices = (
    filtered.groupby(["InvoiceNo", "InvoiceDate", "CustomerID", "Country"], dropna=False)
    .agg(Items=("Quantity", "sum"), Revenue=("Revenue", "sum"))
    .reset_index()
)
st.download_button(
    "⬇️ Download filtered orders (CSV, one row per invoice)",
    invoices.to_csv(index=False).encode("utf-8"),
    file_name="filtered_orders.csv",
    mime="text/csv",
)
