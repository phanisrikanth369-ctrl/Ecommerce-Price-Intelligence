
import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(
    page_title="E-commerce Price Intelligence",
    page_icon="🛒",
    layout="wide"
)

st.title("🛒 E-commerce Price Intelligence")
st.caption("Product pricing, ratings and availability analysis")

@st.cache_data
def load_data():
    return pd.read_csv("ecommerce_cleaned_dataset (1).csv")

try:
    df = load_data()

    df["Price_GBP"] = pd.to_numeric(
        df["Price_GBP"], errors="coerce"
    )
    df["Rating"] = pd.to_numeric(
        df["Rating"], errors="coerce"
    )
    df = df.dropna(subset=["Price_GBP"])

    st.sidebar.header("Filters")

    ratings = sorted(df["Rating"].dropna().unique())
    selected_ratings = st.sidebar.multiselect(
        "Select ratings",
        ratings,
        default=ratings
    )

    availability = sorted(
        df["Availability"].dropna().unique()
    )
    selected_availability = st.sidebar.multiselect(
        "Select availability",
        availability,
        default=availability
    )

    filtered = df[
        df["Rating"].isin(selected_ratings)
        & df["Availability"].isin(selected_availability)
    ]

    st.subheader("Business Overview")

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Total Products", f"{len(filtered):,}")
    c2.metric(
        "Average Price",
        f"£{filtered['Price_GBP'].mean():.2f}"
        if not filtered.empty else "N/A"
    )
    c3.metric(
        "Maximum Price",
        f"£{filtered['Price_GBP'].max():.2f}"
        if not filtered.empty else "N/A"
    )
    c4.metric(
        "Average Rating",
        f"{filtered['Rating'].mean():.2f}/5"
        if not filtered["Rating"].dropna().empty else "N/A"
    )

    if filtered.empty:
        st.warning("No products match your selected filters.")
    else:
        st.subheader("Price Analysis")

        col1, col2 = st.columns(2)

        with col1:
            fig = px.histogram(
                filtered,
                x="Price_GBP",
                nbins=25,
                title="Product Price Distribution",
                labels={"Price_GBP": "Price (£)"}
            )
            st.plotly_chart(fig, use_container_width=True)

        with col2:
            fig = px.box(
                filtered,
                y="Price_GBP",
                title="Product Price Spread"
            )
            st.plotly_chart(fig, use_container_width=True)

        st.subheader("Product Ratings")

        rating_data = (
            filtered["Rating"]
            .value_counts()
            .sort_index()
            .reset_index()
        )
        rating_data.columns = ["Rating", "Products"]

        fig = px.bar(
            rating_data,
            x="Rating",
            y="Products",
            title="Products by Rating"
        )
        st.plotly_chart(fig, use_container_width=True)

        st.subheader("Product Availability")

        availability_data = (
            filtered["Availability"]
            .value_counts()
            .reset_index()
        )
        availability_data.columns = ["Availability", "Products"]

        fig = px.bar(
            availability_data,
            x="Availability",
            y="Products",
            title="Availability Breakdown"
        )
        st.plotly_chart(fig, use_container_width=True)

        st.subheader("Product Details")
        st.dataframe(filtered, use_container_width=True)

except Exception as e:
    st.error(f"Unable to load the project data: {e}")
