"""Learns which movies are liked by the same people, using the MovieLens ratings."""
import io
import urllib.request
import zipfile

import numpy as np
import pandas as pd

URL = "https://files.grouplens.org/datasets/movielens/ml-latest-small.zip"
raw = urllib.request.urlopen(URL, timeout=60).read()
with zipfile.ZipFile(io.BytesIO(raw)) as z:
    movies = pd.read_csv(z.open("ml-latest-small/movies.csv"))
    ratings = pd.read_csv(z.open("ml-latest-small/ratings.csv"))

# Keep movies with enough ratings to compare fairly
counts = ratings["movieId"].value_counts()
ratings = ratings[ratings["movieId"].isin(counts[counts >= 20].index)].copy()

# Compare each rating with that person's own average
ratings["rating"] -= ratings.groupby("userId")["rating"].transform("mean")
table = ratings.pivot_table(index="movieId", columns="userId", values="rating").fillna(0)

values = table.to_numpy()
values = values / np.clip(np.linalg.norm(values, axis=1, keepdims=True), 1e-9, None)
similarity = pd.DataFrame(values @ values.T, index=table.index, columns=table.index)

similarity.to_pickle("similarity.pkl")
movies[movies["movieId"].isin(table.index)].to_pickle("movies.pkl")
print("Trained on", len(table), "movies")
