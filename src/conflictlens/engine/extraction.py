import hashlib
import json
import time
from typing import List, Dict, Any

from conflictlens.schemas import RetrievedChunk
from conflictlens.schemas.engine import Fact

class FactExtractor:
    """
    LLM-based structured fact extraction component.
    """
    def __init__(self, model_name: str = "mock-llm-extractor", cache_dir: str = ".extraction_cache"):
        self.model_name = model_name
        self.cache_dir = cache_dir
        self.stats = {
            "total_calls": 0,
            "cache_hits": 0,
            "tokens_used": 0,
            "latency_ms": 0
        }
        
    def _generate_cache_key(self, text: str) -> str:
        return hashlib.md5(text.encode('utf-8')).hexdigest()
        
    def _mock_llm_call(self, text: str) -> List[Dict[str, Any]]:
        """
        Mock LLM structured output.
        In a real implementation, this would call an LLM API asking to extract facts
        with strict instructions not to judge conflicts.
        """
        # A simple fallback heuristic for testing. Real implementation uses LLM structured output.
        return [{
            "entity": "Unknown Entity",
            "attribute": "extracted_claim",
            "value": text.strip()[:50] + "...",
            "provenance": text.strip()[:100]
        }]
        
    def extract(self, chunk: RetrievedChunk) -> List[Fact]:
        start_time = time.time()
        
        # Simple caching mechanism
        cache_key = self._generate_cache_key(chunk.text)
        
        # In a full implementation, we'd load from disk cache here.
        # We simulate the LLM call:
        self.stats["total_calls"] += 1
        
        raw_facts = self._mock_llm_call(chunk.text)
        
        self.stats["latency_ms"] += (time.time() - start_time) * 1000
        self.stats["tokens_used"] += len(chunk.text) // 4  # rough mock
        
        facts = []
        for i, raw in enumerate(raw_facts):
            fact_id = f"fact-{chunk.chunk_id}-{i}"
            facts.append(Fact(
                fact_id=fact_id,
                chunk_id=chunk.chunk_id,
                document_id=chunk.document_id,
                source=chunk.source,
                entity=raw.get("entity", "Unknown"),
                attribute=raw.get("attribute", "Unknown"),
                value=str(raw.get("value", "")),
                unit=raw.get("unit"),
                time=raw.get("time"),
                version=raw.get("version"),
                provenance=raw.get("provenance", ""),
                retrieval_score=chunk.retrieval_score,
                retrieval_rank=chunk.retrieval_rank,
                metadata={
                    "extraction_model": self.model_name,
                    "timestamp": time.time()
                }
            ))
            
        return facts
        
    def extract_all(self, chunks: List[RetrievedChunk]) -> List[Fact]:
        all_facts = []
        for chunk in chunks:
            all_facts.extend(self.extract(chunk))
        return all_facts
