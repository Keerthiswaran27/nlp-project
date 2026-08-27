import time
from typing import List, Dict

from conflictlens.schemas import RetrievedChunk
from conflictlens.schemas.engine import ConflictReport
from conflictlens.engine.extraction import FactExtractor
from conflictlens.engine.normalization import FactNormalizer
from conflictlens.engine.blocking import CanonicalBlocker
from conflictlens.engine.detectors import ConflictDetectionEngine
from conflictlens.engine.graph import ConflictGraph, DeterministicCorrelationClustering
from conflictlens.engine.analysis import SeverityEstimator, TrustEstimator, EvidenceRanker

class ConflictIntelligenceEngine:
    """
    Main orchestrator for Phase 2: ConflictLens Intelligence Engine.
    """
    def __init__(self):
        self.extractor = FactExtractor()
        self.normalizer = FactNormalizer()
        self.blocker = CanonicalBlocker()
        self.detectors = ConflictDetectionEngine()
        self.clustering = DeterministicCorrelationClustering()
        self.severity_estimator = SeverityEstimator()
        self.trust_estimator = TrustEstimator()
        self.ranker = EvidenceRanker()
        
    def _determine_hypothesized_cause(self, group, edges) -> str:
        # Simple decision table for hypothesized cause
        if group.primary_conflict_type == "TEMPORAL":
            return "TEMPORAL_CHANGE"
        elif group.primary_conflict_type == "VERSION":
            return "VERSION_CHANGE"
        elif group.primary_conflict_type == "AUTHORITY":
            return "SOURCE_AUTHORITY_DIFFERENCE"
        return "UNKNOWN"
        
    def process(self, query: str, retrieved_chunks: List[RetrievedChunk]) -> ConflictReport:
        start_time = time.time()
        
        # 1. Fact Extraction
        facts = self.extractor.extract_all(retrieved_chunks)
        
        # 2. Fact Normalization
        facts = self.normalizer.normalize_all(facts)
        fact_dict = {f.fact_id: f for f in facts}
        
        # 3. Canonical Blocking
        blocks = self.blocker.block_facts(facts)
        
        # 4. Conflict Detection & Graph Construction
        graph = ConflictGraph()
        for f in facts:
            graph.add_fact(f)
            
        for key, block_facts in blocks.items():
            n = len(block_facts)
            for i in range(n):
                for j in range(i + 1, n):
                    edges = self.detectors.compare(block_facts[i], block_facts[j])
                    for e in edges:
                        graph.add_edge(e)
                        
        all_edges = graph.get_edges()
        
        # 5. Conflict Grouping
        groups = self.clustering.group_conflicts(fact_dict, all_edges)
        
        # 6. Severity Estimation & Cause labeling
        for g in groups:
            g.severity = self.severity_estimator.estimate(g, all_edges)
            g.hypothesized_cause = self._determine_hypothesized_cause(g, all_edges)
            
        # 7. Trust Estimation
        trust_scores = self.trust_estimator.estimate_all(fact_dict, all_edges)
        
        # 8. Evidence Ranking
        ranked_evidence = self.ranker.rank(fact_dict, trust_scores)
        
        # 9. Complexity Instrumentation & Final Report
        processing_stats = {
            "latency_ms": (time.time() - start_time) * 1000,
            "extractor_stats": self.extractor.stats,
            "blocker_stats": self.blocker.stats,
            "detector_stats": self.detectors.stats
        }
        
        report = ConflictReport(
            query=query,
            total_retrieved_chunks=len(retrieved_chunks),
            total_extracted_facts=len(facts),
            number_of_blocks=self.blocker.stats["number_of_blocks"],
            conflict_detected=len(groups) > 0,
            conflict_count=len(groups),
            conflict_groups=groups,
            facts=fact_dict,
            edges=all_edges,
            ranked_evidence=ranked_evidence,
            processing_statistics=processing_stats
        )
        
        return report
