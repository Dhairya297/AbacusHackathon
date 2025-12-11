import os
import uuid
import pandas as pd
import matplotlib.pyplot as plt


CHARTS_DIR = "charts"
os.makedirs(CHARTS_DIR, exist_ok=True)


def generate_chart(sql_rows, title="Insight Chart"):
    if not sql_rows or len(sql_rows) == 0:
        return None

    df = pd.DataFrame(sql_rows)

    # Auto-detect chart type
    if "count" in df.columns:  # Aggregation result
        x = df.columns[0]
        y = "count"
        df.plot(kind="bar", x=x, y=y)
    elif "claim_date" in df.columns:  # Time based result
        df["claim_date"] = pd.to_datetime(df["claim_date"])
        df.set_index("claim_date").resample("M").size().plot(kind="line")
        plt.xlabel("Month")
        plt.ylabel("Count")
    else:
        # If no aggregation, show claim amounts distribution
        if "claim_amount" in df.columns:
            df["claim_amount"].plot(kind="hist")
            plt.xlabel("Claim Amount")
            plt.ylabel("Frequency")
        else:
            return None

    file_name = f"{CHARTS_DIR}/chart_{uuid.uuid4().hex[:8]}.png"
    plt.title(title)
    plt.tight_layout()
    plt.savefig(file_name)
    plt.close()
    return file_name
