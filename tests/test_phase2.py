import pytest
from conflictlens.schemas import RetrievedChunk
from conflictlens.schemas.engine import Fact, ConflictEdge, ConflictGroup
from conflictlens.engine.extraction import FactExtractor
from conflictlens.engine.normalization import FactNormalizer
from conflictlens.engine.blocking import CanonicalBlocker
from conflictlens.engine.detectors import (
    NumericalDetector, TemporalDetector, VersionDetector, 
    AuthorityDetector, SemanticDetector, ConflictDetectionEngine
)
from conflictlens.engine.graph import ConflictGraph, DeterministicCorrelationClustering
from conflictlens.engine.analysis import SeverityEstimator, TrustEstimator, EvidenceRanker
from conflictlens.engine.report_generator import ConflictIntelligenceEngine

def _make_fact(f_id: str, ent: str, attr: str, val: str, time: str = None, version: str = None, norm_val: str = None, metadata: dict = None) -> Fact:
    return Fact(
        fact_id=f_id, chunk_id="c1", document_id="d1", source="test",
        entity=ent, attribute=attr, value=val, normalized_value=norm_val or val,
        time=time, version=version, provenance="prov",
        retrieval_score=1.0, retrieval_rank=1, metadata=metadata or {}
    )

def test_fact_extraction_and_provenance():
    extractor = FactExtractor()
    chunk = RetrievedChunk(
        chunk_id="c1", document_id="d1", text="Test text", source="test.txt",
        retrieval_score=0.9, retrieval_rank=1, metadata={"page": 1}
    )
    facts = extractor.extract(chunk)
    assert len(facts) > 0
    f = facts[0]
    assert f.chunk_id == "c1"
    assert f.document_id == "d1"
    assert f.source == "test.txt"
    assert f.retrieval_score == 0.9

def test_normalization():
    norm = FactNormalizer()
    f1 = _make_fact("1", "E", "A", "75 percent")
    f2 = _make_fact("2", "E", "A", "75%")
    f3 = _make_fact("3", "E", "A", " 75.0 ")
    
    assert norm.normalize(f1).normalized_value == "75.0%"
    assert norm.normalize(f2).normalized_value == "75.0%"
    assert norm.normalize(f3).normalized_value == "75"

def test_canonical_blocking():
    blocker = CanonicalBlocker()
    f1 = _make_fact("1", "Univ X", "tuition", "10k")
    f2 = _make_fact("2", "univ x ", " Tuition", "12k")
    f3 = _make_fact("3", "Univ X", "location", "NY")
    
    blocks = blocker.block_facts([f1, f2, f3])
    assert len(blocks) == 2
    assert len(blocks[("univ x", "tuition")]) == 2
    assert len(blocks[("univ x", "location")]) == 1

def test_numerical_conflict():
    det = NumericalDetector(tolerance=0.05)
    # Outside tolerance -> conflict
    f1 = _make_fact("1", "E", "A", "100", norm_val="100")
    f2 = _make_fact("2", "E", "A", "110", norm_val="110")
    edge = det.detect(f1, f2)
    assert edge is not None
    assert edge.conflict_type == "NUMERICAL"
    
    # Inside tolerance -> no conflict
    f3 = _make_fact("3", "E", "A", "102", norm_val="102")
    assert det.detect(f1, f3) is None

def test_temporal_conflict():
    det = TemporalDetector()
    f1 = _make_fact("1", "E", "A", "V1", time="2020")
    f2 = _make_fact("2", "E", "A", "V2", time="2021")
    edge = det.detect(f1, f2)
    # Explained by different times
    assert edge is not None
    assert edge.conflict_type == "NO_CONFLICT"

def test_version_conflict():
    det = VersionDetector()
    f1 = _make_fact("1", "E", "A", "V1", version="v1.0")
    f2 = _make_fact("2", "E", "A", "V2", version="v2.0")
    edge = det.detect(f1, f2)
    assert edge is not None
    assert edge.conflict_type == "NO_CONFLICT"

def test_authority_conflict():
    det = AuthorityDetector()
    f1 = _make_fact("1", "E", "A", "V1")
    f2 = _make_fact("2", "E", "A", "V2")
    edge = det.detect(f1, f2)
    assert edge is not None
    assert edge.edge_type == "UNKNOWN"
    assert edge.conflict_type == "AUTHORITY"
    
    f3 = _make_fact("3", "E", "A", "V1", metadata={"authority": "A1"})
    f4 = _make_fact("4", "E", "A", "V2", metadata={"authority": "A2"})
    edge2 = det.detect(f3, f4)
    assert edge2 is not None
    assert edge2.edge_type == "CONTRADICTS"

@pytest.mark.skip(reason="Requires NLI model weights")
def test_semantic_conflict():
    det = SemanticDetector()
    f1 = _make_fact("1", "Movie", "ending", "Protagonist dies")
    f2 = _make_fact("2", "Movie", "ending", "Protagonist survives")
    edge = det.detect(f1, f2)
    assert edge is not None
    assert edge.conflict_type == "SEMANTIC"

def test_non_transitive_clustering():
    clust = DeterministicCorrelationClustering()
    facts = {
        "A": _make_fact("A", "E", "A", "10"),
        "B": _make_fact("B", "E", "A", "20"),
        "C": _make_fact("C", "E", "A", "30")
    }
    # A contradicts B, B contradicts C. A does not contradict C.
    edges = [
        ConflictEdge(source_fact_id="A", target_fact_id="B", edge_type="CONTRADICTS", conflict_type="NUMERICAL", detection_score=0.9, detection_method="test"),
        ConflictEdge(source_fact_id="B", target_fact_id="C", edge_type="CONTRADICTS", conflict_type="NUMERICAL", detection_score=0.9, detection_method="test")
    ]
    groups = clust.group_conflicts(facts, edges)
    # Should not put all 3 in the same group because A and C do not contradict each other directly
    # and we want to isolate contradictions. Actually clustering will group B with its supports, 
    # but B contradicts A and C. So B should be isolated from A and C. 
    # A and C might be in the same group if they don't contradict.
    assert len(groups) >= 2

def test_severity_and_trust():
    sev = SeverityEstimator()
    group = ConflictGroup(group_id="g1", fact_ids=["A", "B"], primary_conflict_type="NUMERICAL", severity=0.0)
    edges = [ConflictEdge(source_fact_id="A", target_fact_id="B", edge_type="CONTRADICTS", conflict_type="NUMERICAL", detection_score=0.9, detection_method="test")]
    severity = sev.estimate(group, edges)
    assert 0 < severity < 1.0

    trust = TrustEstimator()
    facts = {
        "A": _make_fact("A", "E", "A", "V"),
        "B": _make_fact("B", "E", "A", "V2")
    }
    scores = trust.estimate_all(facts, edges)
    assert "A" in scores
    assert 0 < scores["A"] < 1.0

def test_end_to_end_phase2():
    engine = ConflictIntelligenceEngine()
    chunk1 = RetrievedChunk(chunk_id="c1", document_id="d1", text="The bridge is 100 meters long.", source="1.txt", retrieval_score=1.0, retrieval_rank=1)
    chunk2 = RetrievedChunk(chunk_id="c2", document_id="d2", text="The bridge is 150 meters long.", source="2.txt", retrieval_score=0.9, retrieval_rank=2)
    
    report = engine.process("How long is the bridge?", [chunk1, chunk2])
    assert report.total_retrieved_chunks == 2
    assert report.total_extracted_facts == 2
    assert isinstance(report.processing_statistics, dict)
