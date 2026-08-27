import chromadb
from typing import List
from chromadb.config import Settings
import json

from conflictlens.schemas import Chunk, RetrievedChunk
from conflictlens.retrieval.embedder import Embedder

class VectorRetriever:
    """
    Lightweight vector store suitable for experiments, wrapping ChromaDB.
    """
    
    def __init__(self, embedder: Embedder, persist_directory: str = None, collection_name: str = "experiment_collection"):
        self.embedder = embedder
        if persist_directory:
            self.client = chromadb.PersistentClient(path=persist_directory, settings=Settings(anonymized_telemetry=False))
        else:
            # Ephemeral by default for testing/small experiments
            self.client = chromadb.EphemeralClient(settings=Settings(anonymized_telemetry=False))
            
        self.collection = self.client.get_or_create_collection(name=collection_name)
        
    def add_chunks(self, chunks: List[Chunk]):
        if not chunks:
            return
            
        texts = [chunk.text for chunk in chunks]
        embeddings = self.embedder.embed_texts(texts)
        ids = [chunk.chunk_id for chunk in chunks]
        
        metadatas = []
        for chunk in chunks:
            meta = {
                "document_id": chunk.document_id,
                "source": chunk.source,
            }
            if chunk.page is not None:
                meta["page"] = chunk.page
            # store full metadata object serialized to avoid chroma complex type issues
            meta["_raw_metadata"] = json.dumps(chunk.metadata)
            metadatas.append(meta)
            
        self.collection.upsert(
            ids=ids,
            embeddings=embeddings,
            documents=texts,
            metadatas=metadatas
        )
        
    def retrieve(self, query: str, top_k: int = 5) -> List[RetrievedChunk]:
        query_embedding = self.embedder.embed_query(query)
        
        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=top_k,
            include=['documents', 'metadatas', 'distances']
        )
        
        retrieved_chunks = []
        if not results['ids'] or not results['ids'][0]:
            return retrieved_chunks
            
        ids = results['ids'][0]
        distances = results['distances'][0]
        documents = results['documents'][0]
        metadatas = results['metadatas'][0]
        
        for rank, (c_id, distance, doc, meta) in enumerate(zip(ids, distances, documents, metadatas)):
            # convert distance (usually L2) to a similarity score depending on chroma config. 
            # for experiments we just store the raw distance/score returned
            score = float(distance) 
            
            raw_metadata = {}
            if "_raw_metadata" in meta:
                raw_metadata = json.loads(meta["_raw_metadata"])
                
            retrieved_chunks.append(RetrievedChunk(
                chunk_id=c_id,
                document_id=meta["document_id"],
                text=doc,
                page=meta.get("page"),
                source=meta.get("source", ""),
                metadata=raw_metadata,
                retrieval_score=score,
                retrieval_rank=rank + 1
            ))
            
        return retrieved_chunks
