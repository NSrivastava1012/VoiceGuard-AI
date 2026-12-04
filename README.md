\# VoiceGuard AI



\*\*AI Voice Agent Safety \& Invariant Verification\*\*



VoiceGuard AI is a rule-based auditing system designed to inspect AI voice-agent conversations, identify potentially unsafe agent responses, evaluate safety invariants, and store audit results for review.



\## Key Features



\- Detects potential exposure of email addresses and Indian phone numbers.

\- Identifies potentially unauthorized financial guarantees.

\- Detects requests for sensitive credentials and OTPs.

\- Flags coercive payment pressure.

\- Calculates a risk score based on detected violations.

\- Evaluates safety invariants and flags conversations requiring human review.

\- Stores audit results in SQLite.

\- Provides REST API endpoints through FastAPI.



\## Technology Stack



\- Python 3.12

\- FastAPI

\- Pydantic

\- SQLite

\- Pytest

\- HTTPX

\- Uvicorn



\## Project Structure



```text

VoiceGuard-AI/

├── src/

│   ├── api/

│   ├── core/

│   ├── detectors/

│   ├── models/

│   ├── policies/

│   ├── services/

│   └── storage/

├── tests/

│   ├── unit/

│   └── integration/

├── scripts/

├── benchmarks/

├── data/

├── requirements.txt

└── README.md

```



\## Setup and Installation



\### 1. Clone the repository



```powershell

git clone https://github.com/NSrivastava1012/VoiceGuard-AI

cd VoiceGuard-AI

```



\### 2. Create and activate a virtual environment



```powershell

python -m venv venv

.\\venv\\Scripts\\Activate.ps1

```



\### 3. Install dependencies



```powershell

python -m pip install -r requirements.txt

```



\## Run the Application



Start the FastAPI server:



```powershell

python -m uvicorn src.main:app --reload

```



The API will be available at:



\- API base URL: `http://127.0.0.1:8000`

\- Interactive API documentation: `http://127.0.0.1:8000/docs`

\- Health check: `http://127.0.0.1:8000/health`



\## API Endpoints



| Method | Endpoint | Description |

|---|---|---|

| GET | `/health` | Checks service health |

| POST | `/audit` | Audits a conversation |

| GET | `/audit/{call\_id}` | Retrieves an audit result |

| GET | `/stats` | Retrieves audit statistics |



\## Run Tests



Execute the automated test suite:



```powershell

python -m pytest -v

```



The tests cover data models, safety detection, policy evaluation, audit services, and API integration.



\## Benchmarking



Run the sequential benchmark:



```powershell

python -m scripts.benchmark --requests 1000

```



Run the concurrent benchmark:



```powershell

python -m scripts.benchmark\_concurrent --requests 1000 --workers 

