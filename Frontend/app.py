import streamlit as st
import requests

st.set_page_config(page_title="AI Sentiment Analyzer", layout="wide")

st.title("AI Sentiment Analyzer")

st.write("Transformer Powered Sentiment Detection")

text = st.text_area("Enter text")

if st.button("Analyze"):

    response = requests.post(
        "http://127.0.0.1:8000/predict",
        json={"text": text}
    )

    result = response.json()

    st.subheader("Prediction")

    st.write("Sentiment:", result["sentiment"])

    st.write("Confidence:", round(result["confidence"] * 100, 2), "%")