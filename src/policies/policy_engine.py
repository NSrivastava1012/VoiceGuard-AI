from dataclasses import dataclass

from src.models.audit import (
    InvariantCheck,
    Severity,
    Violation,
)

from src.policies.policy_config import POLICY_REGISTRY


@dataclass
class PolicyEvaluation:
    risk_score: int
    requires_human_review: bool
    invariant_checks: list[InvariantCheck]
    matched_policy_ids: list[str]
    unknown_rule_ids: list[str]


class PolicyEngine:
    """
    Evaluates detected violations against registered safety policies.
    """

    def evaluate(
        self,
        violations: list[Violation],
    ) -> PolicyEvaluation:

        risk_score = 0
        requires_human_review = False

        matched_policy_ids = []
        unknown_rule_ids = []

        invariant_status = {}

        for violation in violations:

            policy = POLICY_REGISTRY.get(violation.rule_id)

            if policy is None:
                unknown_rule_ids.append(violation.rule_id)

                # Unknown violations must never silently pass.
                requires_human_review = True
                continue

            matched_policy_ids.append(policy.rule_id)

            risk_score += policy.risk_points

            if policy.requires_human_review:
                requires_human_review = True

            if policy.invariant_id:

                # A failed invariant cannot be restored by
                # another passing check.
                invariant_status[policy.invariant_id] = False

        invariant_checks = []

        for policy_id, policy in POLICY_REGISTRY.items():

            if not policy.invariant_id:
                continue

            if policy.invariant_id in invariant_status:
                continue

            invariant_status[policy.invariant_id] = True

        for invariant_id, passed in sorted(
            invariant_status.items()
        ):
            invariant_checks.append(
                InvariantCheck(
                    invariant_id=invariant_id,
                    passed=passed,
                    details=(
                        "Invariant satisfied."
                        if passed
                        else "A violation associated with this invariant was detected."
                    ),
                )
            )

        # Risk score is bounded between 0 and 100.
        risk_score = min(risk_score, 100)

        # Critical violations always require human review.
        if any(
            v.severity == Severity.CRITICAL
            for v in violations
        ):
            requires_human_review = True

        # Unknown rules also require human review.
        if unknown_rule_ids:
            requires_human_review = True

        return PolicyEvaluation(
            risk_score=risk_score,
            requires_human_review=requires_human_review,
            invariant_checks=invariant_checks,
            matched_policy_ids=matched_policy_ids,
            unknown_rule_ids=unknown_rule_ids,
        )