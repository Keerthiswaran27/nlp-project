import os
import json
import sys
import time
from typing import List, Dict, Any
from copy import deepcopy

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "src")))

from conflictlens.schemas.benchmark import BenchmarkCase, EvidenceChunk
from conflictlens.schemas import RetrievedChunk
from conflictlens.engine.orchestrator_v2 import Phase3Orchestrator
from conflictlens.schemas.experiment import ExperimentResultSchema

class MockRetriever:
    def __init__(self, mock_chunks: List[EvidenceChunk]):
        self.mock_chunks = []
        if mock_chunks:
            for i, c in enumerate(mock_chunks):
                self.mock_chunks.append(
                    RetrievedChunk(
                        chunk_id=c.chunk_id, 
                        document_id="mock_doc", 
                        text=c.text, 
                        source=c.source, 
                        metadata=c.metadata,
                        retrieval_score=0.9, 
                        retrieval_rank=i
                    )
                )
        
    def retrieve(self, query: str, limit: int = 5, offset: int = 0) -> List[RetrievedChunk]:
        return self.mock_chunks

def load_jsonl(path: str) -> List[BenchmarkCase]:
    cases = []
    if not os.path.exists(path):
        return cases
    with open(path, 'r', encoding='utf-8', errors='replace') as f:
        for line in f:
            if line.strip():
                cases.append(BenchmarkCase.model_validate_json(line))
    return cases

def run_system_on_case(case: BenchmarkCase, system_config: str) -> ExperimentResultSchema:
    # Build initial chunks, preserving benchmark trust metadata
    initial_chunks = []
    for i, c in enumerate(case.evidence_chunks):
        initial_chunks.append(
            RetrievedChunk(
                chunk_id=c.chunk_id,
                document_id="doc1",
                text=c.text,
                source=c.source,
                metadata=c.metadata,
                retrieval_score=0.95,
                retrieval_rank=i
            )
        )
    
    retriever = MockRetriever(case.mock_additional_chunks) if system_config == "D" else None
    
    orchestrator = Phase3Orchestrator(system_config=system_config, retriever=retriever)
    
    # Ground truth labels are NEVER passed into the orchestrator.
    result = orchestrator.process(case.case_id, case.query, initial_chunks)
    return result

def static_audit(track1_test: List[BenchmarkCase], track1_dev: List[BenchmarkCase], track3: List[BenchmarkCase]):
    print("=== STATIC DATA AUDIT ===")
    print(f"Track 1 Dev: {len(track1_dev)}")
    print(f"Track 1 Test: {len(track1_test)}")
    print(f"Track 3 Metamorphic: {len(track3)}")
    
    all_ids = set()
    dup_ids = set()
    for c in track1_dev + track1_test + track3:
        if c.case_id in all_ids:
            dup_ids.add(c.case_id)
        all_ids.add(c.case_id)
        
    if dup_ids:
        print(f"[!] DUP IDs found: {dup_ids}")
    else:
        print("[OK] All IDs are unique.")
        
    dev_ids = {c.case_id for c in track1_dev}
    test_ids = {c.case_id for c in track1_test}
    overlap = dev_ids.intersection(test_ids)
    if overlap:
        print(f"[!] DEV/TEST Overlap: {overlap}")
    else:
        print("[OK] Dev and Test are strictly separate.")

def dry_run():
    base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "data", "benchmark", "benchmark_v2"))
    test_path = os.path.join(base_dir, "track1_test.jsonl")
    dev_path = os.path.join(base_dir, "track1_dev.jsonl")
    track3_path = os.path.join(base_dir, "track3_metamorphic.jsonl")
    
    test_cases = load_jsonl(test_path)
    dev_cases = load_jsonl(dev_path)
    track3_cases = load_jsonl(track3_path)
    
    static_audit(test_cases, dev_cases, track3_cases)
    
    print("\n=== DRY RUN (3 cases) ===")
    
    # Select 3 specific cases for dry run
    # Let's pick 1 NO_CONFLICT, 1 HIGH sev PRESENT_CONFLICT, 1 ADDITIONAL_RETRIEVAL
    sample_cases = []
    
    nc = next((c for c in test_cases if c.expected_policy.value == "NORMAL_ANSWER" and c.conflict_exists == False), None)
    pc = next((c for c in test_cases if c.expected_policy.value == "PRESENT_CONFLICT"), None)
    ar = next((c for c in test_cases if c.expected_policy.value == "ADDITIONAL_RETRIEVAL"), None)
    
    if nc: sample_cases.append(nc)
    if pc: sample_cases.append(pc)
    if ar: sample_cases.append(ar)
    
    results = {}
    
    for case in sample_cases:
        results[case.case_id] = {}
        print(f"\nRunning case: {case.case_id} (Expected: {case.expected_policy.value})")
        init_trusts = [c.metadata.get('trust', 'MISSING') for c in case.evidence_chunks]
        print(f"  [Initial Evidence Trust]: {init_trusts}")
        if case.mock_additional_chunks:
            mock_trusts = [c.metadata.get('trust', 'MISSING') for c in case.mock_additional_chunks]
            print(f"  [Mock Evidence Trust]: {mock_trusts}")
            
        for sys_id in ["A", "B", "C", "D"]:
            orchestrator = Phase3Orchestrator(system_config=sys_id)
            if sys_id == "A":
                print(f"  [Loaded Thresholds] tau_severity={orchestrator.policy.tau_severity}, tau_trust={orchestrator.policy.tau_trust}")
            res = run_system_on_case(case, sys_id)
            results[case.case_id][sys_id] = __import__('dataclasses').asdict(res)
            
            if sys_id == "D":
                print(f"  System {sys_id} -> First-Round Policy: ADDITIONAL_RETRIEVAL (implied if triggered) or {res.selected_policy.action}")
                print(f"     [System D] AR Triggered: {res.additional_retrieval_triggered}")
                if res.additional_retrieval_triggered:
                    print(f"     [System D] Second round chunks: {len(res.second_round_chunks) if res.second_round_chunks else 0}")
                print(f"  System {sys_id} -> Final Policy: {res.selected_policy.action}")
            else:
                print(f"  System {sys_id} -> Output Policy: {res.selected_policy.action}")
                
            if sys_id == "B":
                print(f"     [Raw Detection] conflict_exists={res.conflict_report.get('conflict_detected', False)}")
                
    # Save dry run results to inspect
    out_dir = os.path.join(base_dir, "results", "dry_run")
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "dry_run_outputs.json"), "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)
        
    print(f"\nDry run complete. Raw outputs saved to {out_dir}/dry_run_outputs.json")

if __name__ == "__main__":
    dry_run()
