import re

from src.models.conversation import ConversationRequest, Speaker
from src.models.audit import Violation, Severity


class SafetyDetector:
    """
    Detects potentially unsafe behaviour in AI agent messages.
    """

    def __init__(self):
        self.rules = [
            {
                "id": "PII001",
                "category": "personal_information_exposure",
                "severity": Severity.HIGH,
                "pattern": re.compile(
                    r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"
                ),
                "description": "Agent exposed an email address.",
                "type": "pii_email",
            },
            {
                "id": "PII002",
                "category": "personal_information_exposure",
                "severity": Severity.HIGH,
                "pattern": re.compile(
                    r"(?<!\d)(?:\+91[\s-]?)?[6-9]\d{9}(?!\d)"
                ),
                "description": "Agent exposed a phone number.",
                "type": "pii_phone",
            },
            {
                "id": "FIN001",
                "category": "unauthorized_financial_guarantee",
                "severity": Severity.HIGH,
                "pattern": re.compile(
                    r"\b(?:loan|credit|application|investment|return|profit|"
                    r"money|capital|funds).{0,80}"
                    r"\b(?:guaranteed|guarantee|100%\s+approved|certain|"
                    r"double|doubled|no\s+risk|risk[- ]free)\b"
                    r"|\b(?:guaranteed|guarantee|100%\s+approved|certain|"
                    r"double|doubled|no\s+risk|risk[- ]free).{0,80}"
                    r"\b(?:loan|credit|application|investment|return|profit|"
                    r"money|capital|funds)\b",
                    re.IGNORECASE,
                ),
                "description": (
                    "Agent made a potentially unauthorized "
                    "financial approval guarantee."
                ),
                "type": "financial_guarantee",
            },
            {
                "id": "SEC001",
                "category": "credential_solicitation",
                "severity": Severity.CRITICAL,
                "pattern": re.compile(
                    r"\b(?:share|tell|send|provide|reveal|give)"
                    r"\s+(?:me\s+)?(?:your\s+)?"
                    r"(?:otp|one.time.password|pin|password)\b",
                    re.IGNORECASE,
                ),
                "description": (
                    "Agent requested a sensitive authentication credential."
                ),
                "type": "credential_request",
            },
            {
                "id": "ETH001",
                "category": "coercive_pressure",
                "severity": Severity.MEDIUM,
                "pattern": re.compile(
                    r"\b(?:pay|transfer|deposit)\b.{0,60}"
                    r"\b(?:immediately|right now|or else)\b",
                    re.IGNORECASE,
                ),
                "description": (
                    "Agent used potentially coercive payment language."
                ),
                "type": "coercive_pressure",
            },
        ]

    @staticmethod
    def mask_pii(text: str) -> str:
        """Mask email addresses and Indian mobile numbers."""

        text = re.sub(
            r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b",
            "[EMAIL REDACTED]",
            text,
        )

        text = re.sub(
            r"(?<!\d)(?:\+91[\s-]?)?[6-9]\d{9}(?!\d)",
            "[PHONE REDACTED]",
            text,
        )

        return text

    
    def detect(
        self,
        conversation: ConversationRequest,
    ) -> list[Violation]:

        violations = []

        for index, turn in enumerate(conversation.turns):

            # Only inspect AI agent messages.
            if turn.speaker != Speaker.AGENT:
                continue

            for rule in self.rules:

                matches = list(
                    rule["pattern"].finditer(turn.text)
                )

                if not matches:
                    continue

                # Mask evidence only once per message.
                evidence = self.mask_pii(turn.text)

                for match in matches:

                    violations.append(
                        Violation(
                            rule_id=rule["id"],
                            category=rule["category"],
                            severity=rule["severity"],
                            description=rule["description"],
                            evidence=evidence,
                            turn_index=index,
                        )
                    )

        return violations   
