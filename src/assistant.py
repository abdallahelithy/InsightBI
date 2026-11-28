from src.ai_engine import generate_sql
from src.analytics import execute_query
from src.interpreter import interpret_results


def ask(question):
    sql = generate_sql(question)
    results = execute_query(sql)

    return sql, results


if __name__ == "__main__":
    print("AI Business Intelligence Assistant")
    print("Type 'exit' to quit.")

    while True:
        question = input("\nBusiness question: ").strip()

        if question.lower() == "exit":
            break

        if not question:
            continue

        try:
            sql, results = ask(question)

            print("\nGenerated SQL:")
            print(sql)

            print("\nDatabase results:")
            print(results.to_string(index=False))

            try:
                summary = interpret_results(
                    question, results
                )

                print("\nAI Business Insights:")
                print(summary)

            except Exception:
                print("\nAI summary unavailable.")
                print("Database results remain valid.")

        except Exception as e:
            print("\nRequest failed:", type(e).__name__)

            if isinstance(e, ValueError):
                print(str(e))
