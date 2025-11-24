# app/main.py
import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

from app.models.request import RAGRequest
from app.models.response import RAGResponse
from app.services.rag_engine import run_rag

load_dotenv()

app = FastAPI(title="HealthCare RAG Engine")


# CORS
origins = os.getenv("ALLOWED_ORIGINS", "").split(",") if os.getenv("ALLOWED_ORIGINS") else ["*"]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health_check():
    return {"status": "ok"}


@app.post("/rag/query", response_model=RAGResponse)
async def rag_query(payload: RAGRequest):
    """
    Endpoint principal que usará tu backend Express (/chat/ask).
    Recibe pregunta + historial y devuelve respuesta + fuentes.
    """
    result = run_rag(payload.question, payload.history)
    return result
