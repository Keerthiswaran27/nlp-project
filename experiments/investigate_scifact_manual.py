import json
import urllib.request
import os

def download_and_extract():
    claims_url = "https://s3-us-west-2.amazonaws.com/ai2-s2-research/scifact/claims_train.jsonl"
    corpus_url = "https://s3-us-west-2.amazonaws.com/ai2-s2-research/scifact/corpus.jsonl"
    
    os.makedirs('scratch/scifact', exist_ok=True)
    claims_path = 'scratch/scifact/claims_train.jsonl'
    corpus_path = 'scratch/scifact/corpus.jsonl'
    
    def download(url, path):
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req) as response, open(path, 'wb') as out_file:
            out_file.write(response.read())

    if not os.path.exists(claims_path):
        print("Downloading claims...")
        download(claims_url, claims_path)
    if not os.path.exists(corpus_path):
        print("Downloading corpus...")
        download(corpus_url, corpus_path)
        
    print("Files downloaded.")
    
    with open(claims_path, 'r', encoding='utf-8') as f:
        claims = [json.loads(line) for line in f]
        
    with open(corpus_path, 'r', encoding='utf-8') as f:
        corpus = {doc['doc_id']: doc for line in f if (doc := json.loads(line))}
        
    print(f"Loaded {len(claims)} claims and {len(corpus)} documents.")
    
    # Analyze claims for multi-source conflict
    conflict_cases = []
    
    for c in claims:
        # A claim has evidence which is a dict of doc_id -> list of evidence items
        support_docs = []
        contradict_docs = []
        
        for doc_id, ev_list in c.get('evidence', {}).items():
            doc_id = int(doc_id)
            # Find what the label is
            labels = {item.get('label') for item in ev_list}
            if 'SUPPORT' in labels:
                support_docs.append((doc_id, [item for item in ev_list if item.get('label') == 'SUPPORT']))
            if 'CONTRADICT' in labels:
                contradict_docs.append((doc_id, [item for item in ev_list if item.get('label') == 'CONTRADICT']))
                
        # If a claim has at least one SUPPORT doc and at least one CONTRADICT doc
        if support_docs and contradict_docs:
            # We found a potential conflict
            for s_doc_id, s_evs in support_docs:
                for c_doc_id, c_evs in contradict_docs:
                    if s_doc_id != c_doc_id:
                        # Construct a ConflictLens candidate
                        
                        # Get sentences from corpus
                        s_doc = corpus[s_doc_id]
                        c_doc = corpus[c_doc_id]
                        
                        s_sentences = []
                        for s_ev in s_evs:
                            for idx in s_ev.get('sentences', []):
                                s_sentences.append(s_doc['abstract'][idx])
                                
                        c_sentences = []
                        for c_ev in c_evs:
                            for idx in c_ev.get('sentences', []):
                                c_sentences.append(c_doc['abstract'][idx])
                                
                        conflict_cases.append({
                            'query': c['claim'],
                            'evidence_A': " ".join(s_sentences),
                            'evidence_B': " ".join(c_sentences),
                            'original_labels': f"Doc {s_doc_id}: SUPPORT | Doc {c_doc_id}: CONTRADICT",
                            'provenance': f"Doc A: {s_doc['title']} | Doc B: {c_doc['title']}",
                            'proposed_interpretation': "Claim is supported by A and contradicted by B, meaning A and B contradict each other regarding the claim.",
                            'automatically_justified': "YES, if the claim is factual and unambiguous, A and B are logically inconsistent."
                        })
                        
    print(f"Found {len(conflict_cases)} multi-source conflict candidates.")
    
    # Dump up to 10 for review
    with open('scratch/scifact/conflict_candidates_sample.json', 'w', encoding='utf-8') as f:
        json.dump(conflict_cases[:10], f, indent=2)
        
    print("Saved 10 candidates to scratch/scifact/conflict_candidates_sample.json")

if __name__ == '__main__':
    download_and_extract()
