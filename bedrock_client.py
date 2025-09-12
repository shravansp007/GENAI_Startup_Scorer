# bedrock_client.py
from __future__ import annotations
import os
import json
import boto3
from botocore.config import Config

# Optional config.py fallback
try:
    import config
    _CFG = True
except Exception:
    _CFG = False

def _cfg(name: str, default: str | None = None) -> str | None:
    """Use ENV first, then config.py (if present), else default."""
    val = os.getenv(name)
    if val is not None:
        return val
    if _CFG and hasattr(config, name):
        return getattr(config, name)
    return default

# ---- Settings ----
# Region where Bedrock + Claude Sonnet are enabled
BEDROCK_REGION = _cfg("AWS_REGION", "us-east-1")

# Claude Sonnet model ID
# - default: claude-3-sonnet-20240229
# - if you have access to Claude 3.5 Sonnet, you can set:
#   BEDROCK_MODEL_ID = "anthropic.claude-3-5-sonnet-20240620-v1:0"
MODEL_ID = _cfg("BEDROCK_MODEL_ID", "anthropic.claude-3-sonnet-20240229-v1:0")

# ---- Client ----
_bedrock = boto3.client(
    "bedrock-runtime",
    region_name=BEDROCK_REGION,
    config=Config(retries={"max_attempts": 10, "mode": "standard"})
)

def call_claude(prompt: str, max_tokens: int = 700, temperature: float = 0.2) -> str:
    """
    Call Claude Sonnet via AWS Bedrock and return the text output.
    Requires AWS credentials (aws configure or environment variables).
    """
    body = {
        "anthropic_version": "bedrock-2023-05-31",
        "max_tokens": max_tokens,
        "temperature": temperature,
        "messages": [
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": prompt}
                ]
            }
        ],
    }

    resp = _bedrock.invoke_model(
        modelId=MODEL_ID,
        body=json.dumps(body),
        contentType="application/json",
        accept="application/json",
    )

    payload = json.loads(resp["body"].read())
    parts = payload.get("content", [])
    # Join all text blocks from Claude's response
    return "".join(p.get("text", "") for p in parts if p.get("type") == "text")
