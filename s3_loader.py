# s3_loader.py
from __future__ import annotations
import os
from io import BytesIO
import boto3
import pandas as pd
from botocore.exceptions import ClientError

# Optional config.py support (env vars take precedence)
try:
    import config  # noqa: F401
    _CFG = True
except Exception:
    _CFG = False

def _cfg(name: str, default: str | None = None) -> str | None:
    """Return value from ENV first, then config.py (if present), else default."""
    val = os.getenv(name)
    if val is not None:
        return val
    if _CFG and hasattr(config, name):
        return getattr(config, name)
    return default

def load_dataset_from_s3(
    bucket: str | None = None,
    key: str | None = None,
    *,
    region: str | None = None,
    csv_sep: str | None = None,
    encoding: str | None = None,
) -> pd.DataFrame:
    """
    Download a CSV (or TSV) from S3 and return as a pandas DataFrame.

    - If bucket/key/region/etc. are omitted, values are taken from ENV or config.py:
        S3_BUCKET, S3_KEY, S3_REGION, S3_CSV_SEP, S3_ENCODING
    - Credentials/region come from your AWS setup (aws configure / env vars / instance role).
    - Raises RuntimeError on S3 failure so the caller can handle fallback.
    """
    bucket = bucket or _cfg("S3_BUCKET")
    key = key or _cfg("S3_KEY")
    region = region or _cfg("S3_REGION")
    sep = (csv_sep or _cfg("S3_CSV_SEP", ",")) or ","
    enc = (encoding or _cfg("S3_ENCODING", "utf-8")) or "utf-8"

    if not bucket or not key:
        raise ValueError("S3_BUCKET and S3_KEY must be provided (via args, ENV, or config.py).")

    # Create client (region optional—AWS default chain applies if None)
    s3 = boto3.client("s3", region_name=region) if region else boto3.client("s3")

    try:
        obj = s3.get_object(Bucket=bucket, Key=key)
        body = obj["Body"].read()

        # Auto-detect delimiter if not explicitly set via arg/env/config (simple heuristic)
        if csv_sep is None and _cfg("S3_CSV_SEP") is None:
            head = body[:1000].decode(enc, errors="ignore")
            if "\t" in head and "," not in head:
                sep = "\t"

        df = pd.read_csv(BytesIO(body), sep=sep, encoding=enc)
        # Light column cleanup
        df.columns = [str(c).strip() for c in df.columns]
        return df

    except ClientError as e:
        raise RuntimeError(f"S3 read failed for s3://{bucket}/{key}: {e}") from e
