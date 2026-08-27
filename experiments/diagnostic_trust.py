import os
import sys
import copy

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "src")))

from conflictlens.engine.orchestrator_v2 import Phase3Orchestrator
from conflictlens.schemas.benchmark import BenchmarkCase, EvidenceChunk
from conflictlens.schemas import RetrievedChunk

def diagnostic():
    print("=== DIAGNOSTIC: VERIFYING CORROBORATION HYPOTHESIS ===")
    base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "data", "benchmark", "benchmark_v2"))
    dev_path = os.path.join(base_dir, "track1_dev.jsonl")
    
    # We load num-008, which previously failed to reach PRESENT_CONFLICT
    import json
    target_case = None
    with open(os.path.join(base_dir, "track1_test.jsonl"), "r", encoding="utf-8", errors="replace") as f:
        for line in f:
            if "num-008" in line:
                target_case = BenchmarkCase.model_validate_json(line)
                break
                
    if not target_case:
        print("Case not found.")
        return
        
    print(f"Original Initial Chunks: {len(target_case.evidence_chunks)}")
    
    # Reconstruct the chunks with massive corroboration
    # Side A (chunk 0), Side B (chunk 1)
    side_a = target_case.evidence_chunks[0]
    side_b = target_case.evidence_chunks[1]
    
    new_chunks = []
    # Add 3 chunks for side A
    for i in range(3):
        new_chunks.append(RetrievedChunk(
            chunk_id=f"side_a_{i}",
            document_id="doc_a",
            text=side_a.text, # Exact same text to ensure exact extraction block and corroboration
            source=side_a.source,
            metadata=side_a.metadata,
            retrieval_score=0.95,
            retrieval_rank=i
        ))
    
    # Add 3 chunks for side B
    for i in range(3):
        new_chunks.append(RetrievedChunk(
            chunk_id=f"side_b_{i}",
            document_id="doc_b",
            text=side_b.text,
            source=side_b.source,
            metadata=side_b.metadata,
            retrieval_score=0.95,
            retrieval_rank=i+3
        ))
        
    orchestrator = Phase3Orchestrator(system_config="C")
    print(f"Loaded tau_trust={orchestrator.policy.tau_trust}")
    
    res = orchestrator.process(target_case.case_id, target_case.query, new_chunks)
    
    print(f"New Policy Output: {res.selected_policy.action}")
    
    # Check max trust
    if res.conflict_report:
        trust_scores = [rank['trust_score'] for rank in res.conflict_report.get('ranked_evidence', [])]
        print(f"Computed Trust Scores: {trust_scores}")
        
    if res.selected_policy.action == "PRESENT_CONFLICT":
        print("CONCLUSION VERIFIED: Injecting corroborating chunks successfully allows the unsupervised framework to mathematically surpass tau_trust and output PRESENT_CONFLICT.")
    else:
        print("CONCLUSION FAILED: Even with corroboration, it did not reach PRESENT_CONFLICT.")

if __name__ == "__main__":
    diagnostic()
