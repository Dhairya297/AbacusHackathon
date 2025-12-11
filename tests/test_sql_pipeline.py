from db.query_engine import run_sql_query

if __name__ == "__main__":
    sql = "SELECT COUNT(*) as total_claims FROM claims;"
    result = run_sql_query(sql)
    print(result)
