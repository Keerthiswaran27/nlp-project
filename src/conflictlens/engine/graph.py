from typing import List, Dict, Any, Tuple
import networkx as nx

from conflictlens.schemas.engine import Fact, ConflictEdge, ConflictGroup

class ConflictGraph:
    """
    Specialized graph representing evidence relationships.
    """
    def __init__(self):
        self.graph = nx.DiGraph()
        
    def add_fact(self, fact: Fact):
        self.graph.add_node(fact.fact_id, data=fact)
        
    def add_edge(self, edge: ConflictEdge):
        self.graph.add_edge(
            edge.source_fact_id, 
            edge.target_fact_id, 
            data=edge,
            weight=edge.detection_score
        )
        
    def get_edges(self) -> List[ConflictEdge]:
        return [data['data'] for u, v, data in self.graph.edges(data=True)]

class DeterministicCorrelationClustering:
    """
    Deterministic correlation-clustering-inspired grouping mechanism.
    Does NOT assume transitivity of contradiction.
    """
    
    def group_conflicts(self, facts: Dict[str, Fact], edges: List[ConflictEdge]) -> List[ConflictGroup]:
        """
        Groups facts based on contradiction and support edges.
        
        Objective: Partition facts such that contradictions are generally 
        separated into different groups, without falsely merging facts just 
        because they both contradict a third fact.
        
        Approximation trade-off: We use a deterministic pivot strategy instead 
        of randomized KwikCluster. We sort nodes by their degree of contradiction 
        and form groups greedily.
        """
        groups = []
        
        # Build local adjacency
        contradicts = {f_id: set() for f_id in facts}
        supports = {f_id: set() for f_id in facts}
        edge_data = {}
        
        for e in edges:
            if e.edge_type == "CONTRADICTS":
                contradicts[e.source_fact_id].add(e.target_fact_id)
                contradicts[e.target_fact_id].add(e.source_fact_id)
            elif e.edge_type == "SUPPORTS":
                supports[e.source_fact_id].add(e.target_fact_id)
                supports[e.target_fact_id].add(e.source_fact_id)
            
            edge_data[(e.source_fact_id, e.target_fact_id)] = e
            edge_data[(e.target_fact_id, e.source_fact_id)] = e
            
        unassigned = set(facts.keys())
        group_counter = 0
        
        while unassigned:
            # Deterministic pivot: node with highest contradiction degree, breaking ties by ID
            pivot = max(unassigned, key=lambda n: (len(contradicts[n] & unassigned), n))
            
            # The cluster forms around the pivot and its supporting facts
            cluster = {pivot}
            queue = [pivot]
            
            while queue:
                curr = queue.pop(0)
                for neighbor in supports[curr] & unassigned:
                    if neighbor not in cluster:
                        # Ensure adding this neighbor doesn't contradict something already in the cluster
                        if not any(neighbor in contradicts[c] for c in cluster):
                            cluster.add(neighbor)
                            queue.append(neighbor)
                            
            # Record the group
            unassigned -= cluster
            
            if len(cluster) > 0:
                # Determine primary conflict type from the edges within this block
                primary_type = "NO_CONFLICT"
                max_conf = 0.0
                
                # Check what this cluster contradicts
                cluster_contradicts = set()
                for c in cluster:
                    cluster_contradicts.update(contradicts[c])
                    
                for c in cluster:
                    for opp in cluster_contradicts:
                        if (c, opp) in edge_data:
                            e = edge_data[(c, opp)]
                            if e.detection_score > max_conf and e.conflict_type:
                                max_conf = e.detection_score
                                primary_type = e.conflict_type
                
                group = ConflictGroup(
                    group_id=f"group-{group_counter}",
                    fact_ids=list(cluster),
                    primary_conflict_type=primary_type,
                    severity=0.0, # to be calculated later
                    metadata={"size": len(cluster)}
                )
                groups.append(group)
                group_counter += 1
                
        # If there's only one group, it means there were no contradictions processed correctly
        if len(groups) <= 1:
            return []
            
        return groups
