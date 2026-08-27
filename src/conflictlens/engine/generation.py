import os
import json
import time
import requests
from typing import Dict, Any, Tuple

class GenerationLLMProvider:
    def __init__(self, model_name: str = "gpt-4o-mini"):
        # Frozen generation configuration
        self.model_name = model_name
        self.temperature = 0.0
        self.top_p = 1.0
        self.max_tokens = 500
        self.api_key = os.environ.get("OPENAI_API_KEY")
        
        self.stats = {
            "total_calls": 0,
            "input_tokens": 0,
            "output_tokens": 0,
            "latency_ms": 0.0
        }
        
    def generate(self, prompt: str) -> Tuple[str, Dict[str, Any]]:
        if not self.api_key:
            # Mock behavior if no key is present for testing
            return f"[MOCKED ANSWER FOR]: {prompt[:50]}...", {"input_tokens": 10, "output_tokens": 10}
            
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "model": self.model_name,
            "messages": [
                {"role": "user", "content": prompt}
            ],
            "temperature": self.temperature,
            "top_p": self.top_p,
            "max_tokens": self.max_tokens
        }
        
        start_time = time.time()
        response = requests.post("https://api.openai.com/v1/chat/completions", headers=headers, json=payload, timeout=30)
        latency = (time.time() - start_time) * 1000
        self.stats["latency_ms"] += latency
        self.stats["total_calls"] += 1
        
        response.raise_for_status()
        data = response.json()
        
        answer = data["choices"][0]["message"]["content"]
        usage = data.get("usage", {})
        
        input_tokens = usage.get("prompt_tokens", 0)
        output_tokens = usage.get("completion_tokens", 0)
        
        self.stats["input_tokens"] += input_tokens
        self.stats["output_tokens"] += output_tokens
        
        token_data = {
            "input_tokens": input_tokens,
            "output_tokens": output_tokens
        }
        return answer, token_data
