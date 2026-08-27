import os
import sys
import json

# Add src to python path for direct execution
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'src')))

from conflictlens.schemas import RetrievedChunk
from conflictlens.engine.report_generator import ConflictIntelligenceEngine

def run_smoke_test():
    print("="*60)
    print("PHASE 2 SMOKE TEST")
    print("="*60)
    
    # 1. Controlled Synthetic Evidence
    chunk1 = RetrievedChunk(
        chunk_id="c1", document_id="doc_a", 
        text="The speed limit on Highway 101 is 65 mph.", 
        source="Department of Transportation", 
        retrieval_score=0.95, retrieval_rank=1, metadata={}
    )
    
    chunk2 = RetrievedChunk(
        chunk_id="c2", document_id="doc_b", 
        text="According to the new local ordinance, the speed limit on Highway 101 is 75 mph.", 
        source="Local News", 
        retrieval_score=0.92, retrieval_rank=2, metadata={}
    )
    
    # We will override the mock extractor's output for this controlled test to ensure 
    # we get a clean conflict for the report demonstration.
    engine = ConflictIntelligenceEngine()
    
    # Injecting mocked structured output manually since our Mock LLM is just a dummy heuristic
    def custom_mock_extract(text: str):
        if "65 mph" in text:
            return [{"entity": "Highway 101", "attribute": "speed limit", "value": "65", "unit": "mph", "provenance": "The speed limit on Highway 101 is 65 mph."}]
        else:
            return [{"entity": "Highway 101", "attribute": "speed limit", "value": "75", "unit": "mph", "provenance": "the speed limit on Highway 101 is 75 mph."}]
            
    engine.extractor._mock_llm_call = custom_mock_extract
    
    print("\n1. Retrieved Evidence:")
    print(f" - {chunk1.source}: {chunk1.text}")
    print(f" - {chunk2.source}: {chunk2.text}")
    
    # 2. Process
    report = engine.process(query="What is the speed limit on Highway 101?", retrieved_chunks=[chunk1, chunk2])
    
    print("\n2. Extracted Facts:")
    for f_id, f in report.facts.items():
        print(f" - [{f_id}] {f.entity} | {f.attribute} = {f.value} {f.unit} (Norm: {f.normalized_value})")
        
    print("\n3. Detected Conflict Edges:")
    for e in report.edges:
        print(f" - {e.source_fact_id} -> {e.target_fact_id} [{e.edge_type}] ({e.conflict_type}) Conf: {e.detection_score:.2f}")
        
    print("\n4. Classification, Severity, & Hypothesized Cause:")
    for g in report.conflict_groups:
        print(f" - Group {g.group_id}: Type={g.primary_conflict_type}, Severity={g.severity:.2f}, Cause={g.hypothesized_cause}")
        
    print("\n5. Evidence Ranking & Trust:")
    for r in report.ranked_evidence:
        print(f" - Rank {r.rank}: Fact {r.fact_id} | Trust Score = {r.trust_score:.4f}")
        
    print("\n6. Final Conflict Report JSON Dump (abbreviated):")
    # Truncate the full dump for readability
    report_dict = report.model_dump()
    print(json.dumps(report_dict, indent=2)[:1000] + "\n... [TRUNCATED] ...")
    
    print("\nPhase 2 Smoke Test Complete.")

if __name__ == "__main__":
    run_smoke_test()
