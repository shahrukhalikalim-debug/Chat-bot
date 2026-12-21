import pandas as pd
import streamlit as st

st.set_page_config(page_title="Movie Recommender", page_icon="🎬")


@st.cache_resource
def load():
    movies = pd.read_pickle("movies.pkl").set_index("movieId")
    return movies, pd.read_pickle("similarity.pkl")


movies, similarity = load()

st.title("🎬 Movie Recommender")
st.write("Pick a movie you like and get 5 that people with similar taste enjoyed.")

choice = st.selectbox(
    "Movie",
    movies.sort_values("title").index,
    index=None,
    format_func=lambda i: movies.at[i, "title"],
    placeholder="Type to search, for example Toy Story",
)

if choice is not None:
    best = similarity[choice].drop(choice).nlargest(5)
    for movie_id in best.index:
        st.subheader(movies.at[movie_id, "title"])
        st.caption(movies.at[movie_id, "genres"].replace("|", ", "))

st.caption("Data: MovieLens (GroupLens). Older films only.")
