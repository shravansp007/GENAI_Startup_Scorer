import pandas as pd
import re

class IdeaScorer:
    def __init__(self, dataset: pd.DataFrame):
        self.dataset = dataset

    def score(self, idea_text: str):
        # Placeholder logic (replace with AI/ML model later)
        return {
            "innovation": "High - Uses cutting-edge AI in agriculture",
            "risk": "Medium - Farmers' adoption may be slow",
            "competitors": "Similar to DeHaat, Ninjacart, but adds AI-driven advisory",
            "score": 78,
            "explanation": (
                "This idea addresses SDG 2 (Zero Hunger) and SDG 12 (Responsible Consumption). "
                "The innovation is strong due to AI integration, risks are moderate, and feasibility is high."
            ),
        }

    def get_domain(self, idea_text: str):
        """Detects domain for competitor analysis"""
        text = idea_text.lower()
        if re.search(r"health|medicine|hospital", text):
            return "Healthcare"
        elif re.search(r"education|learning|school", text):
            return "Education"
        elif re.search(r"finance|bank|money", text):
            return "Finance"
        elif re.search(r"agriculture|farm|crops", text):
            return "Agriculture"
        elif re.search(r"blockchain|crypto", text):
            return "Blockchain"
        else:
            return "General-Tech"
