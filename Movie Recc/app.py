# ==========================================================
#   FUTUREFLIX — COMPLETE NETFLIX-STYLE APP (FINAL FIXED)
# ==========================================================

import os
import requests
import streamlit as st
import pandas as pd
import plotly.express as px
from dotenv import load_dotenv
from difflib import get_close_matches

# ----------------------------------------------------------
# Setup
# ----------------------------------------------------------
load_dotenv()
TMDB_API_KEY = os.getenv("TMDB_API_KEY")

TMDB = "https://api.themoviedb.org/3"
POSTER = "https://image.tmdb.org/t/p/w342"
BACKDROP = "https://image.tmdb.org/t/p/w1280"

st.set_page_config(
    page_title="FutureFlix",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ----------------------------------------------------------
# Session State
# ----------------------------------------------------------
if "page" not in st.session_state:
    st.session_state.page = "landing"

# ----------------------------------------------------------
# SAFE CSV LOADER (ENCODING FIX)
# ----------------------------------------------------------
def load_netflix_csv():
    for enc in ["utf-8", "latin1", "ISO-8859-1"]:
        try:
            return pd.read_csv("netflix_titles.csv", encoding=enc)
        except UnicodeDecodeError:
            continue
    st.error("❌ Unable to read netflix_titles.csv due to encoding issue.")
    st.stop()

# ----------------------------------------------------------
# GLOBAL CINEMATIC CSS (UNCHANGED)
# ----------------------------------------------------------
st.markdown("""
<style>
html, body, [data-testid="stAppViewContainer"] {
    background: #000;
    color: white;
    font-family: 'Segoe UI', sans-serif;
    overflow-x: hidden;
}
.stApp > header { display: none; }

/* BUTTON STYLING */
button[key="explore"], button[key="latest"], button[key="analysis"],
button[key="back_home"], button[key="back_home_latest"], button[key="back_home_analysis"] {
    padding: 14px 34px !important;
    font-size: 16px !important;
    letter-spacing: 1px !important;
    text-transform: uppercase !important;
    border-radius: 50px !important;
    background: linear-gradient(180deg, #1f1f1f, #000) !important;
    border: 1px solid rgba(255,255,255,0.2) !important;
    color: white !important;
    transition: all 0.3s ease !important;
}
button:hover {
    transform: translateY(-2px);
    box-shadow: 0 6px 20px rgba(0,0,0,0.8);
}
</style>
""", unsafe_allow_html=True)

# ----------------------------------------------------------
# TMDB HELPERS
# ----------------------------------------------------------
def tmdb(endpoint):
    try:
        r = requests.get(
            f"{TMDB}/{endpoint}",
            params={"api_key": TMDB_API_KEY},
            timeout=5
        )
        return r.json().get("results", [])
    except:
        return []

def get_trailer(movie_id):
    try:
        r = requests.get(
            f"{TMDB}/movie/{movie_id}/videos",
            params={"api_key": TMDB_API_KEY},
            timeout=5
        ).json()
        for v in r.get("results", []):
            if v["site"] == "YouTube" and v["type"] == "Trailer":
                return f"https://www.youtube.com/embed/{v['key']}?autoplay=1&mute=1"
    except:
        pass
    return None

# ----------------------------------------------------------
# LANDING PAGE
# ----------------------------------------------------------
if st.session_state.page == "landing":

    st.markdown("""
    <div style="min-height:100vh;display:flex;flex-direction:column;
                justify-content:center;text-align:center;">
        <h1 style="font-size:110px;letter-spacing:14px;">FUTUREFLIX</h1>
        <p style="color:#aaa;font-size:18px;">
            Dive into a cinematic future powered by data & design
        </p>
    </div>
    """, unsafe_allow_html=True)

    col1, col2, col3 = st.columns(3)

    with col1:
        if st.button("✨ FIND YOUR MOVIE", key="explore", use_container_width=True):
            st.session_state.page = "find_movie"
            st.rerun()

    with col2:
        if st.button("✨ LATEST RELEASES", key="latest", use_container_width=True):
            st.session_state.page = "latest"
            st.rerun()

    with col3:
        if st.button("📊 ANALYSED DATASET", key="analysis", use_container_width=True):
            st.session_state.page = "analysis"
            st.rerun()

# ----------------------------------------------------------
# LATEST RELEASES PAGE
# ----------------------------------------------------------
elif st.session_state.page == "latest":

    if st.button("← Back to Home", key="back_home_latest"):
        st.session_state.page = "landing"
        st.rerun()

    popular = tmdb("movie/popular")

    if popular:
        hero = popular[0]
        trailer = get_trailer(hero["id"])

        if trailer:
            st.markdown(f"""
            <iframe width="100%" height="520"
            src="{trailer}" frameborder="0"
            allow="autoplay; encrypted-media" allowfullscreen></iframe>
            """, unsafe_allow_html=True)

    st.markdown("## 🔥 Popular Right Now")
    cols = st.columns(5)

    for i, m in enumerate(popular[1:11]):
        with cols[i % 5]:
            if m.get("poster_path"):
                st.image(POSTER + m["poster_path"])
            st.caption(f"{m['title']} ({m.get('release_date','')[:4]})")

# ----------------------------------------------------------
# FIND YOUR MOVIE PAGE
# ----------------------------------------------------------
elif st.session_state.page == "find_movie":

    if st.button("← Back to Home", key="back_home"):
        st.session_state.page = "landing"
        st.rerun()

    df = load_netflix_csv().fillna("")

    df["search_blob"] = (
        df["title"].astype(str) +
        df["director"].astype(str) +
        df["cast"].astype(str) +
        df["country"].astype(str) +
        df["listed_in"].astype(str) +
        df["description"].astype(str)
    ).str.lower()

    query = st.text_input("🔍 Search Netflix titles")

    if query:
        results = df[df["search_blob"].str.contains(query.lower())]

        if results.empty:
            st.warning("No results found.")
        else:
            cols = st.columns(4)
            for i, (_, r) in enumerate(results.head(20).iterrows()):
                with cols[i % 4]:
                    st.markdown(f"**{r['title']}**")
                    st.caption(f"{r['type']} • {r['release_year']} • {r['rating']}")

# ----------------------------------------------------------
# ANALYSED DATASET PAGE
# ----------------------------------------------------------
elif st.session_state.page == "analysis":

    if st.button("← Back to Home", key="back_home_analysis"):
        st.session_state.page = "landing"
        st.rerun()

    st.markdown("<h1 style='text-align:center;'>📊 Netflix Dataset Analysis</h1>",
                unsafe_allow_html=True)

    df = load_netflix_csv().fillna("")

    # KPIs
    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Total Titles", len(df))
    c2.metric("Movies", (df["type"] == "Movie").sum())
    c3.metric("TV Shows", (df["type"] == "TV Show").sum())
    c4.metric("Countries", df["country"].str.split(",").explode().nunique())
    c5.metric("Years Span", df["release_year"].nunique())

    st.divider()

    # Pie
    pie = px.pie(
        df,
        names="type",
        hole=0.5,
        title="Content Type Distribution",
        color_discrete_sequence=["blue", "#8b0000"]
    )
    pie.update_layout(template="plotly_dark")

    # Area
    year_df = df.groupby(["release_year", "type"]).size().reset_index(name="count")
    area = px.area(
        year_df,
        x="release_year",
        y="count",
        color="type",
        title="Content Released by Year",
        color_discrete_sequence=["blue", "black"]
    )
    area.update_layout(template="plotly_dark")

    col1, col2 = st.columns(2)
    col1.plotly_chart(pie, use_container_width=True)
    col2.plotly_chart(area, use_container_width=True)

    # Countries
    country_df = df["country"].str.split(",").explode().value_counts().head(10).reset_index()
    country_df.columns = ["Country", "Count"]

    vbar = px.bar(
        country_df,
        x="Country",
        y="Count",
        title="Top Countries (Vertical)",
        color_discrete_sequence=["#e50914"]
    )
    hbar = px.bar(
        country_df,
        x="Count",
        y="Country",
        orientation="h",
        title="Top Countries (Horizontal)",
        color_discrete_sequence=["#e50914"]
    )
    vbar.update_layout(template="plotly_dark")
    hbar.update_layout(template="plotly_dark")

    col1, col2 = st.columns(2)
    col1.plotly_chart(vbar, use_container_width=True)
    col2.plotly_chart(hbar, use_container_width=True)

    # Ratings
    rating_df = df["rating"].value_counts().reset_index()
    rating_df.columns = ["Rating", "Count"]

    ratings = px.bar(
        rating_df,
        x="Rating",
        y="Count",
        title="Content Ratings Distribution",
        color="Count",
        color_continuous_scale="Reds"
    )
    ratings.update_layout(template="plotly_dark")

    # Scatter
    movies = df[df["type"] == "Movie"].copy()
    movies["duration"] = movies["duration"].str.replace(" min", "", regex=False)
    movies = movies[movies["duration"].str.isnumeric()]
    movies["duration"] = movies["duration"].astype(int)

    scatter = px.scatter(
        movies,
        x="release_year",
        y="duration",
        title="Movie Duration vs Release Year",
        color_discrete_sequence=["#e50914"]
    )
    scatter.update_layout(template="plotly_dark")

    col1, col2 = st.columns(2)
    col1.plotly_chart(ratings, use_container_width=True)
    col2.plotly_chart(scatter, use_container_width=True)
    # ---------- ANIMATED WORLD MAP ----------
    map_df = (
    df.assign(country=df["country"].str.split(","))
      .explode("country")
      .assign(country=lambda x: x["country"].str.strip())  # ⭐ FIX
      .groupby(["release_year", "country"])
      .size()
      .reset_index(name="count")
)


    map_fig = px.choropleth(
        map_df,
        locations="country",
        locationmode="country names",
        color="count",
        animation_frame="release_year",
        color_continuous_scale="Reds",
        title="🌍 Netflix Global Expansion Over Time"
    )

    map_fig.update_layout(
        template="plotly_dark",
        height=600,
        margin=dict(l=0, r=0, t=60, b=0)
    )

    st.plotly_chart(map_fig, use_container_width=True)
