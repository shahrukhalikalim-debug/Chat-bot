import joblib
import streamlit as st

st.set_page_config(page_title="SMS Spam Detector")


@st.cache_resource
def load_model():
    return joblib.load("model.pkl")


model = load_model()

st.title("SMS Spam Detector")
message = st.text_area("Paste a text message", height=150)

if st.button("Check message"):
    if not message.strip():
        st.warning("Please type a message first.")
    else:
        chance = model.predict_proba([message])[0][1]
        if chance >= 0.5:
            st.error(f"Spam ({chance:.0%} spam score)")
        else:
            st.success(f"Not spam ({chance:.0%} spam score)")

        vectorizer, classifier = model[0], model[1]
        row = vectorizer.transform([message])
        scores = row.multiply(classifier.coef_[0]).toarray()[0]
        names = vectorizer.get_feature_names_out()
        top = [names[i] for i in scores.argsort()[::-1][:5] if scores[i] > 0]
        if top:
            st.write("Words that pushed towards spam:", ", ".join(top))
