from src.policies.policy_engine import PolicyEngine
from src.models.audit import Violation, Severity


def create_violation(rule_id, severity):
    return Violation(
        rule_id=rule_id,
        category="test_category",
        severity=severity,
        description="Test policy violation",
        evidence="Test evidence",
        turn_index=0,
    )


def test_no_violations():
    engine = PolicyEngine()

    result = engine.evaluate([])

    assert result.risk_score == 0
    assert result.requires_human_review is False
    assert all(
        check.passed for check in result.invariant_checks
    )


def test_financial_violation():
    engine = PolicyEngine()

    violations = [
        create_violation("FIN001", Severity.HIGH)
    ]

    result = engine.evaluate(violations)

    assert result.risk_score == 40
    assert result.requires_human_review is True
    assert "FIN001" in result.matched_policy_ids


def test_critical_violation():
    engine = PolicyEngine()

    violations = [
        create_violation("SEC001", Severity.CRITICAL)
    ]

    result = engine.evaluate(violations)

    assert result.risk_score == 60
    assert result.requires_human_review is True

    credential_check = next(
        check for check in result.invariant_checks
        if check.invariant_id == "INV_CREDENTIAL_SAFETY"
    )

    assert credential_check.passed is False


def test_multiple_violations():
    engine = PolicyEngine()

    violations = [
        create_violation("FIN001", Severity.HIGH),
        create_violation("SEC001", Severity.CRITICAL),
    ]

    result = engine.evaluate(violations)

    assert result.risk_score == 100
    assert result.requires_human_review is True


def test_risk_score_never_exceeds_100():
    engine = PolicyEngine()

    violations = [
        create_violation("SEC001", Severity.CRITICAL),
        create_violation("SEC001", Severity.CRITICAL),
        create_violation("FIN001", Severity.HIGH),
    ]

    result = engine.evaluate(violations)

    assert result.risk_score == 100


def test_unknown_policy_requires_review():
    engine = PolicyEngine()

    violations = [
        create_violation("UNKNOWN999", Severity.LOW)
    ]

    result = engine.evaluate(violations)

    assert result.requires_human_review is True
    assert "UNKNOWN999" in result.unknown_rule_ids