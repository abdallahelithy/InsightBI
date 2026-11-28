# InsightBI — AI Business Intelligence Assistant

An AI-powered analytics application that enables users
to query historical retail data using natural language.


## Live Demo

[Launch InsightBI](https://insightbi-vvpczsnhdqhr4zx6xcbkpj.streamlit.app)

## Key Features

- Natural language to SQL generation using Gemini
- Structured AI responses with Pydantic
- SQL parsing and validation using SQLGlot
- Read-only database access and SQLite authorization
- Automated business insights
- Adaptive data visualizations
- Versioned caching and automatic expiration
- Exponential backoff for transient API errors
- CSV report exports

## Performance

| Metric | Result |
|---|---|
| Transaction records | 541,909 |
| Gross revenue analyzed | £10.67M |
| Distinct orders | 19,960 |
| Benchmark pass rate | 96.7% (29/30) |
| Average benchmark latency | 3.45 seconds |
| P95 benchmark latency | 8.86 seconds |
| Security and validation tests | 20/20 |
| Repeated-query latency reduction | Over 99% in one measured test |

One benchmark request encountered an API server error
and passed upon individual retesting.

## Architecture

User Question
-> Gemini API
-> Structured SQL Response
-> SQL Validation
-> SQLite Authorization
-> Database Execution
-> AI Interpretation
-> Interactive Dashboard

## Technology Stack

Python, SQL, SQLite, Gemini API, Streamlit,
Pandas, Plotly, Pydantic, SQLGlot.

## Installation

1. Clone the repository.
2. Create a Python virtual environment.
3. Install dependencies from requirements.txt.
4. Download the UCI Online Retail dataset.
5. Extract the Excel file into the data directory.
6. Create a .env file containing GEMINI_API_KEY.
7. Run python src/database.py.
8. Run python -m streamlit run app.py.

## Testing

python -m tests.test_validator
python -m tests.test_security
python -m tests.evaluate_ai

The AI evaluation requires API access and consumes quota.

## Dataset

UCI Online Retail Dataset:
https://archive.ics.uci.edu/dataset/352/online-retail

## Limitations

- Historical data, not live business information.
- December 2011 contains incomplete monthly data.
- AI-generated SQL and interpretations may contain errors.
- Merchandise classification requires further refinement.
- This is a portfolio prototype, not a production system.
