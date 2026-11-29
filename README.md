# BillWise AI

BillWise AI is a local-first personal bills, subscriptions and deadlines manager. This package is self-contained and does not modify any existing Git repository or branch.

## Included

- Responsive React + Vite website with a clean light interface
- Registration, login and persistent SQLite-backed user accounts
- Upload-first workspace after sign-in
- Upload Center, Dashboard, Bills, Subscriptions, Money to Recover, Waiting Approval, Deadlines, AI Savings, Notifications and Settings screens
- English, Hindi and Marathi interface labels
- JWT-protected API routes and per-user bill/subscription/upload records
- PDF/TXT/CSV text extraction; image files are saved and flagged for review (OCR is not included)
- Rule-based savings checks for subscription price increases and possible duplicate service records
- Demo mode to preview the interface without creating an account

## Requirements

- Python 3.10 or newer (Python 3.14 is supported by the dependency ranges)
- Node.js 20 or newer and npm

## Run on Windows PowerShell

Open **two PowerShell terminals**.

### Terminal 1 — backend

```powershell
cd "C:\path\to\BillWise-AI\backend"
py -3.14 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
uvicorn app.main:app --reload
```

If you use another Python version, replace `-3.14` with the installed version, or use `python -m venv .venv`. If PowerShell blocks activation, run this once in that terminal: `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass`, then activate again.

Backend URLs:
- Website API: http://127.0.0.1:8000/
- Health: http://127.0.0.1:8000/health
- API docs: http://127.0.0.1:8000/docs

### Terminal 2 — frontend

```powershell
cd "C:\path\to\BillWise-AI\frontend"
npm install
npm run dev
```

Open the local URL printed by Vite (usually http://localhost:5173). Keep both terminals running while using the website.

## Configuration

Copy `.env.example` to `.env` in the project root and replace the JWT secret with a long random value before using anything beyond local testing. The app loads this file automatically. The default database is `backend/billwise.db` when the backend is launched from its folder. Uploads are stored under `backend/uploads`.

Example `.env` values:

```env
JWT_SECRET=replace-with-a-long-random-secret
DATABASE_URL=sqlite:///./billwise.db
UPLOAD_DIR=./uploads
MAX_UPLOAD_MB=10
```

## Authentication in Swagger

The login endpoint accepts JSON containing `email` and `password`. Swagger authorization is configured as **HTTP Bearer** to match the access token returned by `/auth/login` and `/auth/register`. After logging in, copy `access_token`, click **Authorize**, paste the token only (without typing `Bearer `), and authorize.

## API overview

- `GET /`, `GET /health`
- `POST /auth/register`, `POST /auth/login`, `GET /auth/me`
- `GET/POST /bills`
- `GET/POST /subscriptions`
- `GET /dashboard`, `GET /insights`
- `POST /uploads`, `GET /uploads`

## Important product boundaries

- This starter does not initiate payments, connect to banks/email inboxes, automatically recover refunds, or send push/email reminders. Money to Recover and Waiting Approval currently provide tracking/information UI, not a live claims or payment workflow.
- AI Savings currently uses transparent backend rules, not a hosted generative AI model.
- PDF/TXT/CSV text is extracted on upload. Images are stored and marked for review; OCR is not implemented.
- Uploaded files are stored locally. Before public deployment, add private object storage, malware scanning, retention controls, HTTPS, rate limiting, stronger account controls and production database backups.
- Never commit `.env`, database files, upload files, access tokens or real user data.

This is a runnable local project starter, not a production financial service.
