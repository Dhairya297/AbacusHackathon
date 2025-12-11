import os
from dotenv import load_dotenv
from openai import OpenAI
from db.query_engine import run_sql_query
from nlp.sql_llm_prompt import SQL_PROMPT

load_dotenv() 

client = OpenAI(
    api_key=os.getenv("OPENAI_API_KEY"),
)

def enforce_case_insensitive(sql):
    sql = sql.replace("claim_status = 'denied'", "LOWER(claim_status) = 'denied'")
    sql = sql.replace("claim_status = 'approved'", "LOWER(claim_status) = 'approved'")
    return sql

def clean_sql(sql_text: str):

    sql_text = sql_text.replace("```sql", "").replace("```", "").strip()

    if not sql_text.endswith(";"):
        sql_text += ";"

    return sql_text

def llm_to_sql(query: str):
    prompt = SQL_PROMPT.format(query=query)

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}],
        temperature=0
    )

    raw_sql = response.choices[0].message.content.strip()
    sql = clean_sql(raw_sql)
    sql = enforce_case_insensitive(sql)
    return sql

def execute_nlp_query(query: str):
    sql = llm_to_sql(query)
    result = run_sql_query(sql)
    return {
        "sql": sql,
        "result": result
    }
