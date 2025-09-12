# # model.py
# from __future__ import annotations
# import json
# import time
# from dataclasses import dataclass
# from typing import Any, Dict
# import pandas as pd

# from bedrock_client import call_claude

# SYSTEM_PROMPT = """You are a startup evaluator.
# Return ONLY a valid JSON object with these EXACT keys:
# - domain (string, short guess; any domain allowed)
# - innovation (string, 1-2 sentences on novelty/technique, tailored to the pitch)
# - risk (string, 1-2 sentences on key risks, tailored to the pitch)
# - competitors (string, 1-2 sentences on the landscape, tailored to the pitch)
# - score (integer 0-100; feasibility + impact balance)
# - sdgs (array of 0-3 strings, may be empty; e.g., “SDG 4 – Quality Education”)
# - explanation (string, 2-4 sentences explaining your reasoning; this will be shown to the user)

# Rules:
# - No markdown, no code fences, no extra keys.
# - Be specific to the text; do NOT be generic.
# - If pitch is empty or unclear, say so and keep score low.
# """

# SCHEMA_EXAMPLE = {
#     "domain": "Example",
#     "innovation": "…",
#     "risk": "…",
#     "competitors": "…",
#     "score": 50,
#     "sdgs": [],
#     "explanation": "…"
# }

# def _build_prompt(pitch: str) -> str:
#     return (
#         f"{SYSTEM_PROMPT}\n\n"
#         f"Pitch:\n{(pitch or '').strip() or '[EMPTY]'}\n\n"
#         f"Return JSON only. Example schema (structure only):\n"
#         f"{json.dumps(SCHEMA_EXAMPLE)}"
#     )

# def _validate(d: Dict[str, Any]) -> Dict[str, Any]:
#     out: Dict[str, Any] = {}
#     out["domain"] = str(d.get("domain") or "General/Other")[:80]
#     out["innovation"] = str(d.get("innovation") or "Not specified.")
#     out["risk"] = str(d.get("risk") or "Not specified.")
#     out["competitors"] = str(d.get("competitors") or "Not specified.")
#     try:
#         out["score"] = int(d.get("score"))
#     except Exception:
#         out["score"] = 50
#     out["score"] = max(0, min(100, out["score"]))
#     sdgs = d.get("sdgs") or []
#     if not isinstance(sdgs, list):
#         sdgs = [str(sdgs)]
#     out["sdgs"] = [str(x) for x in sdgs][:3]
#     out["explanation"] = str(d.get("explanation") or "No explanation.")
#     return out

# @dataclass
# class IdeaScorer:
#     dataset: pd.DataFrame | None = None  # kept for API compatibility; not used
#     max_retries: int = 3
#     temperature: float = 0.2
#     max_tokens: int = 700

#     def score(self, idea_text: str) -> Dict[str, Any]:
#         idea_text = (idea_text or "").strip()
#         if not idea_text:
#             return {
#                 "domain": "General/Other",
#                 "innovation": "Please enter a non-empty idea.",
#                 "risk": "",
#                 "competitors": "",
#                 "score": 0,
#                 "sdgs": [],
#                 "explanation": "No input provided.",
#             }

#         prompt = _build_prompt(idea_text)
#         delay = 1.0
#         for attempt in range(self.max_retries):
#             try:
#                 raw = call_claude(prompt, max_tokens=self.max_tokens, temperature=self.temperature)
#                 text = raw.strip()

#                 # If the model accidentally wrapped JSON in code fences, strip them
#                 if text.startswith("```"):
#                     text = text.strip("` \n")
#                     if text.lower().startswith("json"):
#                         text = text[4:].strip()

#                 data = json.loads(text)
#                 return _validate(data)

#             except json.JSONDecodeError:
#                 # Tighten instruction and retry
#                 if attempt == self.max_retries - 1:
#                     return {
#                         "domain": "General/Other",
#                         "innovation": "Model returned malformed JSON.",
#                         "risk": "Unknown.",
#                         "competitors": "Unknown.",
#                         "score": 50,
#                         "sdgs": [],
#                         "explanation": "Please try again with a clearer pitch.",
#                     }
#                 prompt = prompt + "\n\nRemember: return ONLY valid JSON with the specified keys."
#                 time.sleep(delay); delay *= 1.5

#             except Exception as e:
#                 # Network/Bedrock/transient error
#                 if attempt == self.max_retries - 1:
#                     return {
#                         "domain": "General/Other",
#                         "innovation": "Analysis unavailable (Bedrock error).",
#                         "risk": "Unknown.",
#                         "competitors": "Unknown.",
#                         "score": 50,
#                         "sdgs": [],
#                         "explanation": f"Bedrock call failed: {e}",
#                     }
#                 time.sleep(delay); delay *= 2


# model.py
from __future__ import annotations
import json
import time
from dataclasses import dataclass
from typing import Any, Dict
import pandas as pd

from bedrock_client import call_claude

SYSTEM_PROMPT = """You are a startup evaluator.
Return ONLY a valid JSON object with these EXACT keys:

- domain (string; short guess, any domain allowed)
- innovation (string; 1-2 sentences tailored to the pitch)
- risk (string; 1-2 sentences tailored to the pitch)
- competitors (string; 1-2 sentences tailored to the pitch)
- sdgs (array of 0-3 strings, may be empty)
- explanation (string; 2-4 sentences explaining your reasoning)

- innovation_score (integer 0-25; higher = more novel tech or approach)
- market_score (integer 0-25; higher = clear need/urgency, strong market)
- feasibility_score (integer 0-25; higher = executable with current resources/tech)
- traction_score (integer 0-10; higher = evidence of pilots/customers/revenue)
- regulatory_risk (integer 0-15; higher = MORE risk from compliance/safety/privacy)

Rules:
- No markdown, no code fences, no extra keys.
- Be specific to the text; do NOT be generic.
- If pitch is empty or unclear, set low subscores and explain why.
- Do not include a 'score' field; the final score will be computed externally.
"""

SCHEMA_EXAMPLE = {
    "domain": "Example",
    "innovation": "…",
    "risk": "…",
    "competitors": "…",
    "sdgs": [],
    "explanation": "…",
    "innovation_score": 18,
    "market_score": 16,
    "feasibility_score": 14,
    "traction_score": 3,
    "regulatory_risk": 6
}

def _build_prompt(pitch: str) -> str:
    return (
        f"{SYSTEM_PROMPT}\n\n"
        f"Pitch:\n{(pitch or '').strip() or '[EMPTY]'}\n\n"
        f"Return JSON only. Example schema (structure only):\n"
        f"{json.dumps(SCHEMA_EXAMPLE)}"
    )

def _to_int(x, lo, hi, default):
    try:
        v = int(x)
    except Exception:
        v = default
    return max(lo, min(hi, v))

def _validate_and_score(d: Dict[str, Any]) -> Dict[str, Any]:
    out: Dict[str, Any] = {}
    out["domain"] = str(d.get("domain") or "General/Other")[:80]
    out["innovation"] = str(d.get("innovation") or "Not specified.")
    out["risk"] = str(d.get("risk") or "Not specified.")
    out["competitors"] = str(d.get("competitors") or "Not specified.")
    sdgs = d.get("sdgs") or []
    if not isinstance(sdgs, list):
        sdgs = [str(sdgs)]
    out["sdgs"] = [str(x) for x in sdgs][:3]
    out["explanation"] = str(d.get("explanation") or "No explanation.")

    # Parse subscores with bounds
    inn = _to_int(d.get("innovation_score"), 0, 25, 0)
    mrk = _to_int(d.get("market_score"), 0, 25, 0)
    fea = _to_int(d.get("feasibility_score"), 0, 25, 0)
    trc = _to_int(d.get("traction_score"), 0, 10, 0)
    reg = _to_int(d.get("regulatory_risk"), 0, 15, 0)

    # Final score = positives minus regulatory burden
    score = inn + mrk + fea + trc + (15 - reg)  # (15 - reg) flips risk into a positive
    score = max(0, min(100, score))

    out["score"] = score
    # Expose subscores in case you want to show them in the UI later
    out["subscores"] = {
        "innovation_score": inn,
        "market_score": mrk,
        "feasibility_score": fea,
        "traction_score": trc,
        "regulatory_risk": reg
    }
    return out

@dataclass
class IdeaScorer:
    dataset: pd.DataFrame | None = None  # not used for Claude analysis
    max_retries: int = 3
    temperature: float = 0.35            # a touch higher to avoid samey outputs
    max_tokens: int = 700

    def score(self, idea_text: str) -> Dict[str, Any]:
        idea_text = (idea_text or "").strip()
        if not idea_text:
            return {
                "domain": "General/Other",
                "innovation": "Please enter a non-empty idea.",
                "risk": "",
                "competitors": "",
                "score": 0,
                "sdgs": [],
                "explanation": "No input provided.",
                "subscores": {
                    "innovation_score": 0,
                    "market_score": 0,
                    "feasibility_score": 0,
                    "traction_score": 0,
                    "regulatory_risk": 15
                }
            }

        prompt = _build_prompt(idea_text)
        delay = 1.0
        for attempt in range(self.max_retries):
            try:
                raw = call_claude(prompt, max_tokens=self.max_tokens, temperature=self.temperature)
                text = raw.strip()
                if text.startswith("```"):
                    text = text.strip("` \n")
                    if text.lower().startswith("json"):
                        text = text[4:].strip()
                data = json.loads(text)
                return _validate_and_score(data)

            except json.JSONDecodeError:
                if attempt == self.max_retries - 1:
                    return {
                        "domain": "General/Other",
                        "innovation": "Model returned malformed JSON.",
                        "risk": "Unknown.",
                        "competitors": "Unknown.",
                        "score": 50,
                        "sdgs": [],
                        "explanation": "Please try again with a clearer pitch.",
                        "subscores": {}
                    }
                prompt = prompt + "\n\nReminder: return ONLY valid JSON with the specified keys."
                time.sleep(delay); delay *= 1.5

            except Exception as e:
                if attempt == self.max_retries - 1:
                    return {
                        "domain": "General/Other",
                        "innovation": "Analysis unavailable (Bedrock error).",
                        "risk": "Unknown.",
                        "competitors": "Unknown.",
                        "score": 50,
                        "sdgs": [],
                        "explanation": f"Bedrock call failed: {e}",
                        "subscores": {}
                    }
                time.sleep(delay); delay *= 2
