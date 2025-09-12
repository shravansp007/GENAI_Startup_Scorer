import streamlit as st
import pandas as pd
from s3_loader import load_dataset_from_s3
from model import IdeaScorer      # 👈 add this import
import config

st.set_page_config(page_title="AI Startup Idea Scorer", layout="wide")

@st.cache_data
def get_dataset():
    try:
        return load_dataset_from_s3()  # loads from S3
    except Exception as e:
        st.warning(f"⚠️ Could not load from S3 ({e}), using local CSV instead.")
        return pd.read_csv("startup_idea_dataset.csv")  # fallback

# Cache the scorer/model too so it doesn't re-init every click
@st.cache_resource
def get_scorer(dataset):
    return IdeaScorer(dataset)

st.title("🚀 AI-Driven Startup Idea Scorer")
st.markdown("Aligned with **United Nations Sustainable Development Goals (SDGs)** 🌍")

dataset = get_dataset()
scorer = get_scorer(dataset)

pitch = st.text_area("✍️ Enter your startup pitch:")

if st.button("Analyze Idea"):
    idea = (pitch or "").strip()
    if not idea:
        st.warning("Please enter your startup pitch above.")
    else:
        with st.spinner("🔍 Analyzing your idea... please wait"):
            results = scorer.score(idea)

        # Once here, spinner disappears and you can show results
        st.subheader("📊 Analysis Results")
        st.markdown(f"**✨ Innovation Potential:** {results['innovation']}")
        st.markdown(f"**⚠️ Risk Factors:** {results['risk']}")
        st.markdown(f"**🏆 Competitor Analysis:** {results['competitors']}")
        st.markdown(f"**📈 Feasibility Score:** {results['score']}/100")

        st.subheader("📝 AI Explanation")
        st.write(results["explanation"])



