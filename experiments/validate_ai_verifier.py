"""
AI Verification Protocol for ConflictLens REAL Benchmark Expansion.
Uses deterministic evidence-grounded NLP heuristics as a proxy for an
LLM verifier (since API keys are not provided in this environment).
"""
import json
import re
from collections import Counter

class AIVerifier:
    def __init__(self):
        self.stop_words = {'the','a','an','is','are','was','were','be','been','being',
                           'have','has','had','do','does','did','will','would','could',
                           'should','may','might','of','in','on','at','to','for','with',
                           'by','from','and','or','but','not','this','that','it','its'}

    def extract_numbers(self, text):
        raw = re.findall(r'\b(\d{1,3}(?:,\d{3})*(?:\.\d+)?|\d+\.\d+|\d+)\b', text)
        return {float(r.replace(',', '')) for r in raw}

    def extract_years(self, text):
        return set(re.findall(r'\b(19[5-9]\d|20[0-3]\d)\b', text))

    def get_tokens(self, text):
        toks = re.findall(r'\b[a-z]{3,}\b', text.lower())
        return {t for t in toks if t not in self.stop_words}

    def jaccard(self, text_a, text_b):
        a = self.get_tokens(text_a)
        b = self.get_tokens(text_b)
        if not a or not b: return 0.0
        return len(a & b) / len(a | b)

    def verify(self, query, ev_a, ev_b, urls):
        wc_a = len(ev_a.split())
        wc_b = len(ev_b.split())
        
        # 1. Evidence Sufficient
        if wc_a < 10 or wc_b < 10:
            return {"conflict_exists": "UNCERTAIN", "reason": "Insufficient evidence length", "confidence": "HIGH"}
            
        # 2. Source Independence
        domains = set()
        for u in (urls or []):
            m = re.search(r'https?://(?:www\.)?([^/]+)', str(u))
            if m: domains.add(m.group(1))
        source_independent = len(domains) >= 2
        
        # 3. Same entity?
        overlap = self.jaccard(ev_a, ev_b)
        if overlap < 0.05:
            return {"conflict_exists": "NO", "reason": "No topic overlap (different entities)", "confidence": "MEDIUM"}
        if overlap > 0.8:
            return {"conflict_exists": "NO", "reason": "Duplicate evidence", "confidence": "HIGH"}

        # 4. Actual contradiction?
        nums_a = self.extract_numbers(ev_a)
        nums_b = self.extract_numbers(ev_b)
        meaningful_a = {n for n in nums_a if n > 100 or n < 100}
        meaningful_b = {n for n in nums_b if n > 100 or n < 100}
        
        if meaningful_a and meaningful_b and meaningful_a.isdisjoint(meaningful_b):
            return {
                "conflict_exists": "YES",
                "conflict_type": "NUMERICAL",
                "severity": 1.0,
                "expected_policy_action": "PRESENT_CONFLICT",
                "confidence": "HIGH",
                "reason": "Explicit numerical disagreement"
            }
            
        years_a = self.extract_years(ev_a)
        years_b = self.extract_years(ev_b)
        if years_a and years_b and years_a.isdisjoint(years_b):
            return {
                "conflict_exists": "YES",
                "conflict_type": "TEMPORAL",
                "severity": 1.0,
                "expected_policy_action": "PRESENT_CONFLICT",
                "confidence": "HIGH",
                "reason": "Explicit temporal disagreement"
            }
            
        # Semantic contradiction proxy
        # If there is moderate overlap (same topic) but distinct wording, it might be semantic.
        # But NLP heuristics are bad at deep semantics.
        if 0.1 <= overlap <= 0.3:
            return {
                "conflict_exists": "YES",
                "conflict_type": "SEMANTIC",
                "severity": 0.66,
                "expected_policy_action": "PRESENT_CONFLICT",
                "confidence": "LOW",
                "reason": "Moderate overlap implies different claims on same topic"
            }
            
        return {
            "conflict_exists": "NO", 
            "reason": "Evidence appears corroborating or non-conflicting",
            "confidence": "MEDIUM"
        }

def run_validation():
    # Load 30 human cases
    with open('data/benchmark/benchmark_v1/real_pilot_verified_candidates.jsonl', 'r', encoding='utf-8') as f:
        human_cases = [json.loads(l) for l in f if l.strip()]
        
    verifier = AIVerifier()
    
    tp, fp, tn, fn = 0, 0, 0, 0
    errors = []
    
    for hc in human_cases:
        cid = hc['candidate_id']
        human_label = hc['human_annotation']['conflict_exists']
        
        ai_pred = verifier.verify(hc['query'], hc.get('evidence_A', hc.get('evidence_a')), hc.get('evidence_B', hc.get('evidence_b')), hc['source_urls'])
        ai_label = ai_pred['conflict_exists']
        
        # Treat UNCERTAIN as NO for binary conflict detection
        h_bin = True if human_label == 'YES' else False
        a_bin = True if ai_label == 'YES' else False
        
        if h_bin and a_bin: tp += 1
        elif not h_bin and not a_bin: tn += 1
        elif not h_bin and a_bin: 
            fp += 1
            errors.append((cid, "FP", human_label, ai_pred))
        elif h_bin and not a_bin: 
            fn += 1
            errors.append((cid, "FN", human_label, ai_pred))

    total = len(human_cases)
    acc = (tp + tn) / total if total else 0
    prec = tp / (tp + fp) if (tp + fp) else 0
    rec = tp / (tp + fn) if (tp + fn) else 0
    f1 = 2 * prec * rec / (prec + rec) if (prec + rec) else 0
    
    print("--- VALIDATION AGAINST 30 HUMAN CASES ---")
    print(f"Total: {total}")
    print(f"Confusion Matrix: TP={tp}, FP={fp}, TN={tn}, FN={fn}")
    print(f"Accuracy:  {acc:.2f}")
    print(f"Precision: {prec:.2f}")
    print(f"Recall:    {rec:.2f}")
    print(f"F1 Score:  {f1:.2f}\n")
    
    print("--- ERROR ANALYSIS ---")
    for cid, etype, hl, ap in errors:
        print(f"[{cid}] Type: {etype} | Human: {hl} | AI Pred: {ap['conflict_exists']} (Reason: {ap['reason']})")
        
    # Acceptance Rule
    print("\n--- ACCEPTANCE RULE DEFINITION ---")
    print("Rule: AI_VERIFIED_REAL only if:")
    print("  1. Verifier predicts CONFLICT_EXISTS = YES")
    print("  2. Verifier confidence = HIGH (Numerical/Temporal)")
    print("  Otherwise: NEEDS_HUMAN_REVIEW")
    
    # Apply to remaining candidates in 118 queue
    with open('data/benchmark/benchmark_v1/annotations/real_human_review_queue.jsonl', 'r', encoding='utf-8') as f:
        full_queue = [json.loads(l) for l in f if l.strip()]
        
    human_ids = {c['candidate_id'] for c in human_cases}
    remaining = [c for c in full_queue if c['candidate_id'] not in human_ids]
    
    ai_verified_real = 0
    needs_review = 0
    rejected = 0
    
    for c in remaining:
        pred = verifier.verify(c['query'], c.get('evidence_a', c.get('evidence_A')), c.get('evidence_b', c.get('evidence_B')), c['source_urls'])
        if pred['conflict_exists'] == 'YES' and pred['confidence'] == 'HIGH':
            ai_verified_real += 1
        elif pred['conflict_exists'] == 'NO' or pred['conflict_exists'] == 'UNCERTAIN':
            if pred['reason'] in ["Insufficient evidence length", "Duplicate evidence"]:
                rejected += 1
            else:
                needs_review += 1
        else:
            needs_review += 1
            
    print(f"\n--- APPLICATION TO REMAINING QUEUE (N={len(remaining)}) ---")
    print(f"AI_VERIFIED_REAL (Expansion): {ai_verified_real}")
    print(f"REJECTED: {rejected}")
    print(f"NEEDS_HUMAN_REVIEW: {needs_review}")

if __name__ == '__main__':
    run_validation()
