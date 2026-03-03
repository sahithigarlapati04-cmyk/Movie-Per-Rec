import streamlit as st
import pandas as pd
from engine import MovieEngine
import os

# Page Config
st.set_page_config(page_title="Cinematch AI | Premium Recommendations", page_icon="🎬", layout="wide")

# CSS for styling
st.markdown("""
<style>
    .main {
        background-color: #0e1117;
        color: #ffffff;
    }
    .stButton>button {
        background: linear-gradient(45deg, #FF4B2B, #FF416C);
        color: white;
        border: none;
        padding: 10px 24px;
        border-radius: 8px;
        font-weight: bold;
        transition: 0.3s;
    }
    .stButton>button:hover {
        transform: scale(1.05);
        box-shadow: 0 4px 15px rgba(255, 75, 43, 0.4);
    }
    .title-text {
        font-size: 3rem;
        font-weight: 800;
        background: -webkit-linear-gradient(#eee, #333);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0px;
    }
    .subtitle-text {
        color: #888;
        font-size: 1.2rem;
        margin-top: 0px;
        margin-bottom: 40px;
    }
</style>
""", unsafe_allow_html=True)

# Initialize Engine
@st.cache_resource
def get_engine():
    return MovieEngine()

engine = get_engine()

# Sidebar
# Ensure image exists or show title only
banner_path = "movie_hero_background_1772441386850.png"
if os.path.exists(banner_path):
    st.sidebar.image(banner_path, use_container_width=True)

st.sidebar.title("🎬 Cinematch AI")
mode = st.sidebar.selectbox("Choose Recommender Mode", [
    "Simple (Top Rated)",
    "Content-Based (Overviews)",
    "Metadata-Based (Cast/Director)",
    "Knowledge-Based (Preferences)"
])

st.sidebar.markdown("---")
st.sidebar.info("Experience the future of movie discovery using advanced NLP and statistical models.")

# Main Header
st.markdown('<p class="title-text">Cinematch AI</p>', unsafe_allow_html=True)
st.markdown('<p class="subtitle-text">Your personal curator for the perfect movie night.</p>', unsafe_allow_html=True)

if mode == "Simple (Top Rated)":
    st.header("🔥 Top Rated Movies")
    quantile = st.slider("Quality Threshold (Quantile)", 0.5, 0.95, 0.8)
    top_n = st.number_input("Number of movies", 5, 50, 10)
    
    if st.button("Generate Recommendations"):
        with st.spinner("Analyzing ratings..."):
            results = engine.get_simple_recommendations(quantile, top_n)
            st.table(results)

elif mode == "Content-Based (Overviews)":
    st.header("🧠 Similarity by Storyline")
    movie_title = st.text_input("Enter a movie you liked (e.g., The Lion King, Iron Man)", "The Lion King")
    top_n = st.number_input("Number of movies", 5, 20, 10)
    
    if st.button("Find Similar Movies"):
        with st.spinner("Processing plot vectors..."):
            results = engine.get_content_recommendations(movie_title, top_n)
            if results is not None:
                st.write(results)
            else:
                st.error("Movie not found in database. Try another one!")

elif mode == "Metadata-Based (Cast/Director)":
    st.header("🎭 Similarity by Cast & Director")
    movie_title = st.text_input("Enter a movie you liked (e.g., Toy Story, The Matrix)", "Toy Story")
    top_n = st.number_input("Number of movies", 5, 20, 10)
    
    if st.button("Explore Genres & Crew"):
        with st.spinner("Calculating metadata similarity..."):
            results = engine.get_metadata_recommendations(movie_title, top_n)
            if results is not None:
                st.write(results)
            else:
                st.error("Movie not found in database. Try another one!")

elif mode == "Knowledge-Based (Preferences)":
    st.header("🔍 Custom Preference Search")
    col1, col2 = st.columns(2)
    with col1:
        genre = st.selectbox("Preferred Genre", ["Comedy", "Action", "Drama", "Romance", "Thriller", "Adventure", "Science Fiction", "Horror", "Fantasy"])
        low_time = st.slider("Min Runtime (mins)", 30, 120, 45)
        high_time = st.slider("Max Runtime (mins)", 120, 300, 180)
    with col2:
        low_year = st.number_input("Earliest Year", 1900, 2024, 1990)
        high_year = st.number_input("Latest Year", 1900, 2024, 2020)
    
    if st.button("Search Database"):
        with st.spinner("Filtering database..."):
            results = engine.get_knowledge_recommendations(genre, low_time, high_time, low_year, high_year)
            if not results.empty:
                st.dataframe(results)
            else:
                st.warning("No movies found matching those exact criteria. Try broadening your filters!")

# Footer
st.markdown("---")
st.caption("Powered by IMDb & MovieLens Datasets. Developed for Mini Project 2026.")
