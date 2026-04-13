from fastapi import APIRouter
from pydantic import BaseModel
from app.services.rag_service import get_answer
from app.services.rag_service import get_cached_response

router = APIRouter()

class QueryRequest(BaseModel):
    query: str

@router.post("/ask")
async def ask(req: QueryRequest):
    
    cached = get_cached_response(req.query)

    if cached:
     return {"answer": cached}
    
    response = get_answer(req.query)

    if response is None:
        return {"error": "No documents ingested yet."}

    return {"answer": response}