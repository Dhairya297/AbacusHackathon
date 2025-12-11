import os
import markdown
from bs4 import BeautifulSoup
from nlp.sql_llm_generator import execute_nlp_query
from rag.retriever import retrieve_reasons
from analytics.charts import generate_dynamic_chart
from openai import OpenAI

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))


# MARKDOWN → CLEAN HTML
def markdown_to_clean_html(md_text):
    """Convert markdown into sanitized HTML for bubble rendering."""

    html = markdown.markdown(md_text)
    soup = BeautifulSoup(html, "html.parser")

    # Convert markdown headings → styled divs
    for h in soup.find_all(["h1", "h2", "h3"]):
        h.name = "div"
        h["style"] = (
            "font-weight:700; font-size:20px; margin-top:12px; "
            "margin-bottom:6px; color:#222;"
        )

    # Normalize paragraphs
    for p in soup.find_all("p"):
        p["style"] = "margin-bottom:8px; font-size:15px; color:#333;"

    return str(soup)


# LLM PROMPT (NO MARKDOWN)
INSIGHT_PROMPT = """
You are an expert insurance claims analyst.

Given:
SQL Results: {sql_results}
Relevant Denial Evidence: {rag_results}

Write a clear business insight in 3 numbered sections:

1. Summary of what is happening — describe major numbers, patterns, and trends.
2. Why it is happening — explain root causes behind denials.
3. Recommendation — provide an actionable step for improving claims outcomes.

Write in plain English.
Do NOT use markdown syntax like ###, ##, *, -, or backticks.
Just return clean numbered sections with normal sentences.
"""


# RULE: WHEN TO USE RAG
def should_use_rag(query: str) -> bool:
    keywords = ["why", "reason", "cause", "explain", "issue", "denied", "rejected"]
    return any(word in query.lower() for word in keywords)


# GENERATE INSIGHT
def generate_insight(sql_results, rag_results):
    prompt = INSIGHT_PROMPT.format(
        sql_results=sql_results,
        rag_results=rag_results
    )

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.2
    )

    raw_text = response.choices[0].message.content.strip()

    # Convert plain text → formatted HTML for UI
    return markdown_to_clean_html(raw_text)


# FULL PIPELINE
def full_pipeline(query: str):
    # SQL — WHAT happened
    sql_response = execute_nlp_query(query)
    sql_data = sql_response["result"]["data"]

    # RAG — WHY it happened
    rag_results = []
    if should_use_rag(query):
        rag_results = retrieve_reasons(query, sql_data)

    # LLM Insight
    insight_html = generate_insight(sql_data, rag_results)

    # Dynamic Chart (LLM-generated matplotlib code)
    chart_path = None
    if len(sql_data) > 0:
        chart_path = generate_dynamic_chart(sql_data, query)

    return {
        "query": query,
        "generated_sql": sql_response["sql"],
        "sql_rows": sql_data,
        "rag_evidence": rag_results,
        "insight": insight_html,   
        "chart_path": chart_path,
    }

