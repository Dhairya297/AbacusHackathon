import os
import uuid
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from openai import OpenAI

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

CHARTS_DIR = "charts"
os.makedirs(CHARTS_DIR, exist_ok=True)
file_path = os.path.abspath(f"{CHARTS_DIR}/chart_{uuid.uuid4().hex[:8]}.png")


# Extract dataset summary for the LLM
def summarize_dataframe(df: pd.DataFrame):
    return {
        "columns": list(df.columns),
        "dtypes": df.dtypes.astype(str).to_dict(),
        "sample": df.head(5).to_dict(orient="records"),
        "numeric_columns": list(df.select_dtypes("number").columns),
        "categorical_columns": list(df.select_dtypes("object").columns)
    }


# LLM Prompt (Strict, Production-grade)
CHART_PROMPT = """
You are a Python matplotlib chart generator.

STRICT RULES (DO NOT BREAK):
- Output ONLY valid Python code.
- No markdown.
- No backticks.
- No English explanation.
- No comments.
- Do NOT create df. It already exists.
- Do NOT reference variables: data, sql_rows, dataset.
- Do NOT write: df = pd.DataFrame(...)
- Do NOT call plt.show(), plt.savefig(), or plt.close().

Dataset Summary:
Columns: {columns}
Dtypes: {dtypes}
Sample Rows: {sample}
Numeric Columns: {numeric_columns}
Categorical Columns: {categorical_columns}

Create the BEST visualization for this dataset using matplotlib.pyplot as plt.

Chart selection logic:
- If there is a categorical + numeric column → bar chart.
- If there is a date column → line chart (sorted).
- If only numeric columns → histogram.
- If two numeric columns → scatter plot.

Output ONLY pure Python code.
"""


# Generate Chart via LLM
def generate_chart_code(df):
    summary = summarize_dataframe(df)

    prompt = CHART_PROMPT.format(
        columns=summary["columns"],
        dtypes=summary["dtypes"],
        sample=summary["sample"],
        numeric_columns=summary["numeric_columns"],
        categorical_columns=summary["categorical_columns"],
    )

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.2,
    )

    code = response.choices[0].message.content.strip()
    # print("\n--- LLM GENERATED CODE ---\n", code, "\n--------------------------")

    return code


# Fallback Chart Generator (never fails)
def fallback_chart(df, query):
    plt.figure()

    try:
        # Categorical + numeric fallback
        numeric_cols = df.select_dtypes("number").columns
        categorical_cols = df.select_dtypes("object").columns

        if len(categorical_cols) > 0 and len(numeric_cols) > 0:
            df.groupby(categorical_cols[0])[numeric_cols[0]].sum().plot(kind="bar")
        elif len(numeric_cols) >= 1:
            df[numeric_cols[0]].plot(kind="hist")
        else:
            df.plot(kind="line")
    except:
        df.plot(kind="line")  # absolute fallback

    file_path = f"{CHARTS_DIR}/chart_{uuid.uuid4().hex[:8]}.png"
    plt.title(query)
    plt.tight_layout()
    plt.savefig(file_path)
    plt.close()
    return file_path


# Execute LLM Chart Code Safely
def generate_dynamic_chart(sql_rows, query="chart"):
    if not sql_rows or len(sql_rows) == 0:
        return None

    df = pd.DataFrame(sql_rows)

    # 1) Get LLM-generated code
    code = generate_chart_code(df)

    # Reject invalid code early
    forbidden = ["DataFrame", "pd.DataFrame", "data", "sql_rows", "savefig", "show("]
    if any(f in code for f in forbidden):
        print("LLM produced forbidden code → using fallback chart.")
        return fallback_chart(df, query)

    # 2) Execute code safely
    exec_env = {"df": df, "plt": plt}

    try:
        exec(code, exec_env)
    except Exception as e:
        print("Chart execution failed:", e)
        return fallback_chart(df, query)

    # 3) Force-save chart
    file_path = f"{CHARTS_DIR}/chart_{uuid.uuid4().hex[:8]}.png"
    plt.tight_layout()
    plt.savefig(file_path)
    plt.close()

    return file_path

