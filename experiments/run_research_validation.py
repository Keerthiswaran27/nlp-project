import os
import sys
import time

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'src')))

from conflictlens.schemas.engine import Fact
from conflictlens.engine.blocking import CanonicalBlocker
from conflictlens.engine.detectors import (
    NumericalDetector, TemporalDetector, VersionDetector, 
    AuthorityDetector, SemanticDetector, ConflictDetectionEngine
)

def make_fact(f_id: str, ent: str, attr: str, val: str, **kwargs) -> Fact:
    kwargs.setdefault('chunk_id', "c1")
    kwargs.setdefault('document_id', "d1")
    kwargs.setdefault('source', "test")
    kwargs.setdefault('provenance', "prov")
    kwargs.setdefault('retrieval_score', 1.0)
    kwargs.setdefault('retrieval_rank', 1)
    
    return Fact(
        fact_id=f_id, entity=ent, attribute=attr, value=val,
        normalized_value=kwargs.pop('norm_val', val),
        **kwargs
    )

def test_scalability():
    print("--- SCALABILITY INSTRUMENTATION ---")
    facts = []
    # Generate 100 facts across 10 blocks (entities)
    for i in range(100):
        ent = f"Entity_{i % 10}"
        facts.append(make_fact(f"f_{i}", ent, "attr", str(i)))
        
    blocker = CanonicalBlocker()
    blocks = blocker.block_facts(facts)
    
    naive_pairs = (100 * 99) // 2
    
    print(f"Total facts: {blocker.stats['total_facts']}")
    print(f"Number of blocks: {blocker.stats['number_of_blocks']}")
    print(f"Max block size: {blocker.stats['max_block_size']}")
    print(f"Candidate comparisons (Blocked): {blocker.stats['candidate_comparisons']}")
    print(f"Naive comparisons (Unblocked): {naive_pairs}")
    
    # 450 vs 4950
    if blocker.stats['candidate_comparisons'] < naive_pairs:
        print("Success: Blocking significantly reduced candidate comparisons.\n")
    else:
        print("Failed: Blocking did not reduce candidate comparisons.\n")

def run_conflict_fixtures():
    print("--- CONTROLLED CONFLICT FIXTURES ---")
    
    # 1. NO_CONFLICT
    print("[1] NO_CONFLICT")
    f1 = make_fact("1", "A", "speed", "65 mph")
    f2 = make_fact("2", "A", "speed", "65 mph")
    edges = ConflictDetectionEngine().compare(f1, f2)
    # Expected: No edges, or maybe SUPPORTS
    print(f"Edges detected: {len(edges)}")
    
    # 2. NUMERICAL
    print("[2] NUMERICAL")
    f3 = make_fact("3", "B", "speed", "65", norm_val="65")
    f4 = make_fact("4", "B", "speed", "75", norm_val="75")
    edges = ConflictDetectionEngine().compare(f3, f4)
    for e in edges:
        print(f" - {e.conflict_type}: {e.edge_type} (Score: {e.detection_score:.2f})")
        
    # 3. TEMPORAL
    print("[3] TEMPORAL")
    f5 = make_fact("5", "C", "policy", "X", time="2020")
    f6 = make_fact("6", "C", "policy", "Y", time="2021")
    edges = ConflictDetectionEngine().compare(f5, f6)
    for e in edges:
        print(f" - {e.conflict_type}: {e.edge_type} (Score: {e.detection_score:.2f})")
        
    # 4. VERSION
    print("[4] VERSION")
    f7 = make_fact("7", "D", "limit", "100", version="v1")
    f8 = make_fact("8", "D", "limit", "120", version="v2")
    edges = ConflictDetectionEngine().compare(f7, f8)
    for e in edges:
        print(f" - {e.conflict_type}: {e.edge_type} (Score: {e.detection_score:.2f})")
        
    # 5. AUTHORITY
    print("[5] AUTHORITY")
    f9 = make_fact("9", "E", "claim", "true", metadata={"authority": "Gov"})
    f10 = make_fact("10", "E", "claim", "false", metadata={"authority": "News"})
    # Let's directly use authority detector
    edge = AuthorityDetector().detect(f9, f10)
    print(f" - {edge.conflict_type}: {edge.edge_type} (Score: {edge.detection_score:.2f})")
    
    # Authority UNKNOWN check
    f11 = make_fact("11", "E", "claim", "true")
    f12 = make_fact("12", "E", "claim", "false")
    edge2 = AuthorityDetector().detect(f11, f12)
    print(f" - {edge2.conflict_type}: {edge2.edge_type} (Score: {edge2.detection_score:.2f}) [EXPECTED UNKNOWN]")

def test_real_nli():
    print("\n--- DEBERTA NLI INTEGRATION ---")
    det = SemanticDetector()
    f1 = make_fact("1", "Movie", "ending", "The protagonist dies.")
    f2 = make_fact("2", "Movie", "ending", "The protagonist survives.")
    
    print("Running NLI inference (will download weights if missing)...")
    start = time.time()
    edge = det.detect(f1, f2)
    print(f"Time taken: {time.time() - start:.2f}s")
    if edge:
        print(f"Result: {edge.conflict_type} -> {edge.edge_type}")
        print(f"Model Probs: {edge.metadata}")
    else:
        print("No edge detected.")

def run():
    print("===========================================")
    print("PHASE 2 RESEARCH VALIDATION GATE")
    print("===========================================\n")
    test_scalability()
    run_conflict_fixtures()
    test_real_nli()
    print("\nValidation complete.")

if __name__ == "__main__":
    run()
