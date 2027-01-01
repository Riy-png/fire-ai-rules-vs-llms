import os
import re
from pathlib import Path
from typing import Dict, Tuple
from google import genai
from google.genai import types
from pydantic import BaseModel
from project_a.rules_text import RULES_FY_2024_25, RULES_FY_2025_26
from project_a.schema import TaxInput


class LLMQueryTaxOutput(BaseModel):
    old_tax: int
    new_tax: int
    recommended: str
    clauses_cited: list[str]


def _get_client() -> genai.Client:
    return genai.Client(api_key=os.environ["GEMINI_API_KEY"])


def calculate_tax_llm_query_time(
    inp: TaxInput, fy: str = "2024-25", model: str = "gemini-2.5-flash"
) -> Tuple[LLMQueryTaxOutput, int, int]:
    """Approach (b): LLM reads rule text and computes tax on every request.
    Returns (result, input_tokens, output_tokens)."""
    rules = RULES_FY_2024_25 if fy == "2024-25" else RULES_FY_2025_26
    prompt = f"""Using ONLY the rules below, calculate the exact income tax in INR (rounded to nearest rupee)
for both Old and New regimes, state which is recommended ('old', 'new', or 'tie'), and list the clauses applied.

RULES:
{rules}

USER INPUT:
{inp.model_dump_json()}
"""
    client = _get_client()
    resp = client.models.generate_content(
        model=model,
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=LLMQueryTaxOutput,
            temperature=0.0,
        ),
    )
    usage = resp.usage_metadata
    in_tok = getattr(usage, "prompt_token_count", 0) or 0
    out_tok = getattr(usage, "candidates_token_count", 0) or 0
    return LLMQueryTaxOutput.model_validate_json(resp.text), in_tok, out_tok


def compile_rules_once(fy: str = "2024-25", model: str = "gemini-2.5-flash") -> Path:
    """Approach (c): LLM converts rule text into a standalone Python module ONCE."""
    rules = RULES_FY_2024_25 if fy == "2024-25" else RULES_FY_2025_26
    prompt = f"""Write a clean, standalone Python function `compute_tax_compiled(data: dict) -> dict`
implementing ALL rules below with NO external dependencies.
Return strictly: {{"old_tax": int, "new_tax": int, "recommended": "old"|"new"|"tie"}}.
Input `data` has keys: annual_salary, age, is_metro, basic_salary (optional/None),
hra_received, rent_paid, sec_80c, sec_80ccd_1b, sec_80d_self, sec_80d_parents,
parents_senior, home_loan_interest.
Output Python code only, no markdown prose.

RULES:
{rules}
"""
    client = _get_client()
    resp = client.models.generate_content(
        model=model,
        contents=prompt,
        config=types.GenerateContentConfig(temperature=0.0),
    )
    code = re.sub(r"^```python\s*|\s*```$", "", resp.text.strip(), flags=re.MULTILINE)
    out_path = Path(f"project_a/compiled_rules_{fy.replace('-', '')}.py")
    out_path.write_text(code, encoding="utf-8")
    return out_path