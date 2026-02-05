import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

# -------------------------------------------------
# Page Configuration
# -------------------------------------------------
st.set_page_config(
    page_title="SkyCity DSS Dashboard",
    layout="wide"
)

st.title("🍽️ SkyCity Auckland Restaurants & Bars")
st.subheader("Order Channel Performance & Market Share Analytics")
st.caption("AI Internship Project – Streamlit Decision Support System")

# -------------------------------------------------
# Load Data
# -------------------------------------------------
@st.cache_data
def load_data():
    return pd.read_csv("SkyCity Auckland Restaurants & Bars.csv")

df = load_data()

# -------------------------------------------------
# Feature Engineering
# -------------------------------------------------
df['TotalRevenue'] = (
    df['InStoreRevenue']
    + df['UberEatsRevenue']
    + df['DoorDashRevenue']
    + df['SelfDeliveryRevenue']
)

df['TotalNetProfit'] = (
    df['InStoreNetProfit']
    + df['UberEatsNetProfit']
    + df['DoorDashNetProfit']
    + df['SelfDeliveryNetProfit']
)

df['ProfitMargin_%'] = (df['TotalNetProfit'] / df['TotalRevenue']) * 100

df['DeliveryDependency_%'] = (
    df['UE_share'] + df['DD_share'] + df['SD_share']
) * 100

def strategy_logic(row):
    if row['GrowthFactor'] > 1.1 and row['ProfitMargin_%'] > 20:
        return "Aggressive Expansion"
    elif row['GrowthFactor'] > 1.0:
        return "Controlled Growth"
    else:
        return "Optimization Required"

df['StrategyRecommendation'] = df.apply(strategy_logic, axis=1)

# Replace any NaN values globally
df = df.fillna(0)

# -------------------------------------------------
# Sidebar Filters
# -------------------------------------------------
st.sidebar.header("🔎 Dashboard Filters")

segment_filter = st.sidebar.multiselect(
    "Select Segment",
    sorted(df['Segment'].unique()),
    default=sorted(df['Segment'].unique())
)

cuisine_filter = st.sidebar.multiselect(
    "Select Cuisine Type",
    sorted(df['CuisineType'].unique()),
    default=sorted(df['CuisineType'].unique())
)

filtered_df = df[
    (df['Segment'].isin(segment_filter)) &
    (df['CuisineType'].isin(cuisine_filter))
]

# -------------------------------------------------
# KPI Section
# -------------------------------------------------
st.subheader("📊 Key Performance Indicators")

k1, k2, k3, k4 = st.columns(4)

k1.metric("Total Revenue", f"${filtered_df['TotalRevenue'].sum():,.0f}")
k2.metric("Total Net Profit", f"${filtered_df['TotalNetProfit'].sum():,.0f}")
k3.metric("Average Profit Margin", f"{filtered_df['ProfitMargin_%'].mean():.2f}%")
k4.metric("Average Growth Factor", f"{filtered_df['GrowthFactor'].mean():.2f}")

st.divider()

# -------------------------------------------------
# Safe Pie Chart Function
# -------------------------------------------------
def safe_pie(values, labels, title):
    values = pd.Series(values).fillna(0)

    if values.sum() <= 0:
        st.warning(f"No data available for {title}")
        return

    fig, ax = plt.subplots()
    ax.pie(values, labels=labels, autopct="%1.1f%%", startangle=140)
    ax.set_title(title)
    st.pyplot(fig)

# -------------------------------------------------
# Chart 1: Top 10 Restaurants by Total Revenue
# -------------------------------------------------
st.subheader("Top 10 Restaurants by Total Revenue")

top_rev = filtered_df.sort_values(
    by="TotalRevenue", ascending=False
).head(10)

fig, ax = plt.subplots()
ax.barh(top_rev['RestaurantName'], top_rev['TotalRevenue'])
ax.invert_yaxis()
ax.set_xlabel("Total Revenue")
st.pyplot(fig)

# -------------------------------------------------
# Chart 2: Top 10 Restaurants by Total Net Profit
# -------------------------------------------------
st.subheader("Top 10 Restaurants by Total Net Profit")

top_profit = filtered_df.sort_values(
    by="TotalNetProfit", ascending=False
).head(10)

fig, ax = plt.subplots()
ax.barh(top_profit['RestaurantName'], top_profit['TotalNetProfit'])
ax.invert_yaxis()
ax.set_xlabel("Total Net Profit")
st.pyplot(fig)

# -------------------------------------------------
# Chart 3: Average Order Channel Share
# -------------------------------------------------
st.subheader("Average Order Channel Share")

channel_share = (
    filtered_df[['InStoreShare', 'UE_share', 'DD_share', 'SD_share']]
    .mean()
    .fillna(0)
)

safe_pie(
    channel_share.values,
    channel_share.index,
    "Average Order Channel Share"
)

# -------------------------------------------------
# Chart 4: Channel-wise Net Profit Contribution
# -------------------------------------------------
st.subheader("Channel-wise Net Profit Contribution")

channel_profit = [
    filtered_df['InStoreNetProfit'].sum(),
    filtered_df['UberEatsNetProfit'].sum(),
    filtered_df['DoorDashNetProfit'].sum(),
    filtered_df['SelfDeliveryNetProfit'].sum()
]

safe_pie(
    channel_profit,
    ['InStore', 'UberEats', 'DoorDash', 'Self Delivery'],
    "Channel-wise Net Profit Contribution"
)

# -------------------------------------------------
# Chart 5: Segment-wise Average Revenue & Profit
# -------------------------------------------------
st.subheader("Segment-wise Average Revenue and Profit")

segment_perf = filtered_df.groupby('Segment')[
    ['TotalRevenue', 'TotalNetProfit']
].mean()

st.bar_chart(segment_perf)

# -------------------------------------------------
# Chart 6: Cuisine-wise Market Share
# -------------------------------------------------
st.subheader("Cuisine-wise Market Share")

cuisine_share = filtered_df.groupby(
    'CuisineType'
)['TotalRevenue'].sum()

st.bar_chart(cuisine_share)

# -------------------------------------------------
# Chart 7: Subregion-wise Revenue Contribution
# -------------------------------------------------
st.subheader("Subregion-wise Revenue Contribution")

subregion_share = filtered_df.groupby(
    'Subregion'
)['TotalRevenue'].sum()

st.bar_chart(subregion_share)

# -------------------------------------------------
# Chart 8: Growth Factor Distribution
# -------------------------------------------------
st.subheader("Growth Factor Distribution")

fig, ax = plt.subplots()
ax.hist(filtered_df['GrowthFactor'], bins=20)
ax.set_xlabel("Growth Factor")
ax.set_ylabel("Frequency")
st.pyplot(fig)

# -------------------------------------------------
# Chart 9: Growth Factor vs Profit Margin
# -------------------------------------------------
st.subheader("Growth Factor vs Profit Margin")

fig, ax = plt.subplots()
ax.scatter(
    filtered_df['GrowthFactor'],
    filtered_df['ProfitMargin_%']
)
ax.set_xlabel("Growth Factor")
ax.set_ylabel("Profit Margin (%)")
st.pyplot(fig)

# -------------------------------------------------
# Chart 10: Delivery Dependency vs Profit Margin
# -------------------------------------------------
st.subheader("Delivery Dependency vs Profit Margin")

fig, ax = plt.subplots()
ax.scatter(
    filtered_df['DeliveryDependency_%'],
    filtered_df['ProfitMargin_%']
)
ax.set_xlabel("Delivery Dependency (%)")
ax.set_ylabel("Profit Margin (%)")
st.pyplot(fig)

# -------------------------------------------------
# Chart 11: Strategy Recommendation Distribution
# -------------------------------------------------
st.subheader("Strategy Recommendation Distribution")

strategy_counts = filtered_df['StrategyRecommendation'].value_counts()

safe_pie(
    strategy_counts.values,
    strategy_counts.index,
    "Strategy Recommendation Distribution"
)

# -------------------------------------------------
# DSS Summary Table
# -------------------------------------------------
st.divider()
st.subheader("📋 Decision Support System Summary Table")

st.dataframe(
    filtered_df[[
        'RestaurantName',
        'CuisineType',
        'Segment',
        'TotalRevenue',
        'TotalNetProfit',
        'ProfitMargin_%',
        'GrowthFactor',
        'DeliveryDependency_%',
        'StrategyRecommendation'
    ]]
)
