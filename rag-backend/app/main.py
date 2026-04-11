from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routes import upload, ask

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
    allow_credentials=True,
)

app.include_router(upload.router)
app.include_router(ask.router)