from fastapi import FastAPI
from pydantic import BaseModel
from nlp.response_fusion import full_pipeline

app = FastAPI(title="Claims Intelligence API")

class QueryRequest(BaseModel):
    query: str
    
@app.post("/health")
def health_check(): 
    return {"status": "ok"}

@app.post("/query")
def run_query(req: QueryRequest):
    result = full_pipeline(req.query)
    return result
