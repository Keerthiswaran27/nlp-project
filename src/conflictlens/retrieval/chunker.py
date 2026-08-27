import uuid
from typing import List, Optional
from conflictlens.schemas import Document, Chunk

class Chunker:
    """
    Configurable document chunker preserving provenance.
    """
    
    def __init__(
        self,
        chunk_size: int = 500,
        chunk_overlap: int = 50,
        separator: str = " "
    ):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        self.separator = separator
        
        if self.chunk_overlap >= self.chunk_size:
            raise ValueError("chunk_overlap must be less than chunk_size")

    def _split_text(self, text: str) -> List[str]:
        # Simple splitting strategy based on character boundaries and separator
        splits = text.split(self.separator)
        chunks = []
        current_chunk = []
        current_length = 0
        
        for split in splits:
            split_len = len(split) + (len(self.separator) if current_length > 0 else 0)
            
            if current_length + split_len > self.chunk_size and current_chunk:
                chunks.append(self.separator.join(current_chunk))
                # keep overlap
                overlap_length = 0
                overlap_chunk = []
                for item in reversed(current_chunk):
                    if overlap_length + len(item) <= self.chunk_overlap:
                        overlap_chunk.insert(0, item)
                        overlap_length += len(item) + len(self.separator)
                    else:
                        break
                current_chunk = overlap_chunk
                current_length = sum(len(c) for c in current_chunk) + len(self.separator) * max(0, len(current_chunk) - 1)
            
            current_chunk.append(split)
            current_length += split_len
            
        if current_chunk:
            chunks.append(self.separator.join(current_chunk))
            
        return chunks

    def chunk_document(self, document: Document) -> List[Chunk]:
        """
        Chunks a document, preserving page-level provenance if available in metadata.
        """
        chunks = []
        source = document.metadata.get("source", document.document_id)
        
        # If page metadata exists, chunk page by page to preserve exact page numbers
        if "pages" in document.metadata and isinstance(document.metadata["pages"], list):
            for page_data in document.metadata["pages"]:
                page_num = page_data.get("page_num")
                page_text = page_data.get("text", "")
                
                text_chunks = self._split_text(page_text)
                for i, text_chunk in enumerate(text_chunks):
                    if not text_chunk.strip():
                        continue
                        
                    chunks.append(Chunk(
                        chunk_id=f"{document.document_id}-p{page_num}-c{i}",
                        document_id=document.document_id,
                        text=text_chunk,
                        page=page_num,
                        source=source,
                        metadata={"chunk_index": i}
                    ))
        else:
            # Fallback to chunking the whole document text
            text_chunks = self._split_text(document.text)
            for i, text_chunk in enumerate(text_chunks):
                if not text_chunk.strip():
                    continue
                    
                chunks.append(Chunk(
                    chunk_id=f"{document.document_id}-c{i}",
                    document_id=document.document_id,
                    text=text_chunk,
                    page=None,
                    source=source,
                    metadata={"chunk_index": i}
                ))
                
        return chunks
