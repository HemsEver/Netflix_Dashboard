import streamlit as st
import pandas as pd
import plotly.express as px

# =====================================================
# PAGE CONFIG
# =====================================================

st.set_page_config(
    page_title="Netflix Content Analysis Dashboard",
    page_icon="🎬",
    layout="wide"
)

# =====================================================
# LOAD DATA
# =====================================================

@st.cache_data
def load_data():
    return pd.read_csv("netflix_cleaned.csv")

df = load_data()

# =====================================================
# TITLE
# =====================================================

st.title("🎬 Netflix Content Analysis Dashboard")
st.markdown("Analyze Netflix Movies and TV Shows using interactive visualizations.")

# =====================================================
# SIDEBAR FILTERS
# =====================================================

st.sidebar.header("🔍 Filters")

year_range = st.sidebar.slider(
    "Release Year",
    int(df["release_year"].min()),
    int(df["release_year"].max()),
    (
        int(df["release_year"].min()),
        int(df["release_year"].max())
    )
)

type_filter = st.sidebar.multiselect(
    "Type",
    options=df["type"].dropna().unique(),
    default=df["type"].dropna().unique()
)

search = st.sidebar.text_input("Search Title")

# =====================================================
# APPLY FILTERS
# =====================================================

filtered_df = df[
    (df["release_year"] >= year_range[0]) &
    (df["release_year"] <= year_range[1]) &
    (df["type"].isin(type_filter))
]

if search:
    filtered_df = filtered_df[
        filtered_df["title"].str.contains(
            search,
            case=False,
            na=False
        )
    ]

# =====================================================
# KPI CARDS
# =====================================================

st.subheader("📊 Dashboard Overview")

col1, col2, col3, col4, col5, col6 = st.columns(6)

col1.metric("Titles", len(filtered_df))
col2.metric(
    "Movies",
    len(filtered_df[filtered_df["type"] == "Movie"])
)
col3.metric(
    "TV Shows",
    len(filtered_df[filtered_df["type"] == "TV Show"])
)
col4.metric(
    "Countries",
    filtered_df["country"].nunique()
)
col5.metric(
    "Ratings",
    filtered_df["rating"].nunique()
)
col6.metric(
    "Genres",
    filtered_df["listed_in"].nunique()
)

# =====================================================
# FEATURED CONTENT
# =====================================================

st.subheader("🔥 Featured Content")

if len(filtered_df) > 0:

    featured = filtered_df.sample(1).iloc[0]

    st.info(
        f"""
        🎬 **{featured['title']}**

        Type: {featured['type']}

        Release Year: {featured['release_year']}
        """
    )

# =====================================================
# MOVIES VS TV SHOWS
# =====================================================

col_left, col_right = st.columns(2)

with col_left:

    st.subheader("🎥 Movies vs TV Shows")

    type_data = filtered_df["type"].value_counts().reset_index()
    type_data.columns = ["Type", "Count"]

    fig1 = px.bar(
        type_data,
        x="Type",
        y="Count",
        color="Type",
        title="Movies vs TV Shows"
    )

    st.plotly_chart(fig1, use_container_width=True)

with col_right:

    st.subheader("🥧 Content Distribution")

    fig_pie = px.pie(
        filtered_df,
        names="type",
        title="Content Distribution"
    )

    st.plotly_chart(fig_pie, use_container_width=True)

# =====================================================
# TOP COUNTRIES
# =====================================================

st.subheader("🌍 Top 10 Countries")

country_data = (
    filtered_df["country"]
    .value_counts()
    .head(10)
)

fig2 = px.bar(
    x=country_data.index,
    y=country_data.values,
    labels={
        "x": "Country",
        "y": "Titles"
    },
    title="Top Countries"
)

st.plotly_chart(fig2, use_container_width=True)

# =====================================================
# RELEASE TREND
# =====================================================

st.subheader("📈 Release Trend")

year_data = (
    filtered_df["release_year"]
    .value_counts()
    .sort_index()
)

fig3 = px.line(
    x=year_data.index,
    y=year_data.values,
    labels={
        "x": "Year",
        "y": "Titles"
    },
    title="Netflix Release Trend"
)

st.plotly_chart(fig3, use_container_width=True)

# =====================================================
# RATINGS
# =====================================================

st.subheader("⭐ Ratings Distribution")

rating_data = (
    filtered_df["rating"]
    .value_counts()
    .head(10)
)

fig4 = px.bar(
    x=rating_data.index,
    y=rating_data.values,
    labels={
        "x": "Rating",
        "y": "Count"
    },
    title="Top Ratings"
)

st.plotly_chart(fig4, use_container_width=True)

# =====================================================
# TOP GENRES
# =====================================================

st.subheader("🎭 Top Genres")

genre_data = (
    filtered_df["listed_in"]
    .value_counts()
    .head(10)
)

fig5 = px.bar(
    x=genre_data.values,
    y=genre_data.index,
    orientation="h",
    labels={
        "x": "Count",
        "y": "Genre"
    },
    title="Top Genres"
)

st.plotly_chart(fig5, use_container_width=True)

# =====================================================
# AI INSIGHTS
# =====================================================

st.subheader("🤖 AI Insights")

if len(filtered_df) > 0:

    peak_year = (
        filtered_df["release_year"]
        .value_counts()
        .idxmax()
    )

    peak_count = (
        filtered_df["release_year"]
        .value_counts()
        .max()
    )

    movie_ratio = (
        len(
            filtered_df[
                filtered_df["type"] == "Movie"
            ]
        )
        / len(filtered_df)
    ) * 100

    top_country = (
        filtered_df["country"]
        .mode()[0]
    )

    st.success(
        f"📈 Peak Content Year: {peak_year} ({peak_count} titles)"
    )

    st.info(
        f"🎬 Movies represent {movie_ratio:.2f}% of the selected content."
    )

    st.warning(
        f"🌍 Most Content Comes From: {top_country}"
    )

# =====================================================
# DOWNLOAD FILTERED DATA
# =====================================================

st.subheader("📥 Download Data")

csv = filtered_df.to_csv(index=False)

st.download_button(
    label="Download Filtered Dataset",
    data=csv,
    file_name="filtered_netflix_data.csv",
    mime="text/csv"
)

# =====================================================
# CONTENT TABLE
# =====================================================

st.subheader("📋 Browse Content")

columns_to_show = [
    col for col in [
        "title",
        "type",
        "country",
        "release_year",
        "rating"
    ]
    if col in filtered_df.columns
]

st.dataframe(
    filtered_df[columns_to_show],
    use_container_width=True
)

# =====================================================
# FOOTER
# =====================================================

st.markdown("---")
st.markdown(
    "Developed by Hems | Netflix Content Analysis Dashboard 🚀"
)