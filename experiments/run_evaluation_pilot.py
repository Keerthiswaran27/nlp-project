import os
import json
import sys
from collections import defaultdict
from typing import List

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "src")))

from conflictlens.schemas.benchmark import BenchmarkCase, EvidenceChunk
from conflictlens.schemas import RetrievedChunk
from conflictlens.engine.orchestrator_v2 import Phase3Orchestrator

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

def load_cases():
    base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "data", "benchmark", "benchmark_v2"))
    test_path = os.path.join(base_dir, "track1_test.jsonl")
    
    real_base = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "data", "benchmark", "real_pilot"))
    real_path = os.path.join(real_base, "track2_real_pilot.jsonl")
    
    cases = []
    
    # 1. Select 3 of each conflict type from Track 1 Test
    type_counts = defaultdict(int)
    if os.path.exists(test_path):
        with open(test_path, 'r', encoding='utf-8', errors='replace') as f:
            for line in f:
                if not line.strip(): continue
                c = BenchmarkCase.model_validate_json(line)
                ctype = c.conflict_type
                if type_counts[ctype] < 3:
                    cases.append(c)
                    type_counts[ctype] += 1
                    
    # 2. Select 2 from Track 2 Real Pilot
    if os.path.exists(real_path):
        with open(real_path, 'r', encoding='utf-8', errors='replace') as f:
            real_count = 0
            for line in f:
                if not line.strip(): continue
                if real_count >= 2: break
                c = BenchmarkCase.model_validate_json(line)
                cases.append(c)
                real_count += 1
                
    return cases

def run():
    cases = load_cases()
    print(f"Selected {len(cases)} cases for evaluation pilot.")
    
    detection_results = []
    paired_outputs = []
    
    for case in cases:
        # Build pristine identical evidence chunks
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
            
        # Run System A (Standard RAG)
        orch_a = Phase3Orchestrator(system_config="A")
        res_a = orch_a.process(case.case_id, case.query, initial_chunks)
        
        # Run System D (Full ConflictLens)
        retriever_d = MockRetriever(case.mock_additional_chunks)
        orch_d = Phase3Orchestrator(system_config="D", retriever=retriever_d)
        res_d = orch_d.process(case.case_id, case.query, initial_chunks)
        
        # Extract detection info
        gt_exists = case.conflict_exists
        gt_type = case.conflict_type
        
        # dict vs object check due to model_dump behavior
        if isinstance(res_d.conflict_report, dict):
            pred_exists = res_d.conflict_report.get('conflict_detected', False)
            pred_type = res_d.conflict_report.get('conflict_type', 'NONE')
        else:
            pred_exists = getattr(res_d.conflict_report, 'conflict_detected', False)
            pred_type = getattr(res_d.conflict_report, 'conflict_type', 'NONE')
            
        # Fix typing mismatches from Enums
        if hasattr(gt_type, 'value'): gt_type = gt_type.value
        if hasattr(pred_type, 'value'): pred_type = pred_type.value
        
        detection_results.append({
            "gt_exists": gt_exists,
            "gt_type": gt_type,
            "pred_exists": pred_exists,
            "pred_type": pred_type
        })
        
        paired_outputs.append({
            "case_id": case.case_id,
            "query": case.query,
            "gt_exists": gt_exists,
            "gt_type": gt_type,
            "sys_a_answer": res_a.final_answer,
            "sys_d_answer": res_d.final_answer,
            "sys_d_policy": res_d.selected_policy.action if hasattr(res_d.selected_policy, 'action') else res_d.selected_policy
        })
        
    # Compute Metrics
    tp = sum(1 for r in detection_results if r['gt_exists'] and r['pred_exists'])
    fp = sum(1 for r in detection_results if not r['gt_exists'] and r['pred_exists'])
    fn = sum(1 for r in detection_results if r['gt_exists'] and not r['pred_exists'])
    tn = sum(1 for r in detection_results if not r['gt_exists'] and not r['pred_exists'])
    
    precision = tp / (tp + fp) if (tp + fp) > 0 else 0.0
    recall = tp / (tp + fn) if (tp + fn) > 0 else 0.0
    f1 = 2 * (precision * recall) / (precision + recall) if (precision + recall) > 0 else 0.0
    
    # Write Results
    out_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "docs", "evaluation_pilot_results.md"))
    with open(out_path, "w", encoding="utf-8") as f:
        f.write("# Evaluation Pilot Results\n\n")
        f.write("**Note:** This is a methodology/infrastructure validation pilot. Generation was mocked due to lack of API key.\n\n")
        
        f.write("## 1. Automatic Detection Metrics (System D Phase 1/2)\n")
        f.write(f"- **Precision:** {precision:.3f} ({tp} TP, {fp} FP)\n")
        f.write(f"- **Recall:** {recall:.3f} ({tp} TP, {fn} FN)\n")
        f.write(f"- **F1 Score:** {f1:.3f}\n\n")
        
        f.write("## 2. Paired Outputs (For Human Evaluation)\n")
        f.write("Evaluate each case for: Conflict acknowledgment, Correct representation of conflicting evidence, Faithfulness to supplied evidence, Appropriate uncertainty, Overall answer quality.\n\n")
        
        f.write("| Case ID | GT Conflict / Type | System A (Standard RAG) | System D (ConflictLens) | Policy Used |\n")
        f.write("|---|---|---|---|---|\n")
        for out in paired_outputs:
            sys_a = out['sys_a_answer'].replace("\n", " ")[:150] + "..." if out['sys_a_answer'] else "EMPTY"
            sys_d = out['sys_d_answer'].replace("\n", " ")[:150] + "..." if out['sys_d_answer'] else "EMPTY"
            if hasattr(out['sys_d_policy'], 'value'):
                pol = out['sys_d_policy'].value
            else:
                pol = str(out['sys_d_policy'])
            f.write(f"| {out['case_id']} | {out['gt_exists']} / {out['gt_type']} | {sys_a} | {sys_d} | {pol} |\n")

if __name__ == "__main__":
    run()
