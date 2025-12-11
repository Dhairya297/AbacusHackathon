from nlp.response_fusion import full_pipeline

query = "Count of claims by speciality"
resp = full_pipeline(query)

print(resp["generated_sql"])
print(resp["sql_rows"])
print("Chart Path:", resp["chart_path"])
print("\nInsight:\n", resp["insight"])
