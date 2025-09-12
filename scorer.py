# scorer.py
from __future__ import annotations
import pandas as pd
from model import IdeaScorer  # Uses Claude via AWS Bedrock under the hood

class Scorer:
    """Thin facade to keep backwards-compatibility with code that imports Scorer."""
    def __init__(self, dataset: pd.DataFrame | None = None):
        self._scorer = IdeaScorer(dataset)

    def score(self, idea_text: str) -> dict:
        return self._scorer.score(idea_text)

def get_scorer(dataset: pd.DataFrame | None = None) -> Scorer:
    """Factory used by apps that expect get_scorer()."""
    return Scorer(dataset)
