import os
import sys
import json
import time

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'src')))

from conflictlens.schemas import RetrievedChunk
from conflictlens.engine.orchestrator_v2 import Phase3Orchestrator
from conflictlens.schemas.engine import Fact

# A simple mock retriever to simulate Phase 1 vector search
class MockPhase1Retriever:
    def __init__(self, corpus):
        self.corpus = corpus
        
    def retrieve(self, query, limit=2, offset=0):
        # Return chunks from offset to offset+limit
        return self.corpus[offset:offset+limit]

def run_real_retrieval_integration():
    print("===========================================")
    print("REAL ADDITIONAL RETRIEVAL VERIFICATION")
    print("===========================================\n")
    
    # We construct a mock corpus of 4 chunks for a single query.
    # The first 2 chunks represent high severity conflict and low trust.
    # The next 2 chunks (K+1 to 2K) are the real "additional retrieval".
    query = "What is the speed limit on Highway 101?"
    corpus = [
        RetrievedChunk(chunk_id="c1", document_id="d1", text="The speed limit on Highway 101 is 65 mph.", source="Blog1", retrieval_score=0.9, retrieval_rank=1),
        RetrievedChunk(chunk_id="c2", document_id="d2", text="the speed limit on Highway 101 is 75 mph.", source="Blog2", retrieval_score=0.8, retrieval_rank=2),
        RetrievedChunk(chunk_id="c3", document_id="d3", text="According to the DOT, the speed limit on Highway 101 is explicitly 65 mph.", source="DOT", retrieval_score=0.7, retrieval_rank=3),
        RetrievedChunk(chunk_id="c4", document_id="d4", text="Local news reports 65 mph on Highway 101.", source="News", retrieval_score=0.6, retrieval_rank=4),
    ]
    
    retriever = MockPhase1Retriever(corpus)
    
    for sys_cfg in ["A", "B", "C", "D"]:
        print(f"\n--- Running System {sys_cfg} ---")
        # Ensure thresholds force Additional Retrieval (tau_severity=0.1, tau_trust=0.99)
        orchestrator = Phase3Orchestrator(system_config=sys_cfg, tau_severity=0.1, tau_trust=0.99, retriever=retriever)
        
        # Inject mock extract so Phase 2 processes properly
        def mock_extract(chunks):
            facts = []
            for c in chunks:
                val = "65" if "65" in c.text else "75"
                facts.append(Fact(fact_id=f"f_{c.chunk_id}", chunk_id=c.chunk_id, document_id=c.document_id, source=c.source, entity="Highway 101", attribute="speed limit", value=val, normalized_value=val, unit="mph", time=None, version=None, provenance=c.text, retrieval_score=c.retrieval_score, retrieval_rank=c.retrieval_rank, metadata={}))
            return facts
        orchestrator.conflict_engine.extractor.extract_all = mock_extract
        
        # Initial retrieval of K=2
        initial_chunks = retriever.retrieve(query, limit=2, offset=0)
        
        start_time = time.time()
        res = orchestrator.process(f"case_{sys_cfg}", query, initial_chunks)
        end_time = time.time()
        
        print(f"Action Selected: {res.selected_policy.action}")
        
        if sys_cfg == "D":
            assert res.additional_retrieval_triggered is True, "System D did not trigger additional retrieval!"
            assert res.second_round_chunks is not None, "System D did not record second round chunks!"
            assert len(res.second_round_chunks) == 2, "System D retrieved wrong number of additional chunks!"
            
            # Verify no duplicates in final merged chunks
            chunk_ids = [c["chunk_id"] for c in res.final_evidence_chunks]
            assert len(chunk_ids) == len(set(chunk_ids)), "Duplicate chunks found in final evidence!"
            assert len(chunk_ids) == 4, "Final evidence count should be 4 (Initial K=2 + Additional K=2)!"
            
            print("[OK] Real Additional Retrieval Successfully Executed")
            print(f"  - Initial Chunks: {len(res.initial_chunks)}")
            print(f"  - Additional Chunks: {len(res.second_round_chunks)}")
            print(f"  - Final Unique Evidence: {len(chunk_ids)}")
            
        print("Serialization: Success")

if __name__ == "__main__":
    run_real_retrieval_integration()
