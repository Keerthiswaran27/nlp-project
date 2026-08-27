from typing import Dict, Any, Tuple
from conflictlens.schemas.engine import ConflictReport
from conflictlens.schemas.experiment import PolicyDecision

class AdaptiveResponsePolicy:
    def __init__(self, tau_severity: float = 0.5, tau_trust: float = 0.5):
        """
        Policy thresholds should be calibrated on a separate dev set.
        - tau_severity: Minimum severity to trigger conflict-aware actions.
        - tau_trust: Minimum trust required for a source to be considered "credible".
        """
        self.tau_severity = tau_severity
        self.tau_trust = tau_trust
        self.policy_version = "v1.0"

    def evaluate(self, report: ConflictReport, is_second_round: bool = False) -> PolicyDecision:
        max_sev, max_sev_group = 0.0, None
        
        for g in report.conflict_groups:
            if g.severity > max_sev:
                max_sev = g.severity
                max_sev_group = g

        if max_sev_group is None:
            # No conflicts
            return PolicyDecision(
                action="NORMAL_ANSWER",
                trigger_conditions={"reason": "No conflicts detected"},
                max_severity=0.0,
                max_trust=self._get_max_trust(report),
                primary_conflict_type="NONE",
                policy_version=self.policy_version,
                relevant_evidence_ids=[]
            )

        # We have conflicts
        max_trust_in_group = 0.0
        highly_trusted_facts = []
        for fid in max_sev_group.fact_ids:
            # Find the trust score for this fact
            trust = 0.0
            for rank in report.ranked_evidence:
                if rank.fact_id == fid:
                    trust = rank.trust_score
                    break
            
            if trust > max_trust_in_group:
                max_trust_in_group = trust
            if trust >= self.tau_trust:
                highly_trusted_facts.append(fid)

        if max_sev < self.tau_severity:
            return PolicyDecision(
                action="NORMAL_ANSWER",
                trigger_conditions={"reason": f"Max severity {max_sev:.2f} < tau_severity {self.tau_severity}"},
                max_severity=max_sev,
                max_trust=max_trust_in_group,
                primary_conflict_type=max_sev_group.primary_conflict_type,
                policy_version=self.policy_version,
                relevant_evidence_ids=max_sev_group.fact_ids
            )

        # High severity
        if len(highly_trusted_facts) >= 2:
            return PolicyDecision(
                action="PRESENT_CONFLICT",
                trigger_conditions={"reason": f"High severity {max_sev:.2f} and {len(highly_trusted_facts)} highly trusted competing facts"},
                max_severity=max_sev,
                max_trust=max_trust_in_group,
                primary_conflict_type=max_sev_group.primary_conflict_type,
                policy_version=self.policy_version,
                relevant_evidence_ids=max_sev_group.fact_ids
            )

        if max_trust_in_group < self.tau_trust:
            if not is_second_round:
                return PolicyDecision(
                    action="ADDITIONAL_RETRIEVAL",
                    trigger_conditions={"reason": f"High severity {max_sev:.2f} but max trust {max_trust_in_group:.2f} < tau_trust {self.tau_trust}"},
                    max_severity=max_sev,
                    max_trust=max_trust_in_group,
                    primary_conflict_type=max_sev_group.primary_conflict_type,
                    policy_version=self.policy_version,
                    relevant_evidence_ids=max_sev_group.fact_ids
                )
            else:
                return PolicyDecision(
                    action="ABSTAIN_OR_UNCERTAIN",
                    trigger_conditions={"reason": "Second round still lacks trusted evidence"},
                    max_severity=max_sev,
                    max_trust=max_trust_in_group,
                    primary_conflict_type=max_sev_group.primary_conflict_type,
                    policy_version=self.policy_version,
                    relevant_evidence_ids=max_sev_group.fact_ids
                )
                
        # Default fallback if highly trusted facts == 1
        return PolicyDecision(
            action="NORMAL_ANSWER",
            trigger_conditions={"reason": "High severity but only 1 highly trusted fact to rely on"},
            max_severity=max_sev,
            max_trust=max_trust_in_group,
            primary_conflict_type=max_sev_group.primary_conflict_type,
            policy_version=self.policy_version,
            relevant_evidence_ids=max_sev_group.fact_ids
        )

    def _get_max_trust(self, report: ConflictReport) -> float:
        if not report.ranked_evidence:
            return 0.0
        return max([r.trust_score for r in report.ranked_evidence])
