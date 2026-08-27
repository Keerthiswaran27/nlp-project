from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional

@dataclass
class PolicyDecision:
    action: str  # NORMAL_ANSWER, ADDITIONAL_RETRIEVAL, PRESENT_CONFLICT, ABSTAIN_OR_UNCERTAIN
    trigger_conditions: Dict[str, Any]
    max_severity: float
    max_trust: float
    primary_conflict_type: str
    policy_version: str
    relevant_evidence_ids: List[str]

@dataclass
class ExperimentResultSchema:
    case_id: str
    query: str
    experiment_id: str
    configuration_version: str
    
    # Phase 1 & 2 Snapshots
    initial_chunks: List[Dict[str, Any]]
    conflict_report: Dict[str, Any]
    
    # Phase 3 Policy & Retrieval
    selected_policy: PolicyDecision
    additional_retrieval_triggered: bool
    second_round_chunks: Optional[List[Dict[str, Any]]] = None
    final_evidence_chunks: List[Dict[str, Any]] = field(default_factory=list)
    
    # Generation
    generation_model: str = "gpt-4o-mini"
    final_prompt_metadata: Dict[str, Any] = field(default_factory=dict)
    final_answer: str = ""
    
    # Metrics
    input_tokens: int = 0
    output_tokens: int = 0
    total_tokens: int = 0
    latency_ms: float = 0.0
    estimated_cost: float = 0.0
    
    # To be filled in Phase 4
    evaluation_fields: Dict[str, Any] = field(default_factory=dict)
