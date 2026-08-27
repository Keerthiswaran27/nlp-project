import math
import scipy.stats as stats
import json

def calculate_mcnemar_power(n, p01, p10, alpha=0.05):
    """
    Approximation for McNemar's test power.
    p01: proportion of discordant pairs favoring model 1 over model 2
    p10: proportion of discordant pairs favoring model 2 over model 1
    """
    p_disc = p01 + p10
    if p_disc == 0:
        return 0.0
    
    # Expected discordant pairs
    expected_discordant = n * p_disc
    
    # Effect size (difference in proportions of discordant pairs)
    diff = abs(p01 - p10) / p_disc
    
    # Normal approximation
    z_alpha = stats.norm.ppf(1 - alpha / 2)
    
    # Power calculation (asymptotic)
    z_power = (diff * math.sqrt(expected_discordant) - z_alpha)
    power = stats.norm.cdf(z_power)
    
    return power

def required_sample_size_mcnemar(p01, p10, target_power=0.8, alpha=0.05):
    """
    Find minimum sample size for McNemar's test.
    """
    for n in range(10, 1000, 5):
        power = calculate_mcnemar_power(n, p01, p10, alpha)
        if power >= target_power:
            return n, power
    return 1000, calculate_mcnemar_power(1000, p01, p10, alpha)

if __name__ == "__main__":
    print("========================================")
    print("ConflictLens Formal Power Analysis Tool")
    print("========================================")
    print("Status: PLANNING (Pilot Version)")
    
    # Example assumptions for Standard RAG vs ConflictLens (Binary Outcome: Factual Correctness)
    alpha = 0.05
    target_power = 0.80
    
    # Assume 25% of cases are discordant.
    # We expect ConflictLens to fix 20% of errors (p01=0.20) while only breaking 5% of cases (p10=0.05).
    p01_expected = 0.20
    p10_expected = 0.05
    
    n, power = required_sample_size_mcnemar(p01_expected, p10_expected, target_power, alpha)
    
    print(f"\nAssumptions:")
    print(f"  - Statistical Test: McNemar's Test (Paired binary outcomes)")
    print(f"  - Alpha: {alpha}")
    print(f"  - Target Power: {target_power}")
    print(f"  - Expected p01 (Model 2 corrects Model 1): {p01_expected}")
    print(f"  - Expected p10 (Model 1 corrects Model 2): {p10_expected}")
    print(f"\nResults:")
    print(f"  - Required Sample Size (N): {n}")
    print(f"  - Achieved Power: {power:.3f}")
    
    # Checking against proposed benchmark size
    proposed_n = 300 # Held-out test
    proposed_power = calculate_mcnemar_power(proposed_n, p01_expected, p10_expected, alpha)
    print(f"\nValidation:")
    print(f"  - Proposed N={proposed_n} yields Power={proposed_power:.3f}")
    if proposed_power >= target_power:
        print("  - Conclusion: 300 test cases is ADEQUATELY POWERED for these assumptions.")
    else:
        print("  - Conclusion: 300 test cases is UNDERPOWERED. Increase benchmark size.")
