from rag.retriever import retrieve_reasons

query = "missing documentation for procedure"
results = retrieve_reasons(query)

print("Retrieved RAG docs:")
for r in results:
    print(r)
