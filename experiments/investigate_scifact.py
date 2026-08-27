import json
import os
from datasets import load_dataset

def investigate_scifact():
    print("Loading SciFact dataset...")
    try:
        # Load claims and corpus from SciFact
        # Usually it's in allenai/scifact
        ds_claims = load_dataset("allenai/scifact", "claims", split="train")
        ds_corpus = load_dataset("allenai/scifact", "corpus", split="train")
        
        corpus_dict = {doc['doc_id']: doc for doc in ds_corpus}
        
        print(f"Loaded {len(ds_claims)} claims and {len(corpus_dict)} corpus documents.")
        
        print("Sample claim:")
        print(json.dumps(ds_claims[0], indent=2))
        print("Sample corpus doc:")
        print(json.dumps(ds_corpus[0], indent=2))
        
    except Exception as e:
        print(f"Error loading scifact: {e}")

investigate_scifact()
