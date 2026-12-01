from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded

from app.config import FRONTEND_ORIGINS
from app.rate_limit import limiter
from app.routes import ask, auth, documents, upload

app = FastAPI(title="AskMyNotes RAG API")

app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

app.add_middleware(
    CORSMiddleware,
    allow_origins=FRONTEND_ORIGINS,
    allow_methods=["*"],
    allow_headers=["*"],
    allow_credentials=False,
)

app.include_router(auth.router)
app.include_router(upload.router)
app.include_router(ask.router)
app.include_router(documents.router)


@app.get("/health")
def health():
    return {"status": "ok"}
