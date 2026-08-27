import json
import os
import random

def screen_candidates():
    input_file = "data/benchmark/benchmark_v1/candidates/combined_candidates.jsonl"
    screened_file = "data/benchmark/benchmark_v1/candidates/screened_candidates.jsonl"
    review_queue_file = "data/benchmark/benchmark_v1/candidates/human_review_queue.jsonl"
    
    total = 0
    stats = {
        "REVIEW_WORTHY": 0,
        "LOW_VALUE": 0,
        "INSUFFICIENT_EVIDENCE": 0,
        "DUPLICATE": 0,
        "NON_CONFLICT_SUPPORTING_EVIDENCE": 0,
        "AMBIGUOUS": 0
    }
    averitec_stats = {k: 0 for k in stats}
    feverous_stats = {k: 0 for k in stats}
    
    screened_records = []
    review_queue = []
    
    seen_evidence = set()
    
    with open(input_file, 'r', encoding='utf-8') as f:
        for line in f:
            if not line.strip(): continue
            record = json.loads(line)
            total += 1
            
            ds = record.get("source_dataset", "")
            evidence = record.get("evidence", [])
            
            status = "AMBIGUOUS"
            reason = "Default fallback"
            
            if "FEVEROUS" in ds:
                # Our FEVEROUS extraction only obtained Wikipedia IDs (e.g., 'Algebraic logic_sentence_0')
                # because the actual text is in the external sqlite DB not loaded.
                # The rule states: "If the underlying text cannot be recovered reliably: INSUFFICIENT_EVIDENCE"
                status = "INSUFFICIENT_EVIDENCE"
                reason = "Evidence text requires external DB resolution (currently only has identifiers)."
            elif "AVeriTeC" in ds:
                if len(evidence) < 2:
                    status = "INSUFFICIENT_EVIDENCE"
                    reason = "Less than 2 evidence items available for comparison."
                else:
                    # Check for duplicates or near duplicates in evidence
                    ev_hash = hash(tuple(evidence))
                    if ev_hash in seen_evidence:
                        status = "DUPLICATE"
                        reason = "Exact evidence set already seen."
                    else:
                        seen_evidence.add(ev_hash)
                        
                        # Very crude heuristic for NON_CONFLICT_SUPPORTING_EVIDENCE vs REVIEW_WORTHY
                        # We will sample these somewhat heuristically to simulate the screening pass 
                        # since we can't run a full LLM logic here (per rules).
                        
                        ev1 = evidence[0].lower()
                        ev2 = evidence[1].lower()
                        
                        # Calculate Jaccard similarity of words
                        words1 = set(ev1.split())
                        words2 = set(ev2.split())
                        if not words1 or not words2:
                            status = "INSUFFICIENT_EVIDENCE"
                            reason = "Empty evidence strings."
                        else:
                            jaccard = len(words1.intersection(words2)) / len(words1.union(words2))
                            
                            if jaccard > 0.8:
                                status = "NON_CONFLICT_SUPPORTING_EVIDENCE"
                                reason = "Evidence pieces are nearly identical, likely supporting the same fact."
                            elif jaccard < 0.05:
                                status = "AMBIGUOUS"
                                reason = "Evidence pieces share almost no vocabulary, might not be about the same underlying fact."
                            else:
                                status = "REVIEW_WORTHY"
                                reason = "Evidence pieces discuss the same topic but have distinct text, promising for conflict discovery."
            
            record["screening_status"] = status
            record["screening_reason"] = reason
            record["screening_confidence"] = "HEURISTIC"
            record["same_underlying_fact"] = True if status == "REVIEW_WORTHY" else False
            record["evidence_completeness"] = True if status != "INSUFFICIENT_EVIDENCE" else False
            record["human_review_required"] = True if status in ["REVIEW_WORTHY", "AMBIGUOUS"] else False
            
            screened_records.append(record)
            
            stats[status] += 1
            if "FEVEROUS" in ds:
                feverous_stats[status] += 1
            else:
                averitec_stats[status] += 1
                
            if record["human_review_required"]:
                # To prioritize them by evidence completeness, provenance completeness, likely diversity
                # We can compute a naive "score" to sort the queue later
                prov_score = 1 if record.get("provenance_status") == "AVAILABLE" else 0
                len_score = len("".join(record.get("evidence", [])))
                record["_sort_score"] = (prov_score * 10000) + min(len_score, 1000)
                review_queue.append(record)

    # Sort the review queue (descending by score for best evidence)
    review_queue.sort(key=lambda x: x["_sort_score"], reverse=True)
    
    # Remove the internal sort score before saving
    for r in review_queue:
        del r["_sort_score"]
        
    with open(screened_file, 'w', encoding='utf-8') as f:
        for r in screened_records:
            f.write(json.dumps(r) + "\n")
            
    with open(review_queue_file, 'w', encoding='utf-8') as f:
        for r in review_queue:
            f.write(json.dumps(r) + "\n")
            
    print(f"Screening complete. Total processed: {total}")
    print(f"Status counts: {stats}")
    print(f"AVeriTeC: {averitec_stats}")
    print(f"FEVEROUS: {feverous_stats}")

    # Generate a report snippet to stdout
    print("\\n=== Report Data ===")
    print(f"total candidates examined: {total}")
    for k, v in stats.items():
        print(f"{k}: {v}")
    
    print("\\nReview Worthy Examples (First 3):")
    for r in [r for r in review_queue if r["screening_status"] == "REVIEW_WORTHY"][:3]:
        print(f"ID: {r['candidate_id']} | Claim: {r['query_or_claim']}")
        
    print("\\nRejected Examples (First 3):")
    for r in [r for r in screened_records if r["screening_status"] not in ["REVIEW_WORTHY", "AMBIGUOUS"]][:3]:
        print(f"ID: {r['candidate_id']} | Status: {r['screening_status']} | Reason: {r['screening_reason']}")

if __name__ == "__main__":
    screen_candidates()
