import os
import json
import hashlib
import time
import requests
from typing import List, Dict, Any
from pathlib import Path

from conflictlens.schemas import RetrievedChunk
from conflictlens.schemas.engine import Fact

class RealLLMExtractor:
    """
    Real LLM extraction provider for research experiments.
    Uses OpenAI's structured JSON output for deterministic schema adherence.
    """
    def __init__(self, model_name: str = "gpt-4o-mini", cache_dir: str = ".extraction_cache"):
        self.model_name = model_name
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(exist_ok=True)
        self.api_key = os.environ.get("OPENAI_API_KEY")
        
        self.stats = {
            "total_calls": 0,
            "cache_hits": 0,
            "tokens_used": 0,
            "latency_ms": 0
        }
        
        self.prompt_version = "v1.0"
        self.system_prompt = (
            "You are a strict data extraction system. "
            "Extract structured facts from the provided text. "
            "CRITICAL INSTRUCTIONS:\n"
            "1. Extract facts ONLY from the supplied text.\n"
            "2. DO NOT infer unsupported facts.\n"
            "3. Preserve source wording where appropriate.\n"
            "4. DO NOT judge whether facts conflict with each other.\n"
            "5. Return a JSON array of fact objects."
        )
        
        self.schema = {
            "type": "json_schema",
            "json_schema": {
                "name": "facts_extraction",
                "schema": {
                    "type": "object",
                    "properties": {
                        "facts": {
                            "type": "array",
                            "items": {
                                "type": "object",
                                "properties": {
                                    "entity": {"type": "string"},
                                    "attribute": {"type": "string"},
                                    "value": {"type": "string"},
                                    "unit": {"type": ["string", "null"]},
                                    "time": {"type": ["string", "null"]},
                                    "version": {"type": ["string", "null"]},
                                    "provenance": {"type": "string"}
                                },
                                "required": ["entity", "attribute", "value", "provenance"],
                                "additionalProperties": False
                            }
                        }
                    },
                    "required": ["facts"],
                    "additionalProperties": False
                },
                "strict": True
            }
        }

    def _generate_cache_key(self, text: str) -> str:
        content = f"{self.model_name}_{self.prompt_version}_{text}"
        return hashlib.md5(content.encode('utf-8')).hexdigest()

    def _call_llm(self, text: str) -> Dict[str, Any]:
        if not self.api_key:
            raise ValueError("OPENAI_API_KEY environment variable is not set. Cannot run real LLM extraction.")
            
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "model": self.model_name,
            "messages": [
                {"role": "system", "content": self.system_prompt},
                {"role": "user", "content": text}
            ],
            "response_format": self.schema,
            "temperature": 0.0
        }
        
        start_time = time.time()
        response = requests.post("https://api.openai.com/v1/chat/completions", headers=headers, json=payload, timeout=30)
        self.stats["latency_ms"] += (time.time() - start_time) * 1000
        
        response.raise_for_status()
        data = response.json()
        
        if "usage" in data:
            self.stats["tokens_used"] += data["usage"].get("total_tokens", 0)
            
        content = data["choices"][0]["message"]["content"]
        return json.loads(content).get("facts", [])

    def extract(self, chunk: RetrievedChunk) -> List[Fact]:
        cache_key = self._generate_cache_key(chunk.text)
        cache_path = self.cache_dir / f"{cache_key}.json"
        
        raw_facts = []
        if cache_path.exists():
            self.stats["cache_hits"] += 1
            with open(cache_path, "r", encoding="utf-8") as f:
                raw_facts = json.load(f)
        else:
            self.stats["total_calls"] += 1
            raw_facts = self._call_llm(chunk.text)
            with open(cache_path, "w", encoding="utf-8") as f:
                json.dump(raw_facts, f)
                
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
                    "prompt_version": self.prompt_version,
                    "timestamp": time.time()
                }
            ))
            
        return facts

    def extract_all(self, chunks: List[RetrievedChunk]) -> List[Fact]:
        all_facts = []
        for chunk in chunks:
            all_facts.extend(self.extract(chunk))
        return all_facts
