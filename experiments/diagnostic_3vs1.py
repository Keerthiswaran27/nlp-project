import os
import sys

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "src")))

from conflictlens.engine.orchestrator_v2 import Phase3Orchestrator
from conflictlens.schemas.benchmark import BenchmarkCase
from conflictlens.schemas import RetrievedChunk

def diagnostic():
    print("=== DIAGNOSTIC: 3 vs 1 CONFIGURATION ===")
    base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "data", "benchmark", "benchmark_v2"))
    
    target_case = None
    with open(os.path.join(base_dir, "track1_test.jsonl"), "r", encoding="utf-8", errors="replace") as f:
        for line in f:
            if "num-008" in line:
                target_case = BenchmarkCase.model_validate_json(line)
                break
                
    side_a = target_case.evidence_chunks[0]
    side_b = target_case.evidence_chunks[1]
    
    new_chunks = []
    # 3 chunks for side A
    for i in range(3):
        new_chunks.append(RetrievedChunk(
            chunk_id=f"side_a_{i}",
            document_id="doc_a",
            text=side_a.text,
            source=side_a.source,
            metadata=side_a.metadata,
            retrieval_score=0.95,
            retrieval_rank=0
        ))
    
    # 1 chunk for side B
    new_chunks.append(RetrievedChunk(
        chunk_id="side_b_0",
        document_id="doc_b",
        text=side_b.text,
        source=side_b.source,
        metadata=side_b.metadata,
        retrieval_score=0.95,
        retrieval_rank=3
    ))
        
    orchestrator = Phase3Orchestrator(system_config="C")
    res = orchestrator.process(target_case.case_id, target_case.query, new_chunks)
    
    print(f"Policy Output: {res.selected_policy.action}")
    
    if res.conflict_report:
        for g in res.conflict_report.get('conflict_groups', []):
            print(f"Group {g['group_id']}: severity={g['severity']:.2f}, facts={g['fact_ids']}")
        for r in res.conflict_report.get('ranked_evidence', []):
            print(f"Fact {r['fact_id']}: trust={r['trust_score']:.2f}")

if __name__ == "__main__":
    diagnostic()
