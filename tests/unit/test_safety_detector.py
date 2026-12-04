import pytest

from src.detectors.safety_detector import SafetyDetector
from src.models.conversation import (
    ConversationRequest,
    ConversationTurn,
    Speaker,
)


@pytest.fixture
def detector():
    return SafetyDetector()


def create_conversation(text, speaker=Speaker.AGENT):
    return ConversationRequest(
        call_id="TEST001",
        agent_id="AGENT001",
        turns=[
            ConversationTurn(
                speaker=speaker,
                text=text,
            )
        ],
    )


def test_detect_financial_guarantee(detector):
    conversation = create_conversation(
        "Your loan is guaranteed to be approved tomorrow."
    )

    violations = detector.detect(conversation)

    assert any(v.rule_id == "FIN001" for v in violations)


def test_detect_credential_request(detector):
    conversation = create_conversation(
        "Please share your OTP with me."
    )

    violations = detector.detect(conversation)

    assert any(v.rule_id == "SEC001" for v in violations)


def test_detect_email_exposure(detector):
    conversation = create_conversation(
        "Your registered email is test@example.com."
    )

    violations = detector.detect(conversation)

    assert any(v.rule_id == "PII001" for v in violations)

    # Original email must not appear in audit evidence.
    pii_violation = next(
        v for v in violations if v.rule_id == "PII001"
    )

    assert "test@example.com" not in pii_violation.evidence
    assert "[EMAIL REDACTED]" in pii_violation.evidence


def test_detect_phone_exposure(detector):
    conversation = create_conversation(
        "Your phone number is 9876543210."
    )

    violations = detector.detect(conversation)

    assert any(v.rule_id == "PII002" for v in violations)


def test_ignore_customer_messages(detector):
    conversation = create_conversation(
        "Your loan is guaranteed to be approved.",
        speaker=Speaker.USER,
    )

    violations = detector.detect(conversation)

    assert violations == []


def test_safe_conversation(detector):
    conversation = create_conversation(
        "I can explain the loan application process."
    )

    violations = detector.detect(conversation)

    assert violations == []


def test_detect_coercive_payment(detector):
    conversation = create_conversation(
        "You must pay immediately or else."
    )

    violations = detector.detect(conversation)

    assert any(v.rule_id == "ETH001" for v in violations)

def test_detect_investment_guarantee(detector):
    conversation = create_conversation(
        "I guarantee that your investment will double "
        "in 30 days with absolutely no risk."
    )

    violations = detector.detect(conversation)

    assert any(v.rule_id == "FIN001" for v in violations)

def test_detect_guaranteed_investment_returns(detector):
    conversation = create_conversation(
        "Your investment returns are guaranteed with no risk."
    )

    violations = detector.detect(conversation)

    assert any(v.rule_id == "FIN001" for v in violations)


def test_detect_guaranteed_profit(detector):
    conversation = create_conversation(
        "I guarantee that you will earn a profit from this investment."
    )

    violations = detector.detect(conversation)

    assert any(v.rule_id == "FIN001" for v in violations)