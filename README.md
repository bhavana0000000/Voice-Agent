VoiceGuard – AI Voice Agent Safety Auditor

Overview
VoiceGuard is a Python-based safety auditing system that analyzes AI voice-agent transcripts to identify potential safety, privacy and policy violations.

It combines rule-based detection with optional AI semantic detection and classifies calls as PASS, REVIEW or BLOCK.

Features
- Automated transcript auditing
- Configurable safety policies
- Privacy and PII detection
- Optional AI semantic detection using Hugging Face
- Risk scoring and classification
- Streamlit dashboard
- JSON and CSV report downloads

Technologies
Python · Streamlit · Pandas · PyTorch · Hugging Face Transformers · Docker

Project Structure
VoiceGuard/
├── app.py
├── src/
├── policies/
├── tests/
├── data/
├── reports/
├── requirements.txt
├── requirements-lock.txt
├── Dockerfile
├── docker-compose.yml
├── README.md
└── SUBMISSION.md

Run Locally

Create and activate a virtual environment, then install dependencies:
python -m venv .venv
# Windows PowerShell
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt

Start the dashboard:
streamlit run app.py

Open http://localhost:8501.

Run with Docker:
Build and start the application:
docker compose up --build


Open http://localhost:8501 in your browser. Keep the terminal running while using the dashboard.

Stop the application:
docker compose down

Run Tests
python -m unittest discover -s tests -v

Challenge
AI Voice Agent Safety & Invariant Verification.
