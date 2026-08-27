from typing import List
from sentence_transformers import SentenceTransformer

class Embedder:
    """
    Abstraction for embedding generation.
    """
    
    def __init__(self, model_name: str = "all-MiniLM-L6-v2"):
        self.model_name = model_name
        # Note: sentence_transformers downloads model lazily
        self._model = SentenceTransformer(self.model_name)
        
    @property
    def embedding_dimension(self) -> int:
        return self._model.get_sentence_embedding_dimension()
        
    def embed_texts(self, texts: List[str]) -> List[List[float]]:
        if not texts:
            return []
        embeddings = self._model.encode(texts, convert_to_numpy=True)
        return embeddings.tolist()
        
    def embed_query(self, query: str) -> List[float]:
        return self.embed_texts([query])[0]
        
    def get_info(self) -> dict:
        return {
            "model_name": self.model_name,
            "dimension": self.embedding_dimension
        }
