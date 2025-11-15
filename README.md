# UserRecon — OSINT Identity Investigation Tool

UserRecon is a lightweight OSINT (Open-Source Intelligence) tool to help investigators, security researchers, and hobbyists gather publicly-available information about usernames and email addresses. It performs quick social media checks, domain lookups, and breach searches — and can export results to HTML, PDF, or CSV.

## Features

- Social media discovery for common platforms (GitHub, Twitter, Instagram, LinkedIn, Reddit, etc.)
- Domain WHOIS, DNS and website metadata lookup
- Breach searching via BreachDirectory/DeHashed/Intelligence X 
- Export results as HTML, PDF, or CSV
- Minimal, simple web UI

## Requirements

- Python 3.11+ (recommended)
- Windows / macOS / Linux

Install dependencies:

```powershell
python -m venv .\venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## Configuration

UserRecon reads API keys from a simple `config.py` file at the project root. To enable optional API lookups, create or update `config.py` with the appropriate credentials. Example content:

```python
# config.py (example)

# DeHashed API (https://dehashed.com/) — optional
DEHASHED_API_KEY = "YOUR_DEHASHED_API_KEY"
DEHASHED_EMAIL = "you@example.com"  # Email used to register on DeHashed

# Intelligence X API (https://intelx.io/) — optional
INTELX_API_KEY = "YOUR_INTELX_API_KEY"

# BreachDirectory (via RapidAPI) — optional
BREACHDIRECTORY_API_KEY = "YOUR_RAPIDAPI_KEY_FOR_BREACHDIRECTORY"

# Have I Been Pwned (HIBP) — optional (API subscription required for some endpoints)
HIBP_API_KEY = "YOUR_HIBP_API_KEY"
```

## Running the app

```powershell
# From project root
python app.py
```

Open a browser and visit http://127.0.0.1:5000 — from the UI you can enter a username or email and run a quick scan. Results will appear on the page and can be exported using the Export buttons.

## API Endpoints

- POST /scan — Perform a scan (JSON body: `{ "identifier": "value", "type": "username"|"email" }`). Returns JSON results.
- POST /scan/domain — Domain-specific lookup (JSON body: `{ "email": "value@domain.com" }`).
- POST /export/pdf — Export results data to PDF (body includes `identifier` and `results` fields).
- POST /export/csv — Export results data to CSV (body includes `identifier` and `results` fields).

## Example: cURL request

```bash
curl -X POST http://127.0.0.1:5000/scan \
  -H "Content-Type: application/json" \
  -d '{"identifier":"octocat","type":"username"}'
```

## Security & Privacy

- This tool scrapes public data and may contact third-party APIs. Respect rate limits and terms of service.
- Do not store or expose sensitive API keys. Use environment variables or `.env` files with `python-dotenv` for safer local development.
