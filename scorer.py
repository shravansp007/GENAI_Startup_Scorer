import numpy as np
import random

def score_startup(pitch_text, dataset):
    """
    Dummy scoring using random + heuristics (can be replaced with ML later).
    """
    risk = random.uniform(0, 100)
    innovation = random.uniform(0, 100)
    feasibility = random.uniform(0, 100)

    # Competitor analysis: simple keyword match from dataset
    competitors = dataset[dataset['idea'].str.contains("AI", case=False, na=False)].sample(3)

    return {
        "risk": round(risk, 2),
        "innovation": round(innovation, 2),
        "feasibility": round(feasibility, 2),
        "competitors": competitors['idea'].tolist()
    }
