\# VoiceGuard AI — Yubi Engineering Campus Challenge



\*\*Problem 4: AI Voice Agent Safety \& Invariant Verification\*\*



\*\*Candidate Name:\*\* Navya Srivastava

\*\*College Register Number:\*\* 23BCE10582  

\*\*Project:\*\* VoiceGuard AI



\## 1. Problem Definition



AI voice agents can produce unsafe responses, expose personal information, make unauthorized financial claims, or request sensitive credentials. VoiceGuard AI addresses this problem by automatically auditing conversation transcripts, detecting potential safety violations, evaluating invariants, and flagging risky calls for human review.



\## 2. Solution Approach with Use Case



The system accepts a conversation containing user and agent turns. It scans agent responses for predefined safety violations, calculates a risk score, evaluates policy invariants, and generates an audit result.



For example, if an agent asks a customer to share an OTP, the system detects a credential-safety violation, increases the risk score, marks the relevant invariant as failed, and recommends human review.



\## 3. User Interface Design



The application exposes REST APIs through FastAPI. Swagger UI provides interactive API documentation at `/docs`, allowing users to submit conversations, inspect audit results, and retrieve statistics.



\## 4. System Architecture and Technical Approach



The project uses a modular Python architecture:



\- \*\*Models:\*\* Pydantic models validate conversation requests and audit results.

\- \*\*Safety Detector:\*\* Identifies email exposure, phone-number exposure, financial guarantees, credential solicitation, and coercive payment pressure.

\- \*\*Policy Engine:\*\* Calculates risk scores, evaluates invariants, and determines whether human review is required.

\- \*\*Audit Service:\*\* Coordinates detection and policy evaluation.

\- \*\*SQLite Storage:\*\* Persists audit results.

\- \*\*FastAPI:\*\* Exposes health, audit, retrieval, and statistics endpoints.



\## 5. Invariants, Concurrency and Edge Conditions



The system evaluates safety invariants covering PII exposure, financial claims, credential safety, and conversation integrity. Violations contribute to risk scoring, and failed invariants can trigger human review.



Risk scores are capped at 100. Unknown rule identifiers are treated conservatively and require review. SQLite transactions handle commits, rollbacks, and connection cleanup.



Unit and integration tests cover detection rules, policy evaluation, service behavior, API endpoints, and edge cases.



\## 6. Empirical Benchmarks and Performance Metrics



Local benchmark runs processed 1,000 requests successfully.



\- \*\*Sequential:\*\* Approximately 11.83 seconds, with 84.52 requests per second.

\- \*\*Concurrent (25 workers):\*\* Approximately 6.08 seconds, with 164.53 requests per second in one observed run.

\- \*\*Automated tests:\*\* 32 passed.



Results vary between runs and depend on the local environment. The benchmarks use an in-process FastAPI test client and do not represent production network performance.



\## 7. Trade-Off Analysis and Scalability Limits



Rule-based detection is explainable, lightweight, and does not require external model services. However, keyword and pattern matching can produce false positives or miss context-dependent violations.



SQLite simplifies local persistence but may become a bottleneck under sustained high concurrency. Larger deployments could use a production database, distributed processing, configurable policies, and contextual ML-based detection.



The current benchmark is an initial performance evaluation, not proof of production readiness for 100,000 daily calls.



\## 8. AI Assistance Audit Log



AI assistance was used for development guidance, code debugging, test-case design, documentation drafting, and performance-analysis support. Generated suggestions were reviewed and tested during implementation. The final submission should reflect the candidate's own understanding and verification of the code.

