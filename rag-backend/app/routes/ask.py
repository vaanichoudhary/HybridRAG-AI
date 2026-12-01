from fastapi import APIRouter, Depends, Request
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field

from app.auth import get_current_user
from app.db_models import User
from app.rate_limit import limiter
from app.services.rag_service import ask_stream

router = APIRouter()


class QueryRequest(BaseModel):
    query: str = Field(min_length=1, max_length=2000)


@router.post("/ask")
@limiter.limit("20/minute")
async def ask(request: Request, req: QueryRequest, user: User = Depends(get_current_user)):
    return StreamingResponse(ask_stream(user.id, req.query), media_type="text/plain")
