from src.rate_limit import check_rate_limit
import os
import time
from google.genai.errors import ServerError
from pathlib import Path
from dotenv import dotenv_values
from google import genai
from google.genai import types
from pydantic import BaseModel, model_validator

ROOT = Path(__file__).resolve().parents[1]
key = (
    os.getenv("GEMINI_API_KEY")
    or dotenv_values(ROOT / ".env").get("GEMINI_API_KEY")
)

if not key:
    raise RuntimeError("Gemini API key is missing.")

client = genai.Client(api_key=key)
MODEL = "gemini-3.1-flash-lite"


class SQLResponse(BaseModel):
    supported: bool
    sql: str | None
    reason: str

    @model_validator(mode="after")
    def check_consistency(self):
        if self.supported and not (self.sql or "").strip():
            raise ValueError("Supported response requires SQL.")
        if not self.supported and self.sql is not None:
            raise ValueError("Unsupported response must not contain SQL.")
        return self


SYSTEM_PROMPT = """
You are a business intelligence SQL analyst.

Database: SQLite
Available view: sales

Columns:
- invoice_no: order identifier
- stock_code: product identifier
- description: product name
- quantity: units sold
- invoice_date: transaction date
- unit_price: unit price in GBP
- customer_id: customer identifier
- country: customer country
- revenue: quantity multiplied by unit_price

Business rules:
- Revenue represents gross sales in GBP.
- Count orders using DISTINCT invoice_no.
- Count known customers using DISTINCT customer_id.
- Profit cannot be calculated without cost data.
- Average order value is total revenue divided
  by the number of distinct orders.
- The dataset ends partway through December 2011.
- DOTCOM POSTAGE is not a merchandise product.

Rules:
- Generate only read-only SELECT queries.
- Use only the sales view.
- Never invent tables or columns.
- If unsupported, set supported to false and sql to null.
- Explain your decision briefly in reason.
"""


def _generate_response_once(question):
    check_rate_limit()
    response = client.models.generate_content(
        model=MODEL,
        contents=question,
        config=types.GenerateContentConfig(
            system_instruction=SYSTEM_PROMPT,
            temperature=0.1,
            response_mime_type="application/json",
            response_schema=SQLResponse
        )
    )

    return SQLResponse.model_validate_json(response.text)



def generate_response(question):
    for attempt in range(3):
        try:
            return _generate_response_once(question)
        except ServerError as e:
            if attempt == 2 or e.code not in (500, 502, 503, 504):
                raise

            delay = 2 ** attempt
            print(f"Temporary server error. Retrying in {delay}s.")
            time.sleep(delay)


def generate_sql(question):
    result = generate_response(question)

    if not result.supported:
        return "UNSUPPORTED"

    return result.sql


if __name__ == "__main__":
    while True:
        question = input("\nBusiness question: ").strip()

        if question.lower() == "exit":
            break

        try:
            result = generate_response(question)
            print(result.model_dump_json(indent=2))
        except Exception as e:
            print("Request failed:", type(e).__name__)
