import numpy as np
from rag.embedder import get_embedding
from rag.vector_store import query_similar
from db.query_engine import run_sql_query

def retrieve_reasons(query: str, sql_rows=None, k: int = 3):
    
    # If SQL returned denied claims, use their denial texts as context
    if sql_rows:
        deny_texts = [
            row.get("denial_reason")
            for row in sql_rows
            if row.get("denial_reason")
        ]
        if deny_texts:
            embeddings = [get_embedding(t) for t in deny_texts]
            avg_embedding = list(np.mean(embeddings, axis=0))
            claim_ids = query_similar(avg_embedding, k)
        else:
            claim_ids = query_similar(get_embedding(query), k)
    else:
        claim_ids = query_similar(get_embedding(query), k)

    results = []
    for cid in claim_ids:
        sql = f"SELECT denial_reason FROM claims WHERE claim_id = '{cid}' LIMIT 1;"
        resp = run_sql_query(sql)
        if resp["row_count"] > 0:
            text = resp["data"][0]["denial_reason"]
            results.append({"claim_id": cid, "text": text})

    return results
