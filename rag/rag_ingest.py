import pandas as pd
from rag.embedder import get_embedding
from rag.vector_store import add_document

CSV_PATH = "data/raw/claims.csv"

def ingest_rag_data():
    df = pd.read_csv(CSV_PATH)
    
    df = df[df["denial_reason"].notnull()]  # only denied claims

    for idx, row in df.iterrows():
        doc_id = str(row["claim_id"])
        text = row["denial_reason"]

        embedding = get_embedding(text)
        add_document(doc_id, embedding)

    print("RAG ingestion completed. Vector DB updated!")

if __name__ == "__main__":
    ingest_rag_data()
