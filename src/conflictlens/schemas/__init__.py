"""
Data contracts for ConflictLens Phase 1.
"""
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field

class Document(BaseModel):
    document_id: str
    text: str
    metadata: Dict[str, Any] = Field(default_factory=dict)
    
class Chunk(BaseModel):
    chunk_id: str
    document_id: str
    text: str
    page: Optional[int] = None
    source: str
    metadata: Dict[str, Any] = Field(default_factory=dict)

class RetrievedChunk(Chunk):
    retrieval_score: float
    retrieval_rank: int

class ExperimentCase(BaseModel):
    case_id: str
    query: str
    documents: List[Document] = Field(default_factory=list)
    # The following fields are future-compatible for Phase 2+ benchmark evaluation
    expected_conflict: Optional[bool] = None
    conflict_type: Optional[str] = None
    domain: Optional[str] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)

class RetrievalResult(BaseModel):
    case_id: str
    query: str
    retrieved_chunks: List[RetrievedChunk]
    latency_ms: float

class ExperimentRun(BaseModel):
    experiment_id: str
    timestamp: str
    configuration: Dict[str, Any]
    model_info: Dict[str, Any]
    dataset_version: str

class ResultRecord(BaseModel):
    run_info: ExperimentRun
    results: List[RetrievalResult]
    summary: Dict[str, Any]
