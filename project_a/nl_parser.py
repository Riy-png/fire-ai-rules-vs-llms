import json
import os
from typing import Optional
from google import genai
from google.genai import types
from pydantic import BaseModel
from project_a.schema import TaxInput


class ParseResponse(BaseModel):
    needs_clarification: bool
    clarifying_question: Optional[str] = None
    parsed_input: Optional[TaxInput] = None


SYSTEM_PROMPT = """You are an Indian income-tax input parser.
Convert the user's free-text description (English or Hinglish) into the JSON schema.
STRICT RULES:
1. If annual_salary is missing, ambiguous, or contradictory (e.g., two conflicting numbers, or monthly take-home exceeds annual salary), set needs_clarification=true and ask ONE concise clarifying question.
2. Do NOT guess missing salary figures.
3. For omitted optional deductions (80C, 80D, NPS, HRA, home loan), default them to 0.
4. For LPA/lakh, multiply by 100000.
"""


def parse_user_description(text: str, model: str = "gemini-2.5-flash") -> ParseResponse:
    client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
    resp = client.models.generate_content(
        model=model,
        contents=text,
        config=types.GenerateContentConfig(
            system_instruction=SYSTEM_PROMPT,
            response_mime_type="application/json",
            response_schema=ParseResponse,
            temperature=0.0,
        ),
    )
    return ParseResponse.model_validate_json(resp.text)