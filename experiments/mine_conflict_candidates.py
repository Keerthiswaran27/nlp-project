import argparse
import json
import os
from datetime import datetime
from datasets import load_dataset

def mine_averitec(max_candidates=None):
    candidates = []
    local_path = "data/raw/averitec/data/dev.json"
    print(f"Attempting to load AVeriTeC from local file: {local_path}")
    try:
        with open(local_path, 'r', encoding='utf-8') as f:
            ds = json.load(f)
        
        count = 0
        for item in ds:
            # Extract evidence blocks
            evidence_list = []
            source_urls = []
            if "questions" in item:
                for q in item["questions"]:
                    if "answers" in q:
                        for a in q["answers"]:
                            if a.get("answer") and a.get("answer") != "No answer could be found.":
                                evidence_list.append(a["answer"])
                                if a.get("source_url"):
                                    source_urls.append(a["source_url"])
            
            # Simple heuristic: if there are multiple evidence items, it's a potential candidate
            # We default to UNDETERMINED to avoid forcing a conflict type automatically
            candidate_conflict_type = "UNDETERMINED"
            if len(evidence_list) >= 2:
                # We could run numerical/temporal heuristics here, but UNDETERMINED is safer per rules
                pass
                
            candidate = {
                "candidate_id": f"AV_local_{count}",
                "source_dataset": "AVeriTeC (local dev)",
                "source_record_id": str(count),
                "query_or_claim": item.get("claim", ""),
                "evidence": evidence_list,
                "source_documents": [],
                "source_urls_or_document_ids": source_urls,
                "source_dataset_label": item.get("label", ""),
                "domain_if_available": "unknown",
                "dataset_metadata": {
                    "fact_checking_article": item.get("fact_checking_article")
                },
                "candidate_conflict_type": candidate_conflict_type,
                "candidate_reason": "Automated extraction from local JSON",
                "mining_rule": "default",
                "provenance_status": "AVAILABLE" if source_urls else "MISSING",
                "verification_status": "PENDING_HUMAN_REVIEW"
            }
            candidates.append(candidate)
            count += 1
            if max_candidates and count >= max_candidates:
                break
    except Exception as e:
        print(f"Failed to access local AVeriTeC: {e}")
    return candidates

def mine_feverous(max_candidates=None):
    candidates = []
    local_path = "data/raw/feverous_source/baseline_output/dev.combined.not_precomputed.p5.s5.t3.cells.verdict.jsonl"
    print(f"Attempting to load FEVEROUS from local file: {local_path}")
    try:
        count = 0
        with open(local_path, 'r', encoding='utf-8') as f:
            for line in f:
                if not line.strip(): continue
                item = json.loads(line)
                
                # Skip the header object which lacks 'claim'
                if "claim" not in item:
                    continue
                
                # Extract evidence blocks
                evidence_list = []
                source_urls = [] # FEVEROUS uses Wikipedia page IDs instead of URLs typically
                
                if "evidence" in item:
                    for ev_set in item["evidence"]:
                        # Content usually has the sentence or cell IDs
                        if "content" in ev_set:
                            # For simplicity in this heuristic miner, we just capture the content IDs
                            # and any text from context if available, to represent a piece of evidence.
                            ev_text = " | ".join(ev_set["content"])
                            # Add context to it to make it readable
                            if "context" in ev_set:
                                ctx_parts = []
                                for k, v in ev_set["context"].items():
                                    ctx_parts.append(f"{k}: {v}")
                                ev_text += " || Context: " + " ; ".join(ctx_parts)
                            evidence_list.append(ev_text)
                            source_urls.extend(ev_set.get("content", []))
                
                candidate_conflict_type = "UNDETERMINED"
                if len(evidence_list) >= 2:
                    pass
                
                candidate = {
                    "candidate_id": f"FEV_local_{item.get('id', count)}",
                    "source_dataset": "FEVEROUS (local dev)",
                    "source_record_id": str(item.get("id", count)),
                    "query_or_claim": item.get("claim", ""),
                    "evidence": evidence_list,
                    "source_documents": [],
                    "source_urls_or_document_ids": source_urls,
                    "source_dataset_label": item.get("label", ""),
                    "domain_if_available": "Wikipedia",
                    "dataset_metadata": {},
                    "candidate_conflict_type": candidate_conflict_type,
                    "candidate_reason": "Automated extraction from local JSONL",
                    "mining_rule": "default",
                    "provenance_status": "AVAILABLE" if source_urls else "MISSING",
                    "verification_status": "PENDING_HUMAN_REVIEW"
                }
                candidates.append(candidate)
                count += 1
                if max_candidates and count >= max_candidates:
                    break
    except Exception as e:
        print(f"Failed to access local FEVEROUS: {e}")
    return candidates

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--dataset", type=str, choices=["averitec", "feverous", "all"], default="all")
    parser.add_argument("--output", type=str, default="data/benchmark/benchmark_v1/candidates/")
    parser.add_argument("--max-candidates", type=int, default=None)
    args = parser.parse_args()

    os.makedirs(args.output, exist_ok=True)
    all_candidates = []

    if args.dataset in ["averitec", "all"]:
        cands = mine_averitec(args.max_candidates)
        all_candidates.extend(cands)
        with open(os.path.join(args.output, "averitec_candidates.jsonl"), "w") as f:
            for c in cands:
                f.write(json.dumps(c) + "\n")

    if args.dataset in ["feverous", "all"]:
        cands = mine_feverous(args.max_candidates)
        all_candidates.extend(cands)
        with open(os.path.join(args.output, "feverous_candidates.jsonl"), "w") as f:
            for c in cands:
                f.write(json.dumps(c) + "\n")

    with open(os.path.join(args.output, "combined_candidates.jsonl"), "w") as f:
        for c in all_candidates:
            f.write(json.dumps(c) + "\n")

    # Save manifest
    manifest = {
        "collection_timestamp": datetime.utcnow().isoformat() + "Z",
        "dataset_names": ["AVeriTeC", "FEVEROUS"],
        "dataset_versions": ["Unknown", "Unknown"],
        "official_source_references": [
            "https://huggingface.co/datasets/averitec/averitec",
            "https://huggingface.co/datasets/fever/feverous"
        ],
        "number_of_source_records_processed": 0,
        "number_of_candidates_generated": len(all_candidates),
        "number_per_proposed_category": {
            "NO_CONFLICT": sum(1 for c in all_candidates if c["candidate_conflict_type"] == "NO_CONFLICT"),
            "NUMERICAL": sum(1 for c in all_candidates if c["candidate_conflict_type"] == "NUMERICAL"),
            "TEMPORAL": sum(1 for c in all_candidates if c["candidate_conflict_type"] == "TEMPORAL"),
            "VERSION": sum(1 for c in all_candidates if c["candidate_conflict_type"] == "VERSION"),
            "AUTHORITY": sum(1 for c in all_candidates if c["candidate_conflict_type"] == "AUTHORITY"),
            "SEMANTIC": sum(1 for c in all_candidates if c["candidate_conflict_type"] == "SEMANTIC"),
            "UNDETERMINED": sum(1 for c in all_candidates if c["candidate_conflict_type"] == "UNDETERMINED"),
        },
        "provenance_availability": "AVAILABLE" if len(all_candidates) > 0 else "UNAVAILABLE",
        "mining_configuration": {
            "max_candidates": args.max_candidates
        },
        "status": "CANDIDATE / HUMAN VERIFICATION PENDING"
    }

    with open(os.path.join(args.output, "candidate_manifest.json"), "w") as f:
        json.dump(manifest, f, indent=2)

if __name__ == "__main__":
    main()
