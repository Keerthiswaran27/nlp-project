import math
from typing import List, Dict, Tuple
from conflictlens.schemas.engine import Fact, ConflictEdge, ConflictGroup, EvidenceRanking

def sigmoid(x: float) -> float:
    return 1 / (1 + math.exp(-x))

class SeverityEstimator:
    """
    Interpretable severity model using fixed linear combination followed by sigmoid.
    """
    def __init__(self, weights: Dict[str, float] = None):
        self.weights = weights or {
            "disagreement_magnitude": 1.5,
            "evidence_asymmetry": 0.5,
            "number_of_conflicting_sources": 1.0
        }
        self.bias = -1.0
        
    def estimate(self, group: ConflictGroup, edges: List[ConflictEdge]) -> float:
        # Simplified severity features
        mag = 0.0
        num_sources = len(group.fact_ids)
        
        for e in edges:
            if e.source_fact_id in group.fact_ids or e.target_fact_id in group.fact_ids:
                if e.edge_type == "CONTRADICTS":
                    mag = max(mag, e.detection_score)
                    
        # Feature vector
        f_mag = mag
        f_sources = min(num_sources / 5.0, 1.0) # normalized
        
        logit = (
            self.weights["disagreement_magnitude"] * f_mag +
            self.weights["number_of_conflicting_sources"] * f_sources +
            self.bias
        )
        return sigmoid(logit)


class TrustEstimator:
    """
    Logistic regression based trust estimation.
    Output: P(fact is correct | features)
    """
    def __init__(self, coefficients: Dict[str, float] = None, intercept: float = 0.0):
        self.coef = coefficients or {
            "retrieval_score": 0.5,
            "source_rank": -0.2, # lower rank is better, so negative coef
            "corroboration": 1.0,
            "contradiction": -1.5
        }
        self.intercept = intercept
        
    def estimate_all(self, facts: Dict[str, Fact], edges: List[ConflictEdge]) -> Dict[str, float]:
        trust_scores = {}
        
        # Calculate graph-based features
        corrob_counts = {f_id: 0.0 for f_id in facts}
        contrad_counts = {f_id: 0.0 for f_id in facts}
        
        for e in edges:
            if e.edge_type == "SUPPORTS":
                corrob_counts[e.source_fact_id] += e.detection_score
                corrob_counts[e.target_fact_id] += e.detection_score
            elif e.edge_type == "CONTRADICTS":
                contrad_counts[e.source_fact_id] += e.detection_score
                contrad_counts[e.target_fact_id] += e.detection_score
                
        for f_id, fact in facts.items():
            f_ret = fact.retrieval_score
            f_rank = fact.retrieval_rank
            f_corrob = corrob_counts[f_id]
            f_contrad = contrad_counts[f_id]
            
            logit = (
                self.coef["retrieval_score"] * f_ret +
                self.coef["source_rank"] * f_rank +
                self.coef["corroboration"] * f_corrob +
                self.coef["contradiction"] * f_contrad +
                self.intercept
            )
            trust_scores[f_id] = sigmoid(logit)
            
        return trust_scores


class EvidenceRanker:
    """
    Interpretable evidence ranking component based on trust and features.
    """
    def rank(self, facts: Dict[str, Fact], trust_scores: Dict[str, float]) -> List[EvidenceRanking]:
        rankings = []
        for f_id, fact in facts.items():
            rankings.append({
                "fact_id": f_id,
                "trust_score": trust_scores[f_id],
                "features": {
                    "retrieval_rank": float(fact.retrieval_rank),
                    "retrieval_score": fact.retrieval_score
                }
            })
            
        # Sort primarily by trust_score descending
        rankings.sort(key=lambda x: x["trust_score"], reverse=True)
        
        final_rankings = []
        for i, r in enumerate(rankings):
            final_rankings.append(EvidenceRanking(
                fact_id=r["fact_id"],
                trust_score=r["trust_score"],
                rank=i + 1,
                features=r["features"]
            ))
            
        return final_rankings
