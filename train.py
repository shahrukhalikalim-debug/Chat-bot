import csv
import io
import urllib.request
import zipfile

import joblib
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline

URL = "https://archive.ics.uci.edu/static/public/228/sms+spam+collection.zip"

raw = urllib.request.urlopen(URL, timeout=60).read()
with zipfile.ZipFile(io.BytesIO(raw)) as z:
    with z.open("SMSSpamCollection") as f:
        data = pd.read_csv(f, sep="\t", names=["label", "text"],
                           quoting=csv.QUOTE_NONE, encoding="utf-8")

is_spam = data["label"] == "spam"
X_train, X_test, y_train, y_test = train_test_split(
    data["text"], is_spam, test_size=0.2, random_state=42, stratify=is_spam)

model = make_pipeline(
    TfidfVectorizer(ngram_range=(1, 2), min_df=2, sublinear_tf=True),
    LogisticRegression(C=10, class_weight="balanced", max_iter=1000),
)
model.fit(X_train, y_train)
print(classification_report(y_test, model.predict(X_test)))
joblib.dump(model, "model.pkl")
