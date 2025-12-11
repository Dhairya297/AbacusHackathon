from db.connection import get_connection
import pandas as pd

def run_sql_query(sql: str):
    try:
        conn = get_connection()
        df = pd.read_sql_query(sql, conn)
        conn.close()

        # Convert DataFrame to list of dicts (JSON serializable)
        return {
            "status": "success",
            "data": df.to_dict(orient="records"),
            "columns": list(df.columns),
            "row_count": len(df)
        }

    except Exception as e:
        return {
            "status": "error",
            "message": str(e),
            "query": sql
        }
