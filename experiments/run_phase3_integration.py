import os
import sys
import json

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'src')))

from conflictlens.schemas import RetrievedChunk
from conflictlens.engine.orchestrator_v2 import Phase3Orchestrator

def run_integration():
    print("===========================================")
    print("PHASE 3 INTEGRATION FIXTURES")
    print("===========================================\n")
    
    # Let's mock a query where two sources contradict numerically
    query = "What is the speed limit on Highway 101?"
    chunk1 = RetrievedChunk(chunk_id="c1", document_id="d1", text="The speed limit on Highway 101 is 65 mph.", source="DOT", retrieval_score=0.9, retrieval_rank=1)
    chunk2 = RetrievedChunk(chunk_id="c2", document_id="d2", text="the speed limit on Highway 101 is 75 mph.", source="News", retrieval_score=0.8, retrieval_rank=2)
    
    # We will inject our mock extractor manually like in Phase 2, but for Phase 3 we will mock it at the engine level for tests
    # Wait, Phase 3 Orchestrator uses the real ConflictIntelligenceEngine. If OPENAI_API_KEY is not set, it might fail or we should just use a mocked extractor.
    
    # Actually, we can just run System A, B, C, D and ensure they serialize correctly.
    # Since we don't have OPENAI_API_KEY set reliably here, our GenerationLLMProvider and RealLLMExtractor have fallback mocks.
    
    for sys_cfg in ["A", "B", "C", "D"]:
        print(f"\n--- Running System {sys_cfg} ---")
        orchestrator = Phase3Orchestrator(system_config=sys_cfg)
        
        # Inject mock extract
        def mock_extract(chunks):
            from conflictlens.schemas.engine import Fact
            facts = []
            for c in chunks:
                val = "65" if "65" in c.text else "75"
                facts.append(Fact(fact_id=f"f_{c.chunk_id}", chunk_id=c.chunk_id, document_id=c.document_id, source=c.source, entity="Highway 101", attribute="speed limit", value=val, normalized_value=val, unit="mph", time=None, version=None, provenance=c.text, retrieval_score=c.retrieval_score, retrieval_rank=c.retrieval_rank, metadata={}))
            return facts
        
        orchestrator.conflict_engine.extractor.extract_all = mock_extract
        
        res = orchestrator.process(f"case_{sys_cfg}", query, [chunk1, chunk2])
        
        print(f"Action Selected: {res.selected_policy.action}")
        print(f"Final Answer Preview: {res.final_answer[:60]}...")
        print(f"Tokens: In={res.input_tokens}, Out={res.output_tokens}, Cost=${res.estimated_cost:.6f}")
        
        # Verify JSON serialization
        import dataclasses
        json_data = json.dumps(dataclasses.asdict(res), indent=2)
        print("Serialization: Success")
        if sys_cfg == "D":
            print(f"Additional Retrieval Triggered: {res.additional_retrieval_triggered}")

if __name__ == "__main__":
    run_integration()
