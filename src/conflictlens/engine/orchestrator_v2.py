import time
from typing import List, Dict, Any, Optional

from conflictlens.schemas import RetrievedChunk
from conflictlens.engine.report_generator import ConflictIntelligenceEngine
from conflictlens.engine.policy import AdaptiveResponsePolicy
from conflictlens.engine.prompting import PromptBuilder
from conflictlens.engine.generation import GenerationLLMProvider
from conflictlens.schemas.experiment import ExperimentResultSchema, PolicyDecision

from conflictlens.engine.calibration import ThresholdCalibrator

class Phase3Orchestrator:
    def __init__(self, system_config: str = "D", tau_severity: float = None, tau_trust: float = None, retriever=None):
        """
        system_config:
            A: Standard RAG
            B: ConflictLens - No Adaptive Policy
            C: ConflictLens - Adaptive Policy, No Additional Retrieval
            D: ConflictLens - Full Adaptive Policy
        """
        self.system_config = system_config
        self.retriever = retriever
        
        calibrator = ThresholdCalibrator()
        loaded_thresholds = calibrator.load_configuration()
        
        final_sev = tau_severity if tau_severity is not None else loaded_thresholds["tau_severity"]
        final_trust = tau_trust if tau_trust is not None else loaded_thresholds["tau_trust"]
        
        self.conflict_engine = ConflictIntelligenceEngine()
        self.policy = AdaptiveResponsePolicy(tau_severity=final_sev, tau_trust=final_trust)
        self.prompt_builder = PromptBuilder()
        self.generator = GenerationLLMProvider()
        
    def _execute_additional_retrieval(self, query: str, initial_chunks: List[RetrievedChunk]) -> List[RetrievedChunk]:
        if self.retriever is not None:
            # Real retrieval path
            k = len(initial_chunks)
            # Retrieve K chunks with offset K
            new_chunks = self.retriever.retrieve(query, limit=k, offset=k)
            return new_chunks
            
        # Fallback experimental mock
        return [
            RetrievedChunk(chunk_id=f"extra_{i}", document_id="doc_extra", text=f"Additional evidence {i} for {query}", source="extra", retrieval_score=0.5, retrieval_rank=i+10)
            for i in range(len(initial_chunks))
        ]

    def process(self, case_id: str, query: str, initial_chunks: List[RetrievedChunk]) -> ExperimentResultSchema:
        start_time = time.time()
        
        result = ExperimentResultSchema(
            case_id=case_id,
            query=query,
            experiment_id=f"System_{self.system_config}",
            configuration_version="v1.0",
            initial_chunks=[c.model_dump() for c in initial_chunks],
            conflict_report={},
            selected_policy=PolicyDecision("NORMAL_ANSWER", {}, 0.0, 0.0, "NONE", "v1.0", []),
            additional_retrieval_triggered=False
        )

        # System A: Standard RAG (Bypasses ConflictLens entirely)
        if self.system_config == "A":
            prompt = self.prompt_builder.build_prompt(query, result.selected_policy, initial_chunks)
            answer, tokens = self.generator.generate(prompt)
            result.final_answer = answer
            result.final_evidence_chunks = [c.model_dump() for c in initial_chunks]
            result.input_tokens = tokens["input_tokens"]
            result.output_tokens = tokens["output_tokens"]
            result.total_tokens = tokens["input_tokens"] + tokens["output_tokens"]
            result.latency_ms = (time.time() - start_time) * 1000
            return result
            
        # Systems B, C, D use ConflictLens Phase 2
        report = self.conflict_engine.process(query, initial_chunks)
        result.conflict_report = report.model_dump()
        
        policy_decision = self.policy.evaluate(report, is_second_round=False)
        
        # System B: No Adaptive Policy (Always NORMAL_ANSWER, but uses Trust ranking if we sort chunks)
        if self.system_config == "B":
            policy_decision.action = "NORMAL_ANSWER"
            
        # System C: No Additional Retrieval (Force ABSTAIN if AR triggered)
        if self.system_config == "C" and policy_decision.action == "ADDITIONAL_RETRIEVAL":
            policy_decision.action = "ABSTAIN_OR_UNCERTAIN"
            
        result.selected_policy = policy_decision
        current_chunks = initial_chunks
        
        # System D: Full Adaptive Policy (Execute Additional Retrieval if triggered)
        if self.system_config == "D" and policy_decision.action == "ADDITIONAL_RETRIEVAL":
            result.additional_retrieval_triggered = True
            extra_chunks = self._execute_additional_retrieval(query, initial_chunks)
            result.second_round_chunks = [c.model_dump() for c in extra_chunks]
            
            # Merge and Re-run Phase 2
            merged_chunks = initial_chunks + extra_chunks
            report_v2 = self.conflict_engine.process(query, merged_chunks)
            
            # Re-evaluate Policy (second round)
            policy_decision_v2 = self.policy.evaluate(report_v2, is_second_round=True)
            result.selected_policy = policy_decision_v2
            result.conflict_report = report_v2.model_dump()
            current_chunks = merged_chunks
            
        result.final_evidence_chunks = [c.model_dump() for c in current_chunks]
        
        # Build prompt and generate
        prompt = self.prompt_builder.build_prompt(query, result.selected_policy, current_chunks, result.conflict_report)
        result.final_prompt_metadata = {"prompt_length": len(prompt), "action_used": result.selected_policy.action}
        
        answer, tokens = self.generator.generate(prompt)
        result.final_answer = answer
        
        # Token and Latency Tracking
        result.input_tokens = tokens["input_tokens"]
        result.output_tokens = tokens["output_tokens"]
        result.total_tokens = tokens["input_tokens"] + tokens["output_tokens"]
        
        # In a real scenario, we'd add extraction tokens from Phase 2.
        
        result.latency_ms = (time.time() - start_time) * 1000
        
        # Cost estimate (gpt-4o-mini is ~$0.15 / 1M input, $0.60 / 1M output)
        result.estimated_cost = (result.input_tokens * 0.15 / 1e6) + (result.output_tokens * 0.60 / 1e6)
        
        return result
