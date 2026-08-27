from typing import List, Optional, Dict, Any, Tuple
from pydantic import BaseModel, Field

class Fact(BaseModel):
    fact_id: str
    chunk_id: str
    document_id: str
    source: str
    entity: str
    attribute: str
    value: str
    normalized_value: Optional[str] = None
    unit: Optional[str] = None
    time: Optional[str] = None
    version: Optional[str] = None
    provenance: str  # e.g., original text span or explanation of origin
    retrieval_score: float
    retrieval_rank: int
    metadata: Dict[str, Any] = Field(default_factory=dict)
    
class ConflictEdge(BaseModel):
    source_fact_id: str
    target_fact_id: str
    edge_type: str # 'SUPPORTS', 'CONTRADICTS', 'SAME_SOURCE', 'DERIVED_FROM'
    conflict_type: Optional[str] = None # 'NUMERICAL', 'TEMPORAL', 'VERSION', 'AUTHORITY', 'SEMANTIC'
    detection_score: float
    detection_method: str
    metadata: Dict[str, Any] = Field(default_factory=dict)

class ConflictGroup(BaseModel):
    group_id: str
    fact_ids: List[str]
    primary_conflict_type: str
    severity: float
    hypothesized_cause: Optional[str] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)
    
class EvidenceRanking(BaseModel):
    fact_id: str
    trust_score: float
    rank: int
    features: Dict[str, float]
    
class ConflictReport(BaseModel):
    query: str
    total_retrieved_chunks: int
    total_extracted_facts: int
    number_of_blocks: int
    conflict_detected: bool
    conflict_count: int
    conflict_groups: List[ConflictGroup]
    facts: Dict[str, Fact] # fact_id -> Fact
    edges: List[ConflictEdge]
    ranked_evidence: List[EvidenceRanking]
    processing_statistics: Dict[str, Any]
