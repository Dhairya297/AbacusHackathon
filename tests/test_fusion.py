from nlp.response_fusion import full_pipeline


#query = "Why are migraine claims denied?"
query = "Show me claims for Diabetes"
response = full_pipeline(query)

print("\n--- SQL Used ---")
print(response["generated_sql"])

print("\n--- SQL Results ---")
print(response["sql_rows"])

print("\n--- RAG Evidence ---")
print(response["rag_evidence"])

print("\n--- Insight ---")
print(response["insight"])
