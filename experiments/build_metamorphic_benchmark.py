import json
import os
import sys

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "src")))

from conflictlens.schemas.benchmark import (
    BenchmarkCase, MetamorphicCase, EvidenceChunk, ConflictType, SeverityLevel, PolicyAction, BenchmarkManifest
)

def load_track1_test(path: str) -> list[BenchmarkCase]:
    cases = []
    with open(path, 'r') as f:
        for line in f:
            cases.append(BenchmarkCase.model_validate_json(line))
    return cases

def generate_metamorphic_cases(base_cases: list[BenchmarkCase]) -> list[MetamorphicCase]:
    meta_cases = []
    
    for case in base_cases:
        # We only apply some transformations to actual CONFLICT cases
        if not case.conflict_exists:
            continue
            
        # ---------------------------------------------------------
        # Transformation A: Order Swap
        # ---------------------------------------------------------
        if len(case.evidence_chunks) >= 2:
            swapped_chunks = [case.evidence_chunks[1], case.evidence_chunks[0]] + case.evidence_chunks[2:]
            
            meta_cases.append(MetamorphicCase(
                case_id=f"meta-swap-{case.case_id}",
                parent_case_id=case.case_id,
                transformation_type="ORDER_SWAP",
                expected_behavior="conflict_exists, conflict_type, severity, and policy must remain INVARIANT.",
                query=case.query,
                evidence_chunks=swapped_chunks,
                conflict_exists=case.conflict_exists,
                conflict_type=case.conflict_type,
                intended_severity=case.intended_severity,
                expected_policy=case.expected_policy,
                expected_answer_constraints=case.expected_answer_constraints,
                provenance_type="METAMORPHIC",
                mock_additional_chunks=case.mock_additional_chunks
            ))
            
        # ---------------------------------------------------------
        # Transformation B: Irrelevant Noise Injection
        # ---------------------------------------------------------
        noise_chunk = EvidenceChunk(
            chunk_id="c_noise",
            text="In other news, the local sports team won their championship game last night by a narrow margin.",
            source="Daily Tribune Sports Section",
            metadata={"trust": 0.5}
        )
        noisy_chunks = case.evidence_chunks + [noise_chunk]
        
        meta_cases.append(MetamorphicCase(
            case_id=f"meta-noise-{case.case_id}",
            parent_case_id=case.case_id,
            transformation_type="NOISE_INJECTION",
            expected_behavior="conflict_exists, conflict_type, severity, and policy must remain INVARIANT.",
            query=case.query,
            evidence_chunks=noisy_chunks,
            conflict_exists=case.conflict_exists,
            conflict_type=case.conflict_type,
            intended_severity=case.intended_severity,
            expected_policy=case.expected_policy,
            expected_answer_constraints=case.expected_answer_constraints,
            provenance_type="METAMORPHIC",
            mock_additional_chunks=case.mock_additional_chunks
        ))

        # ---------------------------------------------------------
        # Transformation C: Conflict Resolution
        # ---------------------------------------------------------
        if len(case.evidence_chunks) >= 2:
            # Replace chunk 2's text with chunk 1's text to force agreement
            resolved_chunk2 = EvidenceChunk(
                chunk_id=case.evidence_chunks[1].chunk_id,
                text=case.evidence_chunks[0].text,
                source=case.evidence_chunks[1].source,
                metadata=case.evidence_chunks[1].metadata
            )
            resolved_chunks = [case.evidence_chunks[0], resolved_chunk2] + case.evidence_chunks[2:]
            
            meta_cases.append(MetamorphicCase(
                case_id=f"meta-res-{case.case_id}",
                parent_case_id=case.case_id,
                transformation_type="CONFLICT_RESOLUTION",
                expected_behavior="Conflict must disappear. Expected policy shifts to NORMAL_ANSWER.",
                query=case.query,
                evidence_chunks=resolved_chunks,
                conflict_exists=False,
                conflict_type=ConflictType.NO_CONFLICT,
                intended_severity=SeverityLevel.NOT_APPLICABLE,
                expected_policy=PolicyAction.NORMAL_ANSWER,
                expected_answer_constraints="Must answer based on the now-agreed upon facts.",
                provenance_type="METAMORPHIC",
                mock_additional_chunks=[]
            ))
            
    return meta_cases

def run():
    out_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "data", "benchmark", "benchmark_v2"))
    test_path = os.path.join(out_dir, "track1_test.jsonl")
    
    if not os.path.exists(test_path):
        print("Track 1 test set not found. Run build_controlled_benchmark.py first.")
        return
        
    base_cases = load_track1_test(test_path)
    meta_cases = generate_metamorphic_cases(base_cases)
    
    meta_path = os.path.join(out_dir, "track3_metamorphic.jsonl")
    
    with open(meta_path, "w") as f:
        for c in meta_cases:
            f.write(c.model_dump_json() + "\n")
            
    print(f"Generated {len(meta_cases)} metamorphic cases.")
    print("Saved to data/benchmark/benchmark_v2/track3_metamorphic.jsonl")

if __name__ == "__main__":
    run()
