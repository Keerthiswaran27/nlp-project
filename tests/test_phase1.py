import pytest
from conflictlens.schemas import Document, Chunk
from conflictlens.retrieval.chunker import Chunker
from conflictlens.retrieval.embedder import Embedder
from conflictlens.retrieval.vector_store import VectorRetriever

def test_document_schema():
    doc = Document(document_id="test1", text="Hello world", metadata={"author": "test"})
    assert doc.document_id == "test1"
    assert doc.text == "Hello world"
    assert doc.metadata["author"] == "test"

def test_chunker_basic():
    doc = Document(document_id="doc1", text="word1 word2 word3 word4 word5", metadata={"source": "test.txt"})
    # Small chunk size to force splits
    chunker = Chunker(chunk_size=11, chunk_overlap=0, separator=" ")
    chunks = chunker.chunk_document(doc)
    
    assert len(chunks) > 1
    assert chunks[0].document_id == "doc1"
    assert chunks[0].source == "test.txt"

def test_chunker_provenance():
    doc = Document(
        document_id="doc2", 
        text="page1 text. page2 text.", 
        metadata={
            "source": "test.pdf",
            "pages": [
                {"page_num": 1, "text": "page1 text."},
                {"page_num": 2, "text": "page2 text."}
            ]
        }
    )
    chunker = Chunker(chunk_size=50, chunk_overlap=0)
    chunks = chunker.chunk_document(doc)
    
    assert len(chunks) == 2
    assert chunks[0].page == 1
    assert chunks[0].text == "page1 text."
    assert chunks[1].page == 2
    assert chunks[1].text == "page2 text."

@pytest.mark.skip(reason="Requires sentence-transformers and downloads model")
def test_retrieval_flow():
    embedder = Embedder(model_name="all-MiniLM-L6-v2")
    retriever = VectorRetriever(embedder=embedder, collection_name="test_collection")
    
    chunks = [
        Chunk(chunk_id="c1", document_id="d1", text="The capital of France is Paris.", source="file1.txt"),
        Chunk(chunk_id="c2", document_id="d1", text="The weather is nice today.", source="file1.txt")
    ]
    
    retriever.add_chunks(chunks)
    
    results = retriever.retrieve("What is the capital of France?", top_k=1)
    assert len(results) == 1
    assert results[0].chunk_id == "c1"
    assert results[0].retrieval_rank == 1
