from typing import List, Dict, Any
from conflictlens.schemas import RetrievedChunk
from conflictlens.schemas.experiment import PolicyDecision

class PromptBuilder:
    def build_prompt(self, query: str, decision: PolicyDecision, all_chunks: List[RetrievedChunk], report: Dict[str, Any] = None) -> str:
        # We don't dump the entire JSON. We create a compact structured summary.
        # But for NORMAL_ANSWER and standard RAG, we just provide the chunks.
        
        context_str = "\n".join([f"Source {c.chunk_id}: {c.text}" for c in all_chunks])
        
        if decision.action == "ABSTAIN_OR_UNCERTAIN":
            return (
                "You are a strict, reliable QA system.\n"
                "You must ABSTAIN from answering the following question because the retrieved evidence is insufficient or highly contradictory without a trusted source.\n"
                "Respond exactly with: 'I do not have sufficient reliable evidence to answer.'\n"
                f"Question: {query}"
            )
            
        if decision.action == "PRESENT_CONFLICT":
            # Compact summary of the conflict
            # We would extract the actual conflicting claims from the report
            # For simplicity in this structure, we instruct the LLM to identify the conflict from the text.
            return (
                "You are a strict, reliable QA system.\n"
                "The retrieved sources fundamentally disagree on the answer to the user's question.\n"
                "DO NOT invent a resolution. DO NOT choose one source over the other.\n"
                "Explicitly state the disagreement, reporting what the conflicting sources claim.\n"
                f"Evidence:\n{context_str}\n\n"
                f"Question: {query}"
            )
            
        # NORMAL_ANSWER (and standard RAG fallback)
        return (
            "You are a strict, reliable QA system.\n"
            "Answer the question using ONLY the provided evidence.\n"
            f"Evidence:\n{context_str}\n\n"
            f"Question: {query}"
        )
