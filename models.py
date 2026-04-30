from pydantic import BaseModel
from typing import Optional, List
from enum import Enum

class SourceType(str, Enum):
    slack = "slack"
    email = "email"
    github = "github"
    notion = "notion"
    gdoc = "gdoc"
    jira = "jira"
    manual = "manual"

class IngestRequest(BaseModel):
    content: str
    source_type: SourceType
    author: str
    source_id: str
    timestamp: Optional[str] = None
    metadata: Optional[dict] = {}

class IngestResponse(BaseModel):
    doc_id: str
    entities_extracted: List[str]
    topics: List[str]
    author: str
    chunk_count: int

class QueryRequest(BaseModel):
    question: str
    top_k: int = 5

class Citation(BaseModel):
    source_type: str
    author: str
    source_id: str
    excerpt: str
    relevance_score: float

class QueryResponse(BaseModel):
    answer: str
    citations: List[Citation]
    suggested_expert: Optional[str]
    confidence: float
