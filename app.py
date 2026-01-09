import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

st.set_page_config(page_title="Pharma Sales Dashboard", layout="wide")

# ============================
# Load Data
# ============================
@st.cache_data
def load_data():
    df = pd.read_csv("SALES.csv")
    df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"], errors="coerce")
    df["TotalValue"] = df["ValueNp"]
    return df

df = load_data()

# ============================
# Sidebar Filters
# ============================
st.sidebar.header("Filters")

teams = st.sidebar.multiselect(
    "Select Team",
    options=df["TeamName"].unique(),
    default=df["TeamName"].unique()
)

products = st.sidebar.multiselect(
    "Select Product",
    options=df["ProductName"].unique(),
    default=df["ProductName"].unique()
)

distributors = st.sidebar.multiselect(
    "Select Distributor",
    options=df["DistributorName"].unique(),
    default=df["DistributorName"].unique()
)

date_range = st.sidebar.date_input(
    "Select Date Range",
    value=(df["InvoiceDate"].min(), df["InvoiceDate"].max())
)

# ============================
# Apply Filters
# ============================
df_filtered = df[
    (df["TeamName"].isin(teams)) &
    (df["ProductName"].isin(products)) &
    (df["DistributorName"].isin(distributors)) &
    (df["InvoiceDate"] >= pd.to_datetime(date_range[0])) &
    (df["InvoiceDate"] <= pd.to_datetime(date_range[1]))
]

# ============================
# KPI Cards
# ============================
total_sales = df_filtered["TotalValue"].sum()
total_units = df_filtered["Units"].sum()
avg_discount = df_filtered["Discount"].mean()
unique_clients = df_filtered["ClientName"].nunique()

col1, col2, col3, col4 = st.columns(4)
col1.metric("💰 Total Sales", f"{total_sales:,.0f}")
col2.metric("📦 Total Units Sold", f"{total_units:,.0f}")
col3.metric("🔻 Avg Discount", f"{avg_discount:.2f}")
col4.metric("👥 Unique Clients", unique_clients)

st.markdown("---")

# ============================
# Monthly Sales Trend
# ============================
st.subheader("📅 Monthly Sales Trend")

monthly = df_filtered.groupby(df_filtered["InvoiceDate"].dt.to_period("M"))["TotalValue"].sum()

fig, ax = plt.subplots(figsize=(14, 5))
monthly.plot(kind="bar", ax=ax)
ax.set_title("Monthly Sales Trend")
ax.set_ylabel("Sales")
plt.xticks(rotation=45)
st.pyplot(fig)

# ============================
# Team-wise Sales
# ============================
st.subheader("🏆 Team-wise Sales Performance")

team_sales = df_filtered.groupby("TeamName")["TotalValue"].sum().sort_values(ascending=False)

fig2, ax2 = plt.subplots(figsize=(12, 5))
team_sales.plot(kind="bar", ax=ax2, color="orange")
ax2.set_title("Team-wise Sales")
st.pyplot(fig2)

# ============================
# Product-wise Sales
# ============================
st.subheader("💊 Top Products")

product_sales = df_filtered.groupby("ProductName")["TotalValue"].sum().sort_values(ascending=False).head(20)

fig3, ax3 = plt.subplots(figsize=(12, 5))
product_sales.plot(kind="bar", ax=ax3, color="green")
ax3.set_title("Top Selling Products")
st.pyplot(fig3)

# ============================
# Distributor Performance
# ============================
st.subheader("🏢 Distributor Performance")

dist_sales = df_filtered.groupby("DistributorName")["TotalValue"].sum().sort_values(ascending=False).head(20)

fig4, ax4 = plt.subplots(figsize=(12, 5))
dist_sales.plot(kind="bar", ax=ax4, color="purple")
ax4.set_title("Top Distributors")
st.pyplot(fig4)

# ============================
# Client Type Breakdown
# ============================
st.subheader("🧮 Client Type Breakdown")

client_type_sales = df_filtered.groupby("ClientType")["TotalValue"].sum()

fig5, ax5 = plt.subplots(figsize=(6, 6))
ax5.ppie(client_type_sales, labels=client_type_sales.index, autopct="%1.1f%%")
ax5.set_title("Client Type Distribution")
st.pyplot(fig5)
