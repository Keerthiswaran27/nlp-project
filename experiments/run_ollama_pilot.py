import os
import json
import sys
import time
import requests
from collections import defaultdict
from typing import List, Tuple, Dict, Any

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "src")))

from conflictlens.schemas.benchmark import BenchmarkCase, EvidenceChunk
from conflictlens.schemas import RetrievedChunk
from conflictlens.engine.orchestrator_v2 import Phase3Orchestrator

class OllamaGenerator:
    def __init__(self, model_name: str = "qwen2.5:7b"):
        self.model_name = model_name
        
    def generate(self, prompt: str) -> Tuple[str, Dict[str, Any]]:
        url = "http://localhost:11434/api/generate"
        payload = {
            "model": self.model_name,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": 0.0
            }
        }
        
        try:
            response = requests.post(url, json=payload, timeout=60)
            response.raise_for_status()
            data = response.json()
            answer = data.get("response", "")
            
            # Ollama provides eval_count which is roughly output tokens
            # prompt_eval_count which is input tokens
            input_tokens = data.get("prompt_eval_count", 0)
            output_tokens = data.get("eval_count", 0)
            
            return answer, {"input_tokens": input_tokens, "output_tokens": output_tokens}
        except Exception as e:
            print(f"OLLAMA ERROR: {e}")
            raise RuntimeError(f"Ollama connection failed: {e}")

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

def load_cases(limit=20):
    base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "data", "benchmark", "benchmark_v2"))
    test_path = os.path.join(base_dir, "track1_test.jsonl")
    real_base = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "data", "benchmark", "real_pilot"))
    real_path = os.path.join(real_base, "track2_real_pilot.jsonl")
    
    cases = []
    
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
                    
    if os.path.exists(real_path):
        with open(real_path, 'r', encoding='utf-8', errors='replace') as f:
            real_count = 0
            for line in f:
                if not line.strip(): continue
                if real_count >= 2: break
                c = BenchmarkCase.model_validate_json(line)
                cases.append(c)
                real_count += 1
                
    return cases[:limit]

def run_all_cases(cases: List[BenchmarkCase], model_name: str):
    print(f"Running 20-case pilot with Ollama ({model_name})...")
    
    out_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "docs", "ollama_generation_pilot_results.md"))
    
    with open(out_path, "w", encoding="utf-8") as f:
        f.write("# Ollama Generation Pilot Results\n\n")
        f.write(f"**Model:** {model_name}\n")
        f.write("**Methodology:** N=20 methodology validation pilot.\n\n")
        
        # Detection metrics tracking
        detection_results = []
        
        f.write("## Detailed Paired Results\n\n")
        
        for case in cases:
            print(f"Processing {case.case_id}...")
            
            initial_chunks = []
            for i, c in enumerate(case.evidence_chunks):
                initial_chunks.append(
                    RetrievedChunk(
                        chunk_id=c.chunk_id, document_id="doc1", text=c.text, source=c.source, 
                        metadata=c.metadata, retrieval_score=0.95, retrieval_rank=i
                    )
                )
                
            # SYSTEM A
            orch_a = Phase3Orchestrator(system_config="A")
            orch_a.generator = OllamaGenerator(model_name=model_name)
            
            prompt_a = ""
            original_gen_a = orch_a.generator.generate
            def capture_gen_a(p):
                nonlocal prompt_a
                prompt_a = p
                return original_gen_a(p)
            orch_a.generator.generate = capture_gen_a
            
            res_a = orch_a.process(case.case_id, case.query, initial_chunks)
            
            # SYSTEM D
            retriever_d = MockRetriever(case.mock_additional_chunks)
            orch_d = Phase3Orchestrator(system_config="D", retriever=retriever_d)
            orch_d.generator = OllamaGenerator(model_name=model_name)
            
            prompt_d = ""
            original_gen_d = orch_d.generator.generate
            def capture_gen_d(p):
                nonlocal prompt_d
                prompt_d = p
                return original_gen_d(p)
            orch_d.generator.generate = capture_gen_d
            
            res_d = orch_d.process(case.case_id, case.query, initial_chunks)
            
            # Detection logic
            gt_exists = case.conflict_exists
            if isinstance(res_d.conflict_report, dict):
                pred_exists = res_d.conflict_report.get('conflict_detected', False)
                pred_type = res_d.conflict_report.get('conflict_type', 'NONE')
            else:
                pred_exists = getattr(res_d.conflict_report, 'conflict_detected', False)
                pred_type = getattr(res_d.conflict_report, 'conflict_type', 'NONE')
                
            detection_results.append({
                "gt_exists": gt_exists,
                "pred_exists": pred_exists
            })
            
            policy = res_d.selected_policy.action if hasattr(res_d.selected_policy, 'action') else res_d.selected_policy
            if hasattr(policy, 'value'): policy = policy.value
            
            # Write Case Details
            f.write(f"### Case ID: {case.case_id}\n")
            f.write(f"**Query:** {case.query}\n\n")
            f.write("**Initial Evidence:**\n")
            for c in initial_chunks:
                f.write(f"- [{c.source}] {c.text}\n")
            f.write("\n")
            
            f.write(f"**ConflictLens Detection:** {pred_exists} (Type: {pred_type})\n")
            f.write(f"**ConflictLens Policy:** {policy}\n\n")
            
            f.write("#### System A (Standard RAG)\n")
            f.write(f"**Prompt Snippet:**\n```text\n{prompt_a[:300]}...\n```\n")
            f.write(f"**Final Answer:**\n> {res_a.final_answer.replace(chr(10), chr(10) + '> ')}\n\n")
            
            f.write("#### System D (Full ConflictLens)\n")
            f.write(f"**Prompt Snippet:**\n```text\n{prompt_d[:300]}...\n```\n")
            f.write(f"**Final Answer:**\n> {res_d.final_answer.replace(chr(10), chr(10) + '> ')}\n\n")
            
            f.write("#### Human Evaluation Sheet (1-5 Scale)\n")
            f.write("| System | Conflict Acknowledgment | Evidence Faithfulness | Contradiction Handling | Appropriate Uncertainty | Overall Quality |\n")
            f.write("|---|---|---|---|---|---|\n")
            f.write("| **A** | [ ] | [ ] | [ ] | [ ] | [ ] |\n")
            f.write("| **D** | [ ] | [ ] | [ ] | [ ] | [ ] |\n\n")
            f.write("---\n\n")
            
        # Detection metrics
        tp = sum(1 for r in detection_results if r['gt_exists'] and r['pred_exists'])
        fp = sum(1 for r in detection_results if not r['gt_exists'] and r['pred_exists'])
        fn = sum(1 for r in detection_results if r['gt_exists'] and not r['pred_exists'])
        
        precision = tp / (tp + fp) if (tp + fp) > 0 else 0.0
        recall = tp / (tp + fn) if (tp + fn) > 0 else 0.0
        f1 = 2 * (precision * recall) / (precision + recall) if (precision + recall) > 0 else 0.0
        
        f.write("## Detection Metrics (Phase 1/2)\n")
        f.write(f"- **Precision:** {precision:.3f} ({tp} TP, {fp} FP)\n")
        f.write(f"- **Recall:** {recall:.3f} ({tp} TP, {fn} FN)\n")
        f.write(f"- **F1 Score:** {f1:.3f}\n")
        
if __name__ == "__main__":
    cases = load_cases(20)
    if cases:
        run_all_cases(cases, "qwen2.5:7b")
    else:
        print("No cases found.")
