import os
import re
import numpy as np
import pandas as pd
from google import genai
from google.genai import types

EXPECTED_COLS = {
    "unique_key", "created_date", "closed_date", "agency",
    "complaint_type", "descriptor", "incident_zip", "borough",
    "status", "resolution_description", "latitude", "longitude",
}

BROOKLYN_ZIP_PREFIX = ("112",)
PII_REGEX = re.compile(r"(?:\b\d{3}[-.\s]?\d{3}[-.\s]?\d{4}\b|[\w.-]+@[\w.-]+\.\w+)")


# (a) Declarative Rules / Schema Checks
def run_rule_detector(df: pd.DataFrame, problem: str) -> bool:
    if problem == "a_renamed_or_dropped_col":
        return not EXPECTED_COLS.issubset(set(df.columns))
    if problem == "b_column_type_change":
        coerced = pd.to_numeric(df["latitude"], errors="coerce")
        return coerced.isna().sum() > df["latitude"].isna().sum()
    if problem == "c_date_format_switch":
        return df["created_date"].astype(str).str.match(r"^\d{2}/\d{2}/\d{4}").any()
    if problem == "d_lat_lon_swapped":
        lat = pd.to_numeric(df["latitude"], errors="coerce")
        return (lat < 0).any()  # NYC lat is ~+40, lon is ~-74
    if problem == "e_exact_duplicates":
        return df.duplicated().any()
    if problem == "f_near_duplicates":
        return df.duplicated(subset=["unique_key"]).any()
    if problem == "g_null_spike_one_agency":
        null_rate = df.groupby("agency")["descriptor"].apply(lambda s: s.isna().mean())
        return (null_rate > 0.80).any()
    if problem == "h_closed_before_created":
        c = pd.to_datetime(df["created_date"], format="mixed", errors="coerce")
        cl = pd.to_datetime(df["closed_date"], format="mixed", errors="coerce")
        return (cl.notna() & (cl < c)).any()
    if problem == "i_zip_borough_mismatch":
        z = df["incident_zip"].astype(str).str[:3]
        return ((df["borough"].str.upper() == "MANHATTAN") & z.isin(BROOKLYN_ZIP_PREFIX)).any()
    if problem == "j_complaint_descriptor_mismatch":
        return False  # Hard for static rules without exhaustive ontology
    if problem == "k_resolution_status_contradiction":
        return False  # Semantic contradiction in free text
    if problem == "l_pii_in_free_text":
        return df["resolution_description"].fillna("").str.contains(PII_REGEX).any()
    return False


# (b) Statistical / ML Detectors
def run_stats_detector(df: pd.DataFrame, problem: str) -> bool:
    if problem in ("d_lat_lon_swapped", "b_column_type_change"):
        lat = pd.to_numeric(df["latitude"], errors="coerce").dropna()
        if len(lat) == 0:
            return True
        med = lat.median()
        mad = np.median(np.abs(lat - med)) + 1e-6
        return (np.abs(lat - med) / mad > 10).any()
    if problem == "g_null_spike_one_agency":
        rates = df.groupby("agency")["descriptor"].apply(lambda s: s.isna().mean())
        return (rates - rates.median() > 0.40).any()
    if problem == "c_date_format_switch":
        lens = df["created_date"].astype(str).str.len()
        return lens.nunique() > 3
    if problem == "e_exact_duplicates":
        return df["unique_key"].value_counts().max() > 1
    if problem == "h_closed_before_created":
        c = pd.to_datetime(df["created_date"], format="mixed", errors="coerce")
        cl = pd.to_datetime(df["closed_date"], format="mixed", errors="coerce")
        diff_days = (cl - c).dt.total_seconds() / 86400.0
        return (diff_days < 0).any()
    return False


# (c) LLM Review (Batch Sample)
def run_llm_detector(df: pd.DataFrame, problem: str, sample_rows: int = 8) -> tuple[bool, int, int]:
    """Sends a compact sample of rows to Gemini. Returns (flagged, in_tokens, out_tokens)."""
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        return False, 0, 0
    client = genai.Client(api_key=api_key)
    sample_csv = df.head(sample_rows).to_csv(index=False)
    prompt = (
        f"You are a data-quality auditor. Does this NYC 311 sample contain the issue '{problem}'? "
        "Reply strictly with YES or NO on the first line, followed by one concise sentence.\n\n"
        f"{sample_csv}"
    )
    resp = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt,
        config=types.GenerateContentConfig(temperature=0.0),
    )
    usage = resp.usage_metadata
    in_tok = getattr(usage, "prompt_token_count", 0) or 0
    out_tok = getattr(usage, "candidates_token_count", 0) or 0
    flagged = resp.text.strip().upper().startswith("YES")
    return flagged, in_tok, out_tok