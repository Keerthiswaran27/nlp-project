import pytest
from conflictlens.schemas import RetrievedChunk
from conflictlens.engine.policy import AdaptiveResponsePolicy
from conflictlens.schemas.engine import ConflictReport, ConflictGroup, EvidenceRanking
from conflictlens.schemas.experiment import PolicyDecision
from conflictlens.engine.orchestrator_v2 import Phase3Orchestrator

def _make_report(groups, ranks):
    return ConflictReport(
        query="test",
        total_retrieved_chunks=2,
        total_extracted_facts=2,
        number_of_blocks=1,
        conflict_detected=True,
        conflict_count=len(groups),
        conflict_groups=groups,
        facts={},
        edges=[],
        ranked_evidence=ranks,
        processing_statistics={}
    )

def test_policy_normal_answer():
    policy = AdaptiveResponsePolicy(tau_severity=0.5, tau_trust=0.5)
    report = _make_report(
        groups=[ConflictGroup(group_id="g1", fact_ids=["f1", "f2"], primary_conflict_type="NUMERICAL", severity=0.3)],
        ranks=[
            EvidenceRanking(fact_id="f1", trust_score=0.9, rank=1, features={}),
            EvidenceRanking(fact_id="f2", trust_score=0.8, rank=2, features={})
        ]
    )
    decision = policy.evaluate(report)
    assert decision.action == "NORMAL_ANSWER"
    
def test_policy_present_conflict():
    policy = AdaptiveResponsePolicy(tau_severity=0.5, tau_trust=0.5)
    report = _make_report(
        groups=[ConflictGroup(group_id="g1", fact_ids=["f1", "f2"], primary_conflict_type="SEMANTIC", severity=0.8)],
        ranks=[
            EvidenceRanking(fact_id="f1", trust_score=0.9, rank=1, features={}),
            EvidenceRanking(fact_id="f2", trust_score=0.9, rank=2, features={})
        ]
    )
    decision = policy.evaluate(report)
    assert decision.action == "PRESENT_CONFLICT"

def test_policy_additional_retrieval():
    policy = AdaptiveResponsePolicy(tau_severity=0.5, tau_trust=0.5)
    report = _make_report(
        groups=[ConflictGroup(group_id="g1", fact_ids=["f1", "f2"], primary_conflict_type="SEMANTIC", severity=0.8)],
        ranks=[
            EvidenceRanking(fact_id="f1", trust_score=0.4, rank=1, features={}),
            EvidenceRanking(fact_id="f2", trust_score=0.3, rank=2, features={})
        ]
    )
    decision = policy.evaluate(report)
    assert decision.action == "ADDITIONAL_RETRIEVAL"

def test_policy_abstain_second_round():
    policy = AdaptiveResponsePolicy(tau_severity=0.5, tau_trust=0.5)
    report = _make_report(
        groups=[ConflictGroup(group_id="g1", fact_ids=["f1", "f2"], primary_conflict_type="SEMANTIC", severity=0.8)],
        ranks=[
            EvidenceRanking(fact_id="f1", trust_score=0.4, rank=1, features={})
        ]
    )
    decision = policy.evaluate(report, is_second_round=True)
    assert decision.action == "ABSTAIN_OR_UNCERTAIN"

def test_orchestrator_system_a():
    orchestrator = Phase3Orchestrator(system_config="A")
    chunks = [RetrievedChunk(chunk_id="c1", document_id="d1", text="text", source="s", retrieval_score=1.0, retrieval_rank=1)]
    result = orchestrator.process("case_1", "test query", chunks)
    assert not result.conflict_report
    assert result.selected_policy.action == "NORMAL_ANSWER"

def test_orchestrator_system_c_fallback():
    orchestrator = Phase3Orchestrator(system_config="C")
    orchestrator.policy.evaluate = lambda r, is_second_round=False: PolicyDecision("ADDITIONAL_RETRIEVAL", {}, 0.8, 0.2, "SEMANTIC", "v1.0", [])
    chunks = [RetrievedChunk(chunk_id="c1", document_id="d1", text="text", source="s", retrieval_score=1.0, retrieval_rank=1)]
    result = orchestrator.process("case_1", "test query", chunks)
    assert result.selected_policy.action == "ABSTAIN_OR_UNCERTAIN"
    assert result.additional_retrieval_triggered is False
