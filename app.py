import streamlit as st
import pandas as pd
import plotly.express as px

# ----------------------------
# Page config
# ----------------------------
st.set_page_config(
    page_title="Sales Performance Dashboard",
    page_icon="📊",
    layout="wide"
)

# ----------------------------
# Load data
# ----------------------------
@st.cache_data
def load_data():
    df = pd.read_csv("cleaned_sales_data.csv")
    df["Date"] = pd.to_datetime(df["Date"])
    return df

with st.spinner("Loading dashboard..."):
    df = load_data()

# ----------------------------
# Sidebar filters
# ----------------------------
st.sidebar.header("Filters")

# City filter
city_filter = st.sidebar.multiselect(
    "Select City",
    options=sorted(df["City"].unique()),
    default=sorted(df["City"].unique())
)

# Product line filter
product_filter = st.sidebar.multiselect(
    "Select Product Line",
    options=sorted(df["Product line"].unique()),
    default=sorted(df["Product line"].unique())
)

# Year filter
years = df["Year"].sort_values().unique()
year_filter = st.sidebar.selectbox("Select Year", options=years, index=len(years)-1)

# Month filter
months = df["Month_Name"].unique()
month_filter = st.sidebar.multiselect("Select Month(s)", options=months, default=months)

# ----------------------------
# Apply filters
# ----------------------------
filtered_df = df[
    (df["City"].isin(city_filter)) &
    (df["Product line"].isin(product_filter)) &
    (df["Year"] == year_filter) &
    (df["Month_Name"].isin(month_filter))
]

if filtered_df.empty:
    st.warning("No data available for selected filters.")
    st.stop()

# ----------------------------
# KPI calculations
# ----------------------------
total_revenue = filtered_df["Revenue"].sum()
total_orders = filtered_df.shape[0]
avg_order_value = total_revenue / total_orders if total_orders > 0 else 0
total_profit = filtered_df["Profit"].sum()

# ----------------------------
# Main title
# ----------------------------
st.title("📊 Sales Performance Dashboard")
st.markdown("Analyze your sales performance across regions, products, and time periods.")

# ----------------------------
# KPI cards
# ----------------------------
col1, col2, col3, col4 = st.columns(4)
col1.metric("Total Revenue", f"${total_revenue:,.0f}")
col2.metric("Total Orders", total_orders)
col3.metric("Avg Order Value", f"${avg_order_value:,.2f}")
col4.metric("Total Profit", f"${total_profit:,.0f}")

# ----------------------------
# Monthly Revenue Comparison (Bar Chart)
# ----------------------------
monthly_revenue = (
    filtered_df.groupby("Month_Name")["Revenue"]
    .sum()
    .reindex(months)  # preserve month order
    .reset_index()
)

fig_monthly = px.bar(
    monthly_revenue,
    x="Month_Name",
    y="Revenue",
    title=f"Revenue Comparison by Month ({year_filter})",
    text="Revenue",
    color="Revenue",
    color_continuous_scale="Blues"
)
st.plotly_chart(fig_monthly, use_container_width=True)

# ----------------------------
# Revenue by City (Bar Chart)
# ----------------------------
city_sales = (
    filtered_df.groupby("City")["Revenue"].sum().reset_index()
)

fig_city = px.bar(
    city_sales,
    x="City",
    y="Revenue",
    title="Revenue by City",
    text="Revenue",
    color="Revenue",
    color_continuous_scale="Oranges"
)
st.plotly_chart(fig_city, use_container_width=True)

# ----------------------------
# Product Line Distribution (Pie Chart)
# ----------------------------
product_sales = (
    filtered_df.groupby("Product line")["Revenue"].sum().reset_index()
)

fig_product = px.pie(
    product_sales,
    names="Product line",
    values="Revenue",
    title="Sales Distribution by Product Line"
)
st.plotly_chart(fig_product, use_container_width=True)

# ----------------------------
# Avg Unit Price vs Revenue (Optional Line Chart)
# ----------------------------
# Aggregate by Month to make a meaningful line chart
# unitprice_trend = (
#     filtered_df.groupby("Month_Name")[["Unit price", "Revenue"]].mean()
#     .reindex(months)
#     .reset_index()
# )

# fig_unitprice = px.line(
#     unitprice_trend,
#     x="Month_Name",
#     y="Revenue",
#     title="Average Revenue per Month (Unit Price aggregated)",
#     markers=True,
#     text="Revenue"
# )
# st.plotly_chart(fig_unitprice, use_container_width=True)

# ----------------------------
# Raw data
# ----------------------------
with st.expander("View Raw Data"):
    st.dataframe(filtered_df)
