import numpy as np
from typing import List, Tuple, Dict, Any, Callable

try:
    from statsmodels.stats.contingency_tables import mcnemar
    from scipy.stats import wilcoxon, spearmanr
    STAT_LIBS_AVAILABLE = True
except ImportError:
    STAT_LIBS_AVAILABLE = False

class StatisticalTools:
    """
    Statistical testing infrastructure for ConflictLens evaluation.
    Prepared for use in Phase 4B.
    """
    
    @staticmethod
    def run_mcnemar_test(sys_a_binary: List[bool], sys_b_binary: List[bool]) -> Dict[str, Any]:
        """
        Runs McNemar's test for paired nominal data (e.g., A vs C Conflict Acknowledgment).
        Requires exact same sample size for both systems on paired inputs.
        """
        if not STAT_LIBS_AVAILABLE:
            return {"error": "statsmodels is required."}
            
        if len(sys_a_binary) != len(sys_b_binary):
            raise ValueError("Sample sizes must be identical for paired test.")
            
        # Contingency table
        # [[both true, a true b false],
        #  [a false b true, both false]]
        
        yy = sum(1 for a, b in zip(sys_a_binary, sys_b_binary) if a and b)
        yn = sum(1 for a, b in zip(sys_a_binary, sys_b_binary) if a and not b)
        ny = sum(1 for a, b in zip(sys_a_binary, sys_b_binary) if not a and b)
        nn = sum(1 for a, b in zip(sys_a_binary, sys_b_binary) if not a and not b)
        
        table = [[yy, yn], [ny, nn]]
        
        # exact=True for binomial distribution (better for small N)
        result = mcnemar(table, exact=True)
        
        return {
            "statistic": float(result.statistic),
            "p_value": float(result.pvalue),
            "table": table,
            "discordant_pairs": yn + ny,
            "warning": "Low statistical power" if (yn + ny) < 20 else None
        }

    @staticmethod
    def run_wilcoxon_signed_rank(sys_a_ordinal: List[int], sys_b_ordinal: List[int]) -> Dict[str, Any]:
        """
        Runs Wilcoxon signed-rank test for paired ordinal data (e.g., Faithfulness score 0-3).
        """
        if not STAT_LIBS_AVAILABLE:
            return {"error": "scipy is required."}
            
        if len(sys_a_ordinal) != len(sys_b_ordinal):
            raise ValueError("Sample sizes must be identical for paired test.")
            
        # wilcoxon expects differences to not be all zero
        diffs = [a - b for a, b in zip(sys_a_ordinal, sys_b_ordinal)]
        if all(d == 0 for d in diffs):
            return {"p_value": 1.0, "statistic": 0.0, "note": "All paired differences are zero."}
            
        res = wilcoxon(sys_a_ordinal, sys_b_ordinal, zero_method='wilcox')
        
        return {
            "statistic": float(res.statistic),
            "p_value": float(res.pvalue)
        }

    @staticmethod
    def bootstrap_ci_macro_f1(y_true: List[str], y_pred: List[str], labels: List[str], metric_fn: Callable, n_iterations: int = 1000, alpha: float = 0.05) -> Tuple[float, float]:
        """
        Bootstrap confidence interval for arbitrary metrics like Macro-F1.
        """
        if not STAT_LIBS_AVAILABLE:
            raise ImportError("scikit-learn is required.")
            
        n_size = len(y_true)
        scores = []
        
        for _ in range(n_iterations):
            # Sample with replacement
            indices = np.random.choice(n_size, size=n_size, replace=True)
            y_true_sample = [y_true[i] for i in indices]
            y_pred_sample = [y_pred[i] for i in indices]
            
            score = metric_fn(y_true_sample, y_pred_sample, labels=labels, average='macro', zero_division=0)
            scores.append(score)
            
        p = ((1.0 - alpha) / 2.0) * 100
        lower = np.percentile(scores, p)
        p = (alpha + ((1.0 - alpha) / 2.0)) * 100
        upper = np.percentile(scores, p)
        
        return float(lower), float(upper)
