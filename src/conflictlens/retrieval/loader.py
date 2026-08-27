import os
import re
from typing import List, Dict, Any, Optional
from PyPDF2 import PdfReader

from conflictlens.schemas import Document

class DocumentLoader:
    """
    Loads documents (PDF/TXT) and produces Document schemas.
    """
    
    def __init__(self, normalize_whitespace: bool = True):
        self.normalize_whitespace = normalize_whitespace
        
    def _normalize(self, text: str) -> str:
        if self.normalize_whitespace:
            return re.sub(r'\s+', ' ', text).strip()
        return text

    def load_pdf(self, file_path: str, document_id: Optional[str] = None) -> Document:
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"File not found: {file_path}")
            
        doc_id = document_id or os.path.basename(file_path)
        reader = PdfReader(file_path)
        
        full_text = []
        pages_metadata = []
        
        for i, page in enumerate(reader.pages):
            text = page.extract_text()
            if text:
                norm_text = self._normalize(text)
                full_text.append(norm_text)
                pages_metadata.append({"page_num": i + 1, "text": norm_text})
                
        return Document(
            document_id=doc_id,
            text="\n".join(full_text),
            metadata={
                "source": file_path,
                "file_type": "pdf",
                "num_pages": len(reader.pages),
                "pages": pages_metadata
            }
        )
        
    def load_text(self, file_path: str, document_id: Optional[str] = None) -> Document:
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"File not found: {file_path}")
            
        doc_id = document_id or os.path.basename(file_path)
        with open(file_path, "r", encoding="utf-8") as f:
            text = f.read()
            
        norm_text = self._normalize(text)
        return Document(
            document_id=doc_id,
            text=norm_text,
            metadata={
                "source": file_path,
                "file_type": "txt"
            }
        )

    def load(self, file_path: str, document_id: Optional[str] = None) -> Document:
        ext = os.path.splitext(file_path)[1].lower()
        if ext == ".pdf":
            return self.load_pdf(file_path, document_id)
        elif ext in [".txt", ".md"]:
            return self.load_text(file_path, document_id)
        else:
            raise ValueError(f"Unsupported file extension: {ext}")
