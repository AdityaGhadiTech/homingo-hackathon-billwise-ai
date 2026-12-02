# BillWise AI

BillWise AI is a personal finance workspace for managing bills, subscriptions, uploaded bill documents and cash flow. This package is self-contained and does not modify any existing Git repository or branch.

## Implemented features

- React 19 + Vite frontend with responsive workspace navigation.
- Account registration, login and JWT-protected API routes.
- Per-account isolation for bills, subscriptions, uploads, cash-flow transactions, recovery items, approval requests and audit records.
- Bills: create, list, edit, delete and change status between Pending, Paid and Overdue.
- **Mark as Paid / Mark unpaid:** marking a bill Paid creates one linked Cash Flow expense; changing it back to Pending removes that linked expense. The action records tracking status only and does not transfer money.
- Upload Center: upload text-based PDF, TXT and CSV files, review extracted suggestions in an editable form, then confirm to save a bill. Upload review can be reopened from Recently uploaded.
- Cash Flow: manual income/expense entries, automatically linked expenses for bills marked Paid and subscription renewals explicitly confirmed as paid, transaction history and a six-month summary. A renewal confirmation advances its next renewal date; the latest confirmation can be undone. Linked bill/subscription expenses cannot be deleted directly from the transaction list; use the related record to undo the payment confirmation.
- Subscription records and rule-based insights for possible duplicates and price increases.
- English, Hindi, Marathi and Hinglish interface labels; AI language preference is sent with each chat request, and the assistant is instructed to mirror the user's actual message language. Model quality still depends on the configured LLM.
- Money to Recover: account-scoped recovery records for refunds, cashback, deposits, reimbursements and overpayments. Marking a recovery as Received creates a linked Cash Flow income entry; moving it back to Pending or deleting it reverses that linked entry.
- Waiting Approval: account-scoped approval request queue with Pending, Approved and Rejected decisions. Approval is a recorded human decision only; it does not execute a payment, cancellation or other external action.
- Light and dark themes, with the selected theme persisted in browser local storage.
- Demo mode for previewing the interface.
- Audit events for key account and finance actions.

## Important extraction limits

PDF extraction works for text-based PDFs. It uses pattern-based suggestions, not a trained invoice AI model; always check and correct the suggested provider, title, amount and due date before saving. Scanned-image OCR is not included. CSV/TXT files are accepted, but unusual layouts may need manual correction.

## Requirements

- Python 3.10 or newer (Python 3.14 is supported by the current dependency ranges).
- Node.js 20 or newer and npm.

## Run locally on Windows PowerShell

Open two PowerShell terminals.

### Terminal 1 — backend

```powershell
cd "C:\path\to\BillWise-AI\backend"
py -3.14 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
uvicorn app.main:app --reload
```

If PowerShell blocks activation, run `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` in that terminal, then activate again. Edit `backend/.env` and replace `JWT_SECRET` with a long random value. Keep `.env` private.

Backend URLs: `http://127.0.0.1:8000/`, health `http://127.0.0.1:8000/health`, API docs `http://127.0.0.1:8000/docs`.

### Terminal 2 — frontend

```powershell
cd "C:\path\to\BillWise-AI\frontend"
npm install
Copy-Item .env.example .env
npm run dev
```

Open the local URL printed by Vite (usually `http://localhost:5173`). Keep both terminals running.

## Environment variables

Backend `.env` example:

```env
DATABASE_URL=sqlite:///./billwise.db
JWT_SECRET=replace-with-a-long-random-secret
CORS_ORIGINS=http://localhost:5173,http://127.0.0.1:5173
UPLOAD_DIR=./uploads
MAX_UPLOAD_MB=10
ENVIRONMENT=development
```

Frontend `.env` example:

```env
VITE_API_URL=http://127.0.0.1:8000
```

The backend loads `backend/.env` when launched from the backend folder. SQLite data is created relative to the backend working directory. Uploaded documents are stored in `backend/uploads` by default.

## Run backend regression tests

From the `backend` folder, install the optional test dependencies and run:

```powershell
pip install -r requirements-dev.txt
python -m pytest -q
```

## Authentication in Swagger

Use `POST /auth/register` or `POST /auth/login`. Copy the returned `access_token`, click **Authorize** in `/docs`, paste the token only (without `Bearer `), then authorize.

## Main API routes

- `GET /recoveries`, `POST /recoveries`, `PATCH /recoveries/{id}`, `PATCH /recoveries/{id}/status`, `DELETE /recoveries/{id}`.
- `GET /approvals`, `POST /approvals`, `PATCH /approvals/{id}/decision`.
- `GET /`, `GET /health`
- `POST /auth/register`, `POST /auth/login`, `GET /auth/me`
- `GET/POST /bills`, `PATCH/DELETE /bills/{id}`, `PATCH /bills/{id}/status`
- `GET/POST /subscriptions`, `PATCH/DELETE /subscriptions/{id}`, `POST /subscriptions/{id}/mark-paid`, `POST /subscriptions/{id}/undo-payment`
- `GET /dashboard`, `GET /insights`
- `POST /uploads`, `GET /uploads`, `GET /uploads/{id}`, `POST /uploads/{id}/create-bill`
- `GET/POST /cashflow/transactions`, `DELETE /cashflow/transactions/{id}`, `GET /cashflow/summary`
- `POST /agent/chat` (authenticated, read-only tool-calling agent)
- `GET /audit-logs`

## Security and deployment boundaries

- New passwords are hashed with PBKDF2-HMAC-SHA256 using the Python standard library. Legacy bcrypt password hashes remain verifiable when the bcrypt package is installed. JWT signing uses HS256 and remains compatible with the prior token format.
- The app does not initiate bank transfers or bill payments, connect to banks/email inboxes, send push/email reminders, or process refunds. The current agent is read-only and cannot execute external actions.
- AI Savings currently uses transparent rules. The separate AI Assistant uses an OpenAI-compatible LLM with function/tool calling; it is not a model trained by BillWise AI.
- Before accepting real users, add password reset, email verification, authentication rate limiting, formal database migrations, automated backups, secure object storage, malware scanning, retention controls, HTTPS and independent security review.
- Render/Vercel configuration is provided but is not proof of deployment. Verify provider pricing before provisioning services.
- Never commit `.env`, database files, upload files, `.venv`, `node_modules`, access tokens or real user data.

This is a tested development project bundle, not a certified or production-audited financial service.
