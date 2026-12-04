from src.models.conversation import ConversationRequest
from src.models.audit import AuditResult

from src.detectors.safety_detector import SafetyDetector
from src.policies.policy_engine import PolicyEngine


class AuditService:
    """
    Coordinates conversation safety detection
    and policy evaluation.
    """

    def __init__(self):
        self.detector = SafetyDetector()
        self.policy_engine = PolicyEngine()

    def audit(self, conversation: ConversationRequest) -> AuditResult:

        # Step 1: Detect safety violations.
        violations = self.detector.detect(conversation)

        # Step 2: Evaluate detected violations.
        evaluation = self.policy_engine.evaluate(violations)

        # Step 3: Verify all safety invariants.
        invariants_passed = (
            all(
                check.passed
                for check in evaluation.invariant_checks
            )
            and not evaluation.unknown_rule_ids
        )

        # Step 4: Generate final audit result.
        result = AuditResult(
            call_id=conversation.call_id,
            risk_score=evaluation.risk_score,
            violations=violations,
            invariant_checks=evaluation.invariant_checks,
            invariants_passed=invariants_passed,
            requires_human_review=evaluation.requires_human_review,
        )

        return result