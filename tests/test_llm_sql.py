from nlp.sql_llm_generator import execute_nlp_query

query = "show denied claims"
response = execute_nlp_query(query)

print("Generated SQL:", response["sql"])
print(response["result"])
