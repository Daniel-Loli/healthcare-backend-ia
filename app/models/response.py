# app/models/response.py
from typing import List, Optional
from pydantic import BaseModel


class Source(BaseModel):
    doc_name: str
    page: Optional[int] = None
    snippet: str


class RAGResponse(BaseModel):
    answer: str
    sources: List[Source]
