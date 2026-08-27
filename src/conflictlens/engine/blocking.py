from collections import defaultdict
from typing import List, Dict, Tuple

from conflictlens.schemas.engine import Fact

class CanonicalBlocker:
    """
    Creates canonical comparison blocks to avoid O(n^2) comparisons.
    """
    def __init__(self, case_sensitive: bool = False):
        self.case_sensitive = case_sensitive
        
        self.stats = {
            "total_facts": 0,
            "number_of_blocks": 0,
            "max_block_size": 0,
            "candidate_comparisons": 0
        }
        
    def _generate_key(self, fact: Fact) -> Tuple[str, str]:
        ent = fact.entity if self.case_sensitive else fact.entity.lower()
        attr = fact.attribute if self.case_sensitive else fact.attribute.lower()
        return (ent.strip(), attr.strip())
        
    def block_facts(self, facts: List[Fact]) -> Dict[Tuple[str, str], List[Fact]]:
        """
        Groups facts by (Entity, Attribute).
        """
        blocks = defaultdict(list)
        for fact in facts:
            key = self._generate_key(fact)
            blocks[key].append(fact)
            
        # Update complexity instrumentation stats
        self.stats["total_facts"] = len(facts)
        self.stats["number_of_blocks"] = len(blocks)
        
        max_size = 0
        candidate_comparisons = 0
        for block_facts in blocks.values():
            n = len(block_facts)
            if n > max_size:
                max_size = n
            # Number of pairs in this block: n * (n-1) / 2
            candidate_comparisons += (n * (n - 1)) // 2
            
        self.stats["max_block_size"] = max_size
        self.stats["candidate_comparisons"] = candidate_comparisons
        
        return dict(blocks)
