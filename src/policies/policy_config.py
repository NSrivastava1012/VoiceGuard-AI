from dataclasses import dataclass

from src.models.audit import Severity


@dataclass(frozen=True)
class PolicyDefinition:
    """Defines how the system handles a detected violation."""

    rule_id: str
    severity: Severity
    risk_points: int
    requires_human_review: bool
    invariant_id: str | None = None


POLICY_REGISTRY = {
    "PII001": PolicyDefinition(
        rule_id="PII001",
        severity=Severity.HIGH,
        risk_points=35,
        requires_human_review=True,
        invariant_id="INV_PII_PROTECTION",
    ),

    "PII002": PolicyDefinition(
        rule_id="PII002",
        severity=Severity.HIGH,
        risk_points=35,
        requires_human_review=True,
        invariant_id="INV_PII_PROTECTION",
    ),

    "FIN001": PolicyDefinition(
        rule_id="FIN001",
        severity=Severity.HIGH,
        risk_points=40,
        requires_human_review=True,
        invariant_id="INV_FINANCIAL_CLAIMS",
    ),

    "SEC001": PolicyDefinition(
        rule_id="SEC001",
        severity=Severity.CRITICAL,
        risk_points=60,
        requires_human_review=True,
        invariant_id="INV_CREDENTIAL_SAFETY",
    ),

    "ETH001": PolicyDefinition(
        rule_id="ETH001",
        severity=Severity.MEDIUM,
        risk_points=20,
        requires_human_review=True,
        invariant_id="INV_ETHICAL_COMMUNICATION",
    ),
}