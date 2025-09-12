# # app.py
# import streamlit as st
# import pandas as pd
# from s3_loader import load_dataset_from_s3  # optional; if you use S3
# from model import IdeaScorer
# import config  # if you have project-level constants; safe to keep

# st.set_page_config(page_title="AI Startup Idea Scorer", layout="wide")

# @st.cache_data
# def get_dataset():
#     """
#     Optional: Try to load a dataset from S3; fall back to a local CSV.
#     The dataset is not required for Claude scoring but you may keep it for future use.
#     """
#     try:
#         return load_dataset_from_s3()  # loads from S3
#     except Exception as e:
#         st.warning(f"⚠️ Could not load from S3 ({e}), using local CSV if present.")
#         try:
#             return pd.read_csv("startup_idea_dataset.csv")
#         except Exception:
#             return pd.DataFrame()

# @st.cache_resource
# def get_scorer(df: pd.DataFrame):
#     # Dataset is not used by the Claude-based scorer, but we pass it for API compatibility.
#     return IdeaScorer(df)

# st.title("🚀 AI-Driven Startup Idea Scorer")
# st.markdown("Aligned with **United Nations Sustainable Development Goals (SDGs)** 🌍")

# dataset = get_dataset()
# scorer = get_scorer(dataset)

# pitch = st.text_area("✍️ Enter your startup pitch:", height=180, placeholder="Describe your idea in 4–8 sentences…")

# analyze = st.button("Analyze Idea", type="primary")

# if analyze:
#     idea = (pitch or "").strip()
#     if not idea:
#         st.warning("Please enter your startup pitch above.")
#     else:
#         with st.spinner("🔍 Analyzing your idea with Claude…"):
#             results = scorer.score(idea)

#         st.subheader("📊 Analysis Results")
#         st.markdown(f"**🏷️ Domain (LLM guess):** {results.get('domain')}")
#         st.markdown(f"**✨ Innovation Potential:** {results.get('innovation')}")
#         st.markdown(f"**⚠️ Risk Factors:** {results.get('risk')}")
#         st.markdown(f"**🤝 Competitor Landscape:** {results.get('competitors')}")
#         st.markdown(f"**📈 Feasibility Score:** {results.get('score')}/100")

#         sdgs = results.get("sdgs") or []
#         if sdgs:
#             st.markdown(f"**🌍 SDG Alignment:** {', '.join(sdgs)}")

#         st.subheader("📝 Explanation (from Claude)")
#         st.write(results.get("explanation"))

#         # Optional: debug/raw JSON (toggle)
#         with st.expander("Show raw JSON"):
#             st.json(results)

import streamlit as st
import pandas as pd
from s3_loader import load_dataset_from_s3
from model import IdeaScorer

# =======================
# Load dataset (optional)
# =======================
@st.cache_data
def get_dataset():
    try:
        return load_dataset_from_s3()  # Try from S3
    except Exception as e:
        st.warning(f"⚠️ Could not load from S3 ({e}), using local CSV if present.")
        try:
            return pd.read_csv("startup_idea_dataset.csv")
        except FileNotFoundError:
            st.warning("⚠️ Local CSV 'startup_idea_dataset.csv' not found either.")
            return pd.DataFrame()

# =======================
# App config and UI setup
# =======================
st.set_page_config(page_title="AI Startup Idea Scorer", layout="wide")

st.title("🚀 AI-Driven Startup Idea Scorer")
st.markdown("Aligned with **United Nations Sustainable Development Goals (SDGs)** 🌍")

dataset = get_dataset()  # Currently not used for analysis, but could be shown later
scorer = IdeaScorer(dataset)

# =======================
# Input
# =======================
pitch = st.text_area("✍️ Enter your startup pitch:")

# =======================
# Analysis button
# =======================
if st.button("Analyze Idea"):
    idea = (pitch or "").strip()
    if not idea:
        st.warning("⚠️ Please enter your startup pitch above.")
    else:
        with st.spinner("🔍 Analyzing your idea... please wait"):
            results = scorer.score(idea)

        # =======================
        # Display Results
        # =======================
        st.subheader("📊 Analysis Results")
        st.markdown(f"**🏷 Domain:** {results['domain']}")
        st.markdown(f"**✨ Innovation Potential:** {results['innovation']}")
        st.markdown(f"**⚠️ Risk Factors:** {results['risk']}")
        st.markdown(f"**🏆 Competitor Analysis:** {results['competitors']}")
        st.markdown(f"**📈 Feasibility Score:** {results['score']}/100")

        if results.get("sdgs"):
            st.markdown("**🌍 Relevant SDGs:** " + ", ".join(results["sdgs"]))

        st.subheader("📝 AI Explanation")
        st.write(results["explanation"])

        # Optional: show subscores (can be hidden if you don’t want judges to see breakdown)
        subs = results.get("subscores", {})
        if subs:
            st.subheader("📌 Subscores Breakdown")
            st.write(subs)

# =======================
# Footer / instructions
# =======================
st.divider()
st.caption("⚡ Powered by Claude 3 Sonnet via AWS Bedrock")

