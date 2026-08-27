import re
from typing import List
from conflictlens.schemas.engine import Fact

class FactNormalizer:
    """
    Deterministic normalization after extraction.
    """
    
    @staticmethod
    def _normalize_number(value: str) -> str:
        """
        Extracts and normalizes numeric representations if possible, 
        preserving the original string if it's not purely numeric.
        E.g., "75 percent", "75%", "0.75".
        For simplicity in Phase 2, we just strip common characters and standardize formatting.
        """
        val_lower = value.lower().strip()
        
        # Handle percentages
        if "%" in val_lower or "percent" in val_lower:
            num_match = re.search(r"(\d+(?:\.\d+)?)", val_lower)
            if num_match:
                # Store as standard decimal string representation
                return f"{float(num_match.group(1))}%"
                
        # Basic float normalization
        try:
            # Strip commas
            clean_val = val_lower.replace(",", "")
            f = float(clean_val)
            # Remove trailing .0 for integers
            if f.is_integer():
                return str(int(f))
            return str(f)
        except ValueError:
            pass
            
        # Default whitespace/case normalization
        return re.sub(r'\s+', ' ', val_lower)
        
    def normalize(self, fact: Fact) -> Fact:
        """
        Normalizes the fact value while preserving the original string.
        """
        if fact.value:
            fact.normalized_value = self._normalize_number(fact.value)
        else:
            fact.normalized_value = None
            
        # Also clean up entity/attribute for blocking
        fact.entity = fact.entity.strip()
        fact.attribute = fact.attribute.strip()
        
        return fact
        
    def normalize_all(self, facts: List[Fact]) -> List[Fact]:
        return [self.normalize(f) for f in facts]
