# app/models/request.py
from typing import List, Literal, Optional
from pydantic import BaseModel


class HistoryItem(BaseModel):
    role: Literal["user", "assistant"]
    content: str


class RAGRequest(BaseModel):
    question: str
    history: List[HistoryItem] = []
