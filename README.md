# Online Retail - Executive BI Dashboard

Interactive business intelligence dashboard built with **Streamlit** and **Plotly** on real e-commerce transactions.

**Live app:** https://online-retail-bi.streamlit.app

![Dashboard screenshot](screenshot.png)

## About the data
- **Source:** UCI *Online Retail* dataset: transactions of a UK-based online gift retailer, 1 Dec 2010 - 9 Dec 2011.
- **Cleaned dataset:** 524,878 order lines, 19,960 orders, 4,338 identified customers, 38 countries, about £10.6M revenue.
- **Cleaning steps:** removed cancelled invoices, zero or negative quantities and prices, rows with no product description and duplicate rows. Added `Revenue` (quantity x unit price), `YearMonth`, `Weekday` and `Hour`.
- Rows without a `CustomerID` (about 25%) were kept for revenue figures, but are excluded from customer metrics.

## What the dashboard shows
- **Filters:** date range, country, weekday, and an option to exclude extreme order lines.
- **KPIs:** revenue, orders, customers, average order value and revenue per customer, with change vs. the previous period.
- **Charts:** monthly revenue trend, top 10 countries/products, purchase-time heatmap, customer scatter (order frequency vs. value) and a Country -> Product drill-down treemap.
- **Automated insight** that updates with the filters, and a CSV download of the filtered orders.

## Business recommendations
1. **Plan for the autumn peak.** September-November generated about 40% of all Jan-Nov 2011 revenue, and November alone was about 2.2x the Jan-Aug monthly average. Build stock and launch campaigns by late summer, and schedule logistics and customer-service capacity for Q4.
2. **Protect the top customers and win back one-time buyers.** The top 10% of identified customers generate about 61% of identified-customer revenue, while about 34% of customers ordered only once. Assign account management and loyalty offers to the top group, and run a reactivation campaign for single-order customers.
3. **Grow international wholesale accounts.** Outside the UK there is about 15% of revenue, but the average order is about £845 vs. £500 in the UK. The Netherlands and Australia show very large orders from only 9 customers each, while Germany and France have broader customer bases (94 and 87 customers). Target them with wholesale-style bundles and volume pricing.

## Data notes
- December 2011 is a **partial month** (data ends on 9 Dec), so it should not be compared with full months.
- Some top "products" are not merchandise (e.g. *Dotcom Postage*), and one very large order (about £168K) distorts totals. Use the *Exclude extreme orders* filter to remove it.
- Cancelled orders were removed, so figures show gross sales rather than net of returns.

## Run locally
```bash
python -m venv .venv
.venv\Scripts\Activate.ps1        # Windows PowerShell
pip install -r requirements.txt
streamlit run app.py
```

## Tech stack
Python, Streamlit, Plotly, pandas.
