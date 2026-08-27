from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field
from enum import Enum

class ConflictType(str, Enum):
    NO_CONFLICT = "NO_CONFLICT"
    NUMERICAL = "NUMERICAL"
    TEMPORAL = "TEMPORAL"
    VERSION = "VERSION"
    AUTHORITY = "AUTHORITY"
    SEMANTIC = "SEMANTIC"

class SeverityLevel(str, Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    NOT_APPLICABLE = "NOT_APPLICABLE"

class PolicyAction(str, Enum):
    NORMAL_ANSWER = "NORMAL_ANSWER"
    PRESENT_CONFLICT = "PRESENT_CONFLICT"
    ABSTAIN_OR_UNCERTAIN = "ABSTAIN_OR_UNCERTAIN"
    ADDITIONAL_RETRIEVAL = "ADDITIONAL_RETRIEVAL"

class EvidenceChunk(BaseModel):
    chunk_id: str
    text: str
    source: str
    metadata: Dict[str, Any] = Field(default_factory=dict)

class BenchmarkCase(BaseModel):
    case_id: str
    query: str
    evidence_chunks: List[EvidenceChunk]
    conflict_exists: bool
    conflict_type: ConflictType
    intended_severity: SeverityLevel
    expected_policy: PolicyAction
    expected_answer_constraints: str
    provenance_type: str = Field(default="CONTROLLED")
    mock_additional_chunks: List[EvidenceChunk] = Field(default_factory=list)
    metadata: Dict[str, Any] = Field(default_factory=dict)

class MetamorphicCase(BenchmarkCase):
    parent_case_id: str
    transformation_type: str
    expected_behavior: str

class BenchmarkManifest(BaseModel):
    benchmark_version: str
    construction_date: str
    total_cases: int
    split: str  # e.g., 'dev' or 'test'
    conflict_distribution: Dict[str, int]
    severity_distribution: Dict[str, int]
    policy_distribution: Dict[str, int]
    provenance_type: str
    track: str  # 'Track 1', 'Track 2', 'Track 3'
    case_generation_metadata: Dict[str, Any]
    sealed: bool = False
