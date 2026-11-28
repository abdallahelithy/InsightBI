import time
import streamlit as st
import plotly.express as px
from contextlib import closing

from src.database import DB_PATH, connect_readonly
from src.assistant import ask
from src.interpreter import interpret_results

st.set_page_config(
    page_title="InsightBI",
    page_icon="📊",
    layout="wide"
)

from src.bootstrap import initialize_database


@st.cache_resource
def setup_database():
    initialize_database()
    return True


with st.spinner("Initializing retail database..."):
    setup_database()

VERSION = DB_PATH.stat().st_mtime_ns
APP_VERSION = "2.0"


@st.cache_data(ttl=3600, max_entries=100)
def cached_ask(question, version, app_version):
    return ask(question)


@st.cache_data(ttl=3600, max_entries=100)
def cached_summary(question, results, version, app_version):
    return interpret_results(question, results)


@st.cache_data
def get_metrics(version):
    with closing(connect_readonly()) as conn:
        records = conn.execute(
            "SELECT COUNT(*) FROM transactions"
        ).fetchone()[0]

        revenue, orders = conn.execute("""
            SELECT SUM(revenue),
                   COUNT(DISTINCT invoice_no)
            FROM sales
        """).fetchone()

    return records, revenue, orders


records, revenue, orders = get_metrics(VERSION)

st.title("InsightBI")
st.caption("Intelligent business analytics | AI-powered SQL")

a, b, c, d = st.columns(4)

a.metric("Gross Revenue", f"£{revenue/1e6:.2f}M")
b.metric("Transaction Records", f"{records:,}")
c.metric("Distinct Orders", f"{orders:,}")
d.metric("Benchmark Pass Rate", "96.7%")

with st.sidebar:
    st.header("InsightBI")
    st.caption("Analytics workspace")

    st.subheader("Data source")
    st.write("UCI Online Retail")
    st.write("Dec 2010 – Dec 2011")

    st.divider()

    summary_enabled = st.checkbox(
        "Generate AI insights",
        value=True
    )

    st.subheader("System evaluation")
    st.write("29/30 benchmark cases passed")
    st.write("20/20 security and validation tests")
    st.write("3.45s average benchmark latency")

    st.divider()
    st.caption("Historical retail data. GBP currency.")

st.divider()
st.subheader("Ask your data")

examples = [
    "What was our total gross revenue?",
    "Which five countries generated the most revenue?",
    "Show me monthly revenue for 2011.",
    "What is our average order value?",
    "How many unique known customers placed orders?"
]

example = st.selectbox(
    "Try an example",
    ["Custom question"] + examples
)

with st.form("analysis"):
    question = st.text_input(
        "Business question",
        value="" if example == "Custom question" else example,
        max_chars=500,
        placeholder="Ask anything about the retail dataset..."
    )

    submitted = st.form_submit_button(
        "Generate analysis",
        type="primary"
    )

if submitted and question.strip():
    st.session_state.pop("result", None)

    try:
        start = time.monotonic()

        with st.spinner("Querying business data..."):
            sql, df = cached_ask(
                question.strip(), VERSION, APP_VERSION
            )

        elapsed = time.monotonic() - start

        result = {
            "question": question,
            "sql": sql,
            "df": df,
            "elapsed": elapsed,
            "summary": None
        }

        if summary_enabled:
            try:
                with st.spinner("Preparing AI insights..."):
                    result["summary"] = cached_summary(
                        question, df, VERSION, APP_VERSION
                    )
            except Exception:
                result["summary"] = "AI summary unavailable."

        st.session_state["result"] = result

    except ValueError as e:
        st.warning(str(e))

    except Exception:
        st.error("Analysis unavailable. Please try again.")

if "result" in st.session_state:
    r = st.session_state["result"]
    df = r["df"]

    st.divider()
    st.subheader(r["question"])

    a, b = st.columns(2)
    a.metric("Rows returned", len(df))

    elapsed = r["elapsed"]
    b.metric(
        "Query pipeline time",
        "< 10 ms" if elapsed < 0.01 else f"{elapsed:.2f}s"
    )

    numeric = df.select_dtypes(
        include="number"
    ).columns.tolist()

    categorical = [
        col for col in df.columns if col not in numeric
    ]

    if numeric and categorical and 1 < len(df) <= 50:

        x = categorical[0]
        y = numeric[0]

        time_series = x.lower() in {
            "month", "date", "year", "quarter",
            "invoice_date", "year_month"
        }

        st.subheader("Visual analysis")

        if time_series:
            fig = px.line(
                df.sort_values(x),
                x=x,
                y=y,
                markers=True
            )
        else:
            fig = px.bar(
                df,
                x=y,
                y=x,
                orientation="h"
            )
            fig.update_yaxes(autorange="reversed")

        fig.update_traces(
            marker_color="#3B82F6"
        )

        fig.update_layout(
            template="plotly_dark",
            paper_bgcolor="#0F172A",
            plot_bgcolor="#0F172A",
            height=420,
            margin=dict(l=10, r=10, t=20, b=10)
        )

        if "revenue" in y.lower():
            if time_series:
                fig.update_yaxes(tickprefix="£")
            else:
                fig.update_xaxes(tickprefix="£")

        st.plotly_chart(fig, use_container_width=True)

    if r["summary"]:
        st.subheader("AI Business Insights")
        st.markdown(r["summary"])

    st.subheader("Underlying data")

    formats = {
        col: st.column_config.NumberColumn(
            format="£%.2f"
        )
        for col in numeric
        if "revenue" in col.lower()
        or "price" in col.lower()
        or "order_value" in col.lower()
    }

    st.dataframe(
        df,
        column_config=formats,
        hide_index=True,
        use_container_width=True
    )

    with st.expander("Inspect generated SQL"):
        st.code(r["sql"], language="sql")

    st.download_button(
        "Export CSV",
        df.to_csv(index=False),
        file_name="insightbi_analysis.csv",
        mime="text/csv"
    )

st.divider()
st.caption(
    "InsightBI | Portfolio project. AI-generated analyses "
    "may contain errors. December 2011 is incomplete."
)
