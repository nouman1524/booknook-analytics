from pathlib import Path

import pandas as pd
import streamlit as st

st.set_page_config(page_title="BookNook Dashboard", page_icon="📚", layout="wide")

DATA_FILE = Path(__file__).parent / "data" / "processed" / "sales_lines.csv"


@st.cache_data
def load_data():
    return pd.read_csv(DATA_FILE, parse_dates=["order_date"])


df = load_data()

# ---- sidebar filters
st.sidebar.header("Filters")
cities = sorted(df["city"].unique())
genres = sorted(df["category"].unique())
sel_cities = st.sidebar.multiselect("City", cities, default=cities)
sel_genres = st.sidebar.multiselect("Genre", genres, default=genres)

filtered = df[df["city"].isin(sel_cities) & df["category"].isin(sel_genres)]
completed = filtered[filtered["status"] == "Completed"]

st.title("📚 BookNook Books: Sales Dashboard")
st.caption("Synthetic data, April to September 2026. Revenue = completed orders, in PKR.")

if completed.empty:
    st.warning("No completed orders match these filters.")
    st.stop()

# ---- KPI cards
revenue = completed["line_total"].sum()
orders = completed["order_id"].nunique()

c1, c2, c3, c4 = st.columns(4)
c1.metric("Revenue (PKR)", f"{revenue:,.0f}")
c2.metric("Completed orders", f"{orders:,}")
c3.metric("Avg order value (PKR)", f"{revenue / orders:,.0f}")
c4.metric("Buying customers", f"{completed['customer_id'].nunique():,}")

# ---- row 1: trend and genres
left, right = st.columns(2)

with left:
    st.subheader("Monthly revenue")
    monthly = completed.groupby(completed["order_date"].dt.strftime("%Y-%m"))["line_total"].sum()
    st.line_chart(monthly, x_label="Month", y_label="Revenue (PKR)")

with right:
    st.subheader("Revenue by genre")
    by_genre = completed.groupby("category")["line_total"].sum().reset_index()
    st.bar_chart(by_genre, x="category", y="line_total", sort="-line_total", horizontal=True,
                 x_label="Genre", y_label="Revenue (PKR)")

# ---- row 2: cities and top books
left, right = st.columns(2)

with left:
    st.subheader("Revenue by city")
    by_city = completed.groupby("city")["line_total"].sum().reset_index()
    st.bar_chart(by_city, x="city", y="line_total", sort="-line_total", horizontal=True,
                 x_label="City", y_label="Revenue (PKR)")

with right:
    st.subheader("Top 10 books by revenue")
    top_books = (completed.groupby(["product_name", "category"])["line_total"].sum()
                 .sort_values(ascending=False).head(10).reset_index()
                 .rename(columns={"product_name": "Book", "category": "Genre",
                                  "line_total": "Revenue (PKR)"}))
    st.dataframe(top_books, hide_index=True)