import streamlit as st
import pandas as pd
from s3_loader import load_dataset_from_s3
from model import IdeaScorer

# =======================
# Helpers
# =======================
SDG_MAP = {
    "no poverty": 1,
    "zero hunger": 2,
    "good health and well-being": 3,
    "quality education": 4,
    "gender equality": 5,
    "clean water and sanitation": 6,
    "affordable and clean energy": 7,
    "decent work and economic growth": 8,
    "industry, innovation and infrastructure": 9,
    "reduced inequalities": 10,
    "sustainable cities and communities": 11,
    "responsible consumption and production": 12,
    "climate action": 13,
    "life below water": 14,
    "life on land": 15,
    "peace, justice and strong institutions": 16,
    "partnerships for the goals": 17,
}

def _normalize_sdgs(raw):
    """Return clean list of 'SDG <num> – <name>' strings regardless of Claude's format."""
    if raw is None:
        return []
    # Flatten to list of strings
    if isinstance(raw, str):
        items = [raw]
    elif isinstance(raw, list):
        items = []
        for r in raw:
            if isinstance(r, str):
                items.append(r)
            elif isinstance(r, dict):
                for v in r.values():
                    items.append(str(v))
            else:
                items.append(str(r))
    else:
        items = [str(raw)]

    cleaned = []
    seen = set()
    for item in items:
        name = item.strip()
        if not name:
            continue
        low = name.lower()
        # Try to map to known SDG number
        matched = None
        for k, num in SDG_MAP.items():
            if k in low:
                matched = f"SDG {num} – {k.title()}"
                break
        if not matched:
            matched = name  # fallback if Claude gives custom text
        if matched not in seen:
            seen.add(matched)
            cleaned.append(matched)
    return cleaned

# =======================
# Caching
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

@st.cache_resource
def get_scorer(df: pd.DataFrame):
    return IdeaScorer(df)

# =======================
# Page config & header
# =======================
st.set_page_config(page_title="AI Startup Idea Scorer", layout="wide")
st.title("🚀 AI-Driven Startup Idea Scorer")
st.markdown("Aligned with **United Nations Sustainable Development Goals (SDGs)** 🌍")

dataset = get_dataset()
scorer = get_scorer(dataset)

# =======================
# Input: submit on Enter
# =======================
st.markdown("**Type your startup pitch below and press Enter to analyze.**  \n(Use Shift+Enter for a new line.)")
pitch = st.chat_input("Enter your startup pitch…")

if pitch:
    with st.spinner("🔍 Analyzing your idea with Claude…"):
        results = scorer.score(pitch.strip())

    # =======================
    # Display Results
    # =======================
    st.subheader("📊 Analysis Results")
    st.markdown(f"**🏷 Domain:** {results.get('domain','—')}")
    st.markdown(f"**✨ Innovation Potential:** {results.get('innovation','—')}")
    st.markdown(f"**⚠️ Risk Factors:** {results.get('risk','—')}")
    st.markdown(f"**🤝 Competitor Analysis:** {results.get('competitors','—')}")
    st.markdown(f"**📈 Feasibility Score:** {results.get('score',0)}/100")

    # --- ✅ SDGs now always show number + name ---
    sdgs_list = _normalize_sdgs(results.get("sdgs"))
    if sdgs_list:
        st.markdown(f"**🌍 Relevant SDGs ({len(sdgs_list)} detected):** " + ", ".join(sdgs_list))
    else:
        st.markdown("**🌍 Relevant SDGs (0 detected):** —")

    st.subheader("📝 AI Explanation")
    st.write(results.get("explanation","—"))

    # =======================
    # Interactive Subscores
    # =======================
    subs = results.get("subscores", {})
    if subs:
        st.subheader("📌 Subscores Breakdown")

        MAX = {
            "innovation_score": 25,
            "market_score": 25,
            "feasibility_score": 25,
            "traction_score": 10,
            "regulatory_risk": 15,
        }
        LABEL = {
            "innovation_score": "Innovation",
            "market_score": "Market Need",
            "feasibility_score": "Feasibility",
            "traction_score": "Traction",
            "regulatory_risk": "Regulatory Risk",
        }
        ICON = {
            "innovation_score": "💡",
            "market_score": "📊",
            "feasibility_score": "🛠️",
            "traction_score": "🚀",
            "regulatory_risk": "⚖️",
        }

        row1 = st.columns(3)
        row2 = st.columns(2)

        def render_bar(col, key):
            val = int(subs.get(key, 0))
            cap = MAX[key]
            pct = max(0, min(100, int((val / cap) * 100))) if cap else 0
            with col:
                st.markdown(f"**{ICON[key]} {LABEL[key]}**")
                if key == "regulatory_risk":
                    st.caption("Lower is better (0–15)")
                else:
                    st.caption(f"0–{cap}")
                st.progress(pct, text=f"{val} / {cap}")

        render_bar(row1[0], "innovation_score")
        render_bar(row1[1], "market_score")
        render_bar(row1[2], "feasibility_score")
        render_bar(row2[0], "traction_score")
        render_bar(row2[1], "regulatory_risk")

# =======================
# Footer
# =======================
st.divider()
st.caption("⚡ Powered by Claude 3 Sonnet via AWS Bedrock")
