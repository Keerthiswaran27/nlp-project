import math
import time
from typing import List, Optional, Tuple
from sentence_transformers import CrossEncoder

from conflictlens.schemas.engine import Fact, ConflictEdge

class BaseDetector:
    def detect(self, f1: Fact, f2: Fact) -> Optional[ConflictEdge]:
        raise NotImplementedError

class NumericalDetector(BaseDetector):
    def __init__(self, tolerance: float = 0.05):
        # 5% relative tolerance by default
        self.tolerance = tolerance
        
    def _parse_num(self, val: str) -> Optional[float]:
        if not val:
            return None
        # Remove % if present for parsing
        val = val.replace("%", "")
        try:
            return float(val)
        except ValueError:
            return None

    def detect(self, f1: Fact, f2: Fact) -> Optional[ConflictEdge]:
        v1 = self._parse_num(f1.normalized_value)
        v2 = self._parse_num(f2.normalized_value)
        
        if v1 is None or v2 is None:
            return None
            
        # Check units
        if f1.unit and f2.unit and f1.unit.lower() != f2.unit.lower():
            # If units differ but we don't have a converter, we can't reliably detect conflict
            # For this Phase, we require matching or absent units
            return None
            
        diff = abs(v1 - v2)
        denom = max(abs(v1), abs(v2))
        if denom == 0:
            rel_diff = diff
        else:
            rel_diff = diff / denom
            
        if rel_diff > self.tolerance:
            # Deterministic confidence based on magnitude of relative difference (capped at 1.0)
            confidence = min(rel_diff * 2, 1.0)
            return ConflictEdge(
                source_fact_id=f1.fact_id,
                target_fact_id=f2.fact_id,
                edge_type="CONTRADICTS",
                conflict_type="NUMERICAL",
                detection_score=confidence,
                detection_method="NumericalDetector",
                metadata={"diff": diff, "rel_diff": rel_diff}
            )
        return None

class TemporalDetector(BaseDetector):
    def detect(self, f1: Fact, f2: Fact) -> Optional[ConflictEdge]:
        if not f1.time or not f2.time:
            return None
            
        t1 = f1.time.strip().lower()
        t2 = f2.time.strip().lower()
        
        # If the facts have differing times, this explains the difference (not a contradiction)
        if t1 != t2:
            return ConflictEdge(
                source_fact_id=f1.fact_id,
                target_fact_id=f2.fact_id,
                edge_type="EXPLAINED_BY", # Or whatever graph edge we want, but for conflict it's essentially NO_CONFLICT
                conflict_type="NO_CONFLICT",
                detection_score=1.0,
                detection_method="TemporalDetector",
                metadata={"time1": t1, "time2": t2, "note": "Different timestamps"}
            )
        
        return None

class VersionDetector(BaseDetector):
    def detect(self, f1: Fact, f2: Fact) -> Optional[ConflictEdge]:
        if not f1.version or not f2.version:
            return None
            
        v1 = f1.version.strip().lower()
        v2 = f2.version.strip().lower()
        
        if v1 != v2:
            return ConflictEdge(
                source_fact_id=f1.fact_id,
                target_fact_id=f2.fact_id,
                edge_type="EXPLAINED_BY",
                conflict_type="NO_CONFLICT",
                detection_score=1.0,
                detection_method="VersionDetector",
                metadata={"version1": v1, "version2": v2, "note": "Different versions"}
            )
            
        return None

class AuthorityDetector(BaseDetector):
    def detect(self, f1: Fact, f2: Fact) -> Optional[ConflictEdge]:
        # Authority metadata check
        a1 = f1.metadata.get("authority")
        a2 = f2.metadata.get("authority")
        
        if not a1 or not a2:
            # If authority metadata is unavailable, return UNKNOWN explicitly.
            return ConflictEdge(
                source_fact_id=f1.fact_id,
                target_fact_id=f2.fact_id,
                edge_type="UNKNOWN",
                conflict_type="AUTHORITY",
                detection_score=0.0,
                detection_method="AuthorityDetector",
                metadata={"note": "Authority metadata unavailable for one or both facts"}
            )
            
        if a1 != a2:
            return ConflictEdge(
                source_fact_id=f1.fact_id,
                target_fact_id=f2.fact_id,
                edge_type="CONTRADICTS",
                conflict_type="AUTHORITY",
                detection_score=1.0,
                detection_method="AuthorityDetector",
                metadata={"authority1": a1, "authority2": a2}
            )
        return None

class SemanticDetector(BaseDetector):
    def __init__(self, threshold: float = 0.65, model_name: str = "cross-encoder/nli-deberta-v3-small"):
        self.threshold = threshold
        self.model_name = model_name
        self.stats = {"nli_calls": 0, "latency_ms": 0}
        
        # Load model lazily
        self._model = None
        
    def _get_model(self):
        if self._model is None:
            self._model = CrossEncoder(self.model_name)
        return self._model

    def detect(self, f1: Fact, f2: Fact) -> Optional[ConflictEdge]:
        start = time.time()
        
        # Combine the original text spans or normalized values to compare
        text1 = f1.value
        text2 = f2.value
        
        if not text1 or not text2:
            return None
            
        model = self._get_model()
        # DeBERTa-v3 NLI returns logits for [Contradiction, Entailment, Neutral]
        # We use softmax to get probabilities
        self.stats["nli_calls"] += 1
        
        # We need to compute prediction
        # For Deberta-v3 NLI: Label 0: Contradiction, Label 1: Entailment, Label 2: Neutral
        scores = model.predict([(text1, text2)])[0]
        
        # Apply softmax manually
        exp_scores = [math.exp(s) for s in scores]
        sum_exp = sum(exp_scores)
        probs = [s / sum_exp for s in exp_scores]
        
        prob_contradiction = probs[0]
        prob_entailment = probs[1]
        prob_neutral = probs[2]
        
        self.stats["latency_ms"] += (time.time() - start) * 1000
        
        if prob_contradiction > self.threshold:
            return ConflictEdge(
                source_fact_id=f1.fact_id,
                target_fact_id=f2.fact_id,
                edge_type="CONTRADICTS",
                conflict_type="SEMANTIC",
                detection_score=prob_contradiction,  # calibrated probability
                detection_method="SemanticDetector",
                metadata={
                    "model": self.model_name,
                    "prob_contradiction": prob_contradiction,
                    "prob_entailment": prob_entailment,
                    "prob_neutral": prob_neutral
                }
            )
        elif prob_entailment > self.threshold:
            return ConflictEdge(
                source_fact_id=f1.fact_id,
                target_fact_id=f2.fact_id,
                edge_type="SUPPORTS",
                conflict_type="NO_CONFLICT",
                detection_score=prob_entailment,
                detection_method="SemanticDetector",
                metadata={
                    "model": self.model_name,
                    "prob_contradiction": prob_contradiction,
                    "prob_entailment": prob_entailment,
                    "prob_neutral": prob_neutral
                }
            )
            
        return None

class ConflictDetectionEngine:
    def __init__(self):
        self.num_detector = NumericalDetector()
        self.temp_detector = TemporalDetector()
        self.ver_detector = VersionDetector()
        self.auth_detector = AuthorityDetector()
        # Mock semantic detector for speed during basic runs, can be swapped with real one
        self.sem_detector = SemanticDetector()
        self.stats = {"actual_comparisons": 0}
        
    def compare(self, f1: Fact, f2: Fact) -> List[ConflictEdge]:
        self.stats["actual_comparisons"] += 1
        
        edges = []
        
        # First check temporal/version. If they differ, it's not a real contradiction.
        t_edge = self.temp_detector.detect(f1, f2)
        if t_edge:
            return [t_edge]
            
        v_edge = self.ver_detector.detect(f1, f2)
        if v_edge:
            return [v_edge]
            
        # Try numerical
        n_edge = self.num_detector.detect(f1, f2)
        if n_edge:
            edges.append(n_edge)
            return edges  # Stop if structured numerical conflict is found
            
        # Try authority
        a_edge = self.auth_detector.detect(f1, f2)
        if a_edge and a_edge.edge_type != "UNKNOWN":
            edges.append(a_edge)
            return edges
            
        # Fallback to semantic NLI
        s_edge = self.sem_detector.detect(f1, f2)
        if s_edge:
            edges.append(s_edge)
            
        # If no explicit contradiction found, but authority was UNKNOWN, we might append it? 
        # For simplicity, we just return the edges found so far.
        if not edges and a_edge and a_edge.edge_type == "UNKNOWN":
            edges.append(a_edge)
            
        return edges
