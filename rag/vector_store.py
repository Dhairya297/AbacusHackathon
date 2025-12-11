import faiss
import numpy as np
import pickle
import os

VECTOR_DB_PATH = "data/embeddings/faiss_index.bin"
ID_DB_PATH = "data/embeddings/id_map.pkl"

dimension = 384  # MiniLM embedding size

# Load or create index
if os.path.exists(VECTOR_DB_PATH):
    index = faiss.read_index(VECTOR_DB_PATH)
    with open(ID_DB_PATH, "rb") as f:
        id_map = pickle.load(f)
else:
    index = faiss.IndexFlatL2(dimension)
    id_map = {}

def save_index():
    faiss.write_index(index, VECTOR_DB_PATH)
    with open(ID_DB_PATH, "wb") as f:
        pickle.dump(id_map, f)

def add_document(doc_id: str, embedding: list):
    vector = np.array([embedding]).astype("float32")

    index.add(vector)
    id_map[index.ntotal - 1] = doc_id

    save_index()

def query_similar(embedding: list, top_k=3):
    vector = np.array([embedding]).astype("float32")
    distances, indices = index.search(vector, top_k)

    results = []
    for idx in indices[0]:
        if idx in id_map:
            results.append(id_map[idx])

    return results
