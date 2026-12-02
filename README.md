<div align="center">

# 💸 BillWise AI

### Your Money. Your Clarity. Your Control.

**An AI-powered personal finance workspace to track bills, manage subscriptions, understand cash flow, and stay on top of your money.**

<br/>

![Project](https://img.shields.io/badge/Project-BillWise%20AI-6C63FF?style=for-the-badge)
![Status](https://img.shields.io/badge/Status-Development%20%2F%20Review-orange?style=for-the-badge)
![AI](https://img.shields.io/badge/AI-Multilingual-00A896?style=for-the-badge)

<br/>

*Built with React, FastAPI, Python, and an optional local or hosted AI model.*

</div>

---

## ✨ About the Project

BillWise AI is a personal finance management platform designed to make everyday money management simpler and more organized.

Instead of jumping between notes, spreadsheets, reminders, and different finance apps, users can manage important financial information from one workspace.

From tracking upcoming bills and subscription renewals to reviewing income, expenses, and money expected back, BillWise AI aims to give users a clearer picture of their finances.

Its AI-powered financial assistant can answer questions about the signed-in user's financial records using read-only tools. The assistant is designed to respond in **English, Hindi, Marathi, and Hinglish**, following the language of the latest user message.

> **Project stage:** This repository represents a development/review build. Complete the testing and deployment checklist before treating it as a production release.

---

## 🚀 What Can You Do With BillWise AI?

<table>
<tr>
<td width="50%" valign="top">

### 📊 Finance Dashboard
Get a central view of key financial information and summaries.

### 🧾 Bill Management
Create and manage bills, monitor due dates, and track Pending, Paid, and Overdue statuses.

### 🔁 Subscription Tracker
Keep subscription amounts and renewal dates organized. Review price changes and possible duplicates.

### 💰 Cash Flow
Record income and expenses and review cash-flow summaries.

</td>
<td width="50%" valign="top">

### 📂 Smart Upload Center
Upload supported PDF, TXT, and CSV documents, extract suggested bill details, and review them before creating a bill.

### ↩️ Money to Recover
Track refunds, reimbursements, deposits, and other amounts expected back.

### 🕒 Waiting Approval
Create approval requests and record Pending, Approved, or Rejected decisions.

### 🤖 AI Financial Assistant
Ask questions about your finance records with an LLM-powered assistant and read-only finance tools.

</td>
</tr>
</table>

### 🌙 A little more

- Light and dark themes.
- JWT-based user authentication.
- Account-scoped financial records.
- Audit log support.
- Local AI inference through Ollama, or a hosted OpenAI-compatible provider.

---

## 🧠 Meet the AI Assistant

BillWise AI includes an AI assistant that can help users understand their own recorded financial information.

**Designed language behavior**

| User writes in | Assistant should respond in |
|---|---|
| English | English |
| हिंदी | हिंदी |
| मराठी | मराठी |
| Hinglish | Hinglish |

**What it can help with**
- Summarizing bills and upcoming payments.
- Reviewing subscription information.
- Understanding income, expenses, and cash flow.
- Answering questions using the available read-only finance tools.

**Important:** The assistant does not initiate payments, transfer funds, cancel subscriptions, or perform external financial actions. Its response quality depends on the selected model and provider.

---

## 🧑‍💻 The Team Behind BillWise AI

A collaborative project built through separate development and contribution areas.

<table>
<tr>
<th align="left">Team Member</th>
<th align="left">Role / Contribution Area</th>
<th align="left">Branch</th>
</tr>
<tr>
<td><strong>Aditya Ghadi</strong><br/>Project Lead</td>
<td>
<ul>
<li>Backend development and API integration</li>
<li>AI assistant and agent implementation</li>
<li>Database and application architecture</li>
<li>Core system integration</li>
</ul>
</td>
<td><code>aditya-core-agent</code></td>
</tr>
<tr>
<td><strong>Swarupa Thopate</strong></td>
<td>
<ul>
<li>Testing and quality assurance</li>
<li>Research and validation</li>
<li>Project documentation</li>
<li>Test planning and supporting project work</li>
</ul>
</td>
<td><code>swarupa-data-tests-docs</code></td>
</tr>
</table>

*The contribution areas above reflect the team's assigned workstreams and branch responsibilities.*

---

## 🛠️ Tech Stack

<div align="center">

| Frontend | Backend | Data & AI |
|:---:|:---:|:---:|
| React 19 | Python | SQLite |
| Vite 6 | FastAPI | PostgreSQL-compatible |
| JavaScript | SQLAlchemy | OpenAI-compatible API |
| CSS | Pydantic | Ollama |
| Recharts | Uvicorn | LLM tool calling |

</div>

**Additional tools:** JWT authentication, password hashing, pytest, pypdf, Lucide React.

---

## 🏗️ How It Fits Together

```text
                    ┌────────────────────────┐
                    │      User / Browser   │
                    └───────────┬────────────┘
                                │
                                ▼
                    ┌────────────────────────┐
                    │   React + Vite UI      │
                    └───────────┬────────────┘
                                │ HTTP + JWT
                                ▼
                    ┌────────────────────────┐
                    │     FastAPI Backend    │
                    └───────────┬────────────┘
                                │
              ┌─────────────────┼──────────────────┐
              ▼                 ▼                  ▼
       ┌─────────────┐  ┌──────────────┐   ┌────────────────┐
       │ Finance APIs│  │ Auth & Users │   │ AI Assistant   │
       └──────┬──────┘  └──────────────┘   └───────┬────────┘
              │                                    │
              ▼                                    ▼
       ┌─────────────┐                    ┌────────────────┐
       │ SQLAlchemy  │                    │ Read-only tools│
       └──────┬──────┘                    └───────┬────────┘
              │                                    │
              ▼                                    ▼
       ┌─────────────┐                    ┌────────────────┐
       │ SQLite /    │                    │ Ollama /       │
       │ PostgreSQL  │                    │ Hosted LLM API │
       └─────────────┘                    └────────────────┘
```

---

## 📁 Project Structure

```text
BillWise-AI/
│
├── backend/
│   ├── app/
│   │   ├── agent.py          # AI assistant and tool-calling logic
│   │   ├── database.py       # Database connection and setup
│   │   ├── main.py           # FastAPI application and routes
│   │   ├── models.py         # SQLAlchemy models
│   │   ├── schemas.py        # Pydantic schemas
│   │   └── security.py       # Authentication and security helpers
│   ├── tests/                # Backend tests
│   ├── uploads/              # Uploaded document storage
│   ├── requirements.txt
│   └── .env.example
│
├── frontend/
│   ├── src/
│   │   ├── App.jsx
│   │   ├── main.jsx
│   │   ├── styles.css
│   │   └── logo.svg
│   ├── package.json
│   ├── package-lock.json
│   ├── vercel.json
│   └── .env.example
│
├── .env.example
├── DEPLOYMENT.md
├── VERIFICATION.md
├── CHANGELOG_2026-12-01.md
├── render.yaml
└── README.md
```

---

## ⚙️ Getting Started

### Prerequisites

Make sure you have installed:

- **Python 3.10+**
- **Node.js 20+**
- **npm**
- **Git** (if cloning the repository)
- **Ollama** or access to an OpenAI-compatible model provider (for AI features)

### 1. Get the project

```bash
git clone <your-repository-url>
cd BillWise-AI
```

Or download and extract the project ZIP, then open a terminal in the extracted folder.

### 2. Start the backend

Open PowerShell in the project folder:

```powershell
cd backend
py -3.14 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
```

If PowerShell blocks activation:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

Configure `backend/.env`, then run:

```powershell
uvicorn app.main:app --reload
```

Backend endpoints:

- API: `http://127.0.0.1:8000`
- Health: `http://127.0.0.1:8000/health`
- API documentation: `http://127.0.0.1:8000/docs`

### 3. Start the frontend

Open a **second** PowerShell terminal:

```powershell
cd frontend
npm install
Copy-Item .env.example .env
npm run dev
```

Set the frontend API URL in `frontend/.env`:

```env
VITE_API_URL=http://127.0.0.1:8000
```

Open the local URL printed by Vite, usually `http://localhost:5173`.

---

## 🔐 Environment Variables

### Backend

Create `backend/.env` from `backend/.env.example`.

Common settings include:

| Variable | Description |
|---|---|
| `DATABASE_URL` | Database connection URL |
| `JWT_SECRET` | Secret used to sign authentication tokens |
| `CORS_ORIGINS` | Allowed frontend origins |
| `UPLOAD_DIR` | Uploaded document storage directory |
| `MAX_UPLOAD_MB` | Maximum upload size |
| `ENVIRONMENT` | Runtime environment |
| `OPENAI_API_KEY` | Provider API key |
| `OPENAI_BASE_URL` | OpenAI-compatible API base URL |
| `OPENAI_MODEL` | Model identifier |

Example local setup:

```env
DATABASE_URL=sqlite:///./billwise.db
JWT_SECRET=replace-with-a-long-random-secret
CORS_ORIGINS=http://localhost:5173,http://127.0.0.1:5173
UPLOAD_DIR=./uploads
MAX_UPLOAD_MB=10
ENVIRONMENT=development

OPENAI_API_KEY=
OPENAI_BASE_URL=https://api.openai.com/v1
OPENAI_MODEL=gpt-4o-mini
```

Never commit real secrets or `.env` files.

---

## 🤖 Configure the AI Model

### Option A — Ollama (Local)

Configure Ollama and download a model:

```powershell
ollama pull llama3.2:3b
ollama list
```

Set these values in `backend/.env`:

```env
OPENAI_API_KEY=ollama
OPENAI_BASE_URL=http://127.0.0.1:11434/v1
OPENAI_MODEL=llama3.2:3b
```

Check that Ollama is reachable:

```powershell
Invoke-RestMethod http://127.0.0.1:11434/v1/models
```

Restart the backend after changing `.env`.

### Option B — Hosted API

For the OpenAI API, for example:

```env
OPENAI_API_KEY=your_api_key
OPENAI_BASE_URL=https://api.openai.com/v1
OPENAI_MODEL=gpt-4o-mini
```

A ChatGPT subscription and API usage billing are separate.

---

## 🔄 Key Finance Workflows

| Workflow | What happens |
|---|---|
| Bill marked Paid | A linked expense is recorded in Cash Flow |
| Subscription renewal marked Paid | A linked expense is recorded and the renewal date advances |
| Recovery marked Received | A linked income transaction is recorded |
| Approval marked Approved / Rejected | The decision is saved; no payment or external action occurs |
| Uploaded bill reviewed | User can correct extracted details before creating a bill |

**Please note:** These are tracking and record-keeping workflows. BillWise AI does not directly pay bills, move funds, process refunds, or execute approval actions.

---

## 🧪 Testing Before Release

From the backend directory:

```powershell
pip install -r requirements-dev.txt
python -m pytest -q
```

Also complete these checks before production:

- [ ] Backend tests pass.
- [ ] Frontend production build succeeds (`npm run build`).
- [ ] Registration and login work.
- [ ] User data remains isolated between accounts.
- [ ] Bills, subscriptions and Cash Flow work end to end.
- [ ] Upload extraction and manual review work.
- [ ] Recovery and approval workflows work as expected.
- [ ] AI tool calls return correct information.
- [ ] English, Hindi, Marathi and Hinglish responses are tested live.
- [ ] Dark theme and responsive layouts are checked.
- [ ] Hosted database and file persistence are verified.

See [`VERIFICATION.md`](VERIFICATION.md) for the checks recorded for this package and the outstanding verification items.

---

## 🌐 Deployment

The repository includes deployment configuration for a possible setup using:

- **Frontend:** Vercel (`frontend` as the project root).
- **Backend:** Render (`backend` as the service root).
- **Database:** Managed PostgreSQL.
- **Uploads:** Durable, access-controlled persistent storage.

Read [`DEPLOYMENT.md`](DEPLOYMENT.md) before deploying. Configure environment variables and CORS for the actual production domains. Deployment configuration does not mean the app has already been deployed or production-audited.

---

## 🛡️ Security & Responsible Use

- Keep API keys, JWT secrets, `.env` files and database files private.
- Use HTTPS and strong secrets in production.
- Restrict CORS to trusted frontend origins.
- Protect uploaded documents and user financial records.
- Back up the production database.
- Review all extracted document information before saving it.
- Treat AI output as assistance, not professional financial advice.

**Current boundaries:** No bank connectivity, payment processing, automated bill payments, refund processing, email sending or external financial execution is provided by the application.

---

## ⚠️ Known Limitations

- Scanned/image-only PDFs are not processed with OCR.
- Document extraction is pattern-based and may need manual correction.
- AI response quality depends on the selected model and provider.
- Live AI behavior, hosted persistence, and complete browser workflows must be tested in the target deployment environment.
- The application is a finance-management aid, not a certified financial service.

---

## 🌱 Development Branch Workflow

The team uses separate workstreams before final integration:

```text
aditya-core-agent ───────────┐
                             ├──► review ───► main ───► Production
swarupa-data-tests-docs ─────┘
```

1. Team members develop and commit work on their assigned branches.
2. Bring the latest approved work into `review`.
3. Resolve conflicts and test the integrated project.
4. Fix issues and repeat the verification steps.
5. Create a pull request from `review` to `main`.
6. Merge and deploy only after the release checks pass.

Keep `.env`, `.venv`, `node_modules`, local databases, private uploads and generated secrets out of Git.

---

## 📌 Project Documents

- [`DEPLOYMENT.md`](DEPLOYMENT.md) — deployment setup and configuration.
- [`VERIFICATION.md`](VERIFICATION.md) — checks performed and checks remaining.
- [`CHANGELOG_2026-12-01.md`](CHANGELOG_2026-12-01.md) — recorded update notes.

---

<div align="center">

### 💜 Built to make personal finance feel a little simpler.

**BillWise AI — Track smarter. Understand better. Stay in control.**

<sub>Made with dedication by the BillWise AI team.</sub>

</div><div align="center">

# 💸 BillWise AI

### Your Money. Your Clarity. Your Control.

**An AI-powered personal finance workspace to track bills, manage subscriptions, understand cash flow, and stay on top of your money.**

<br/>

![Project](https://img.shields.io/badge/Project-BillWise%20AI-6C63FF?style=for-the-badge)
![Status](https://img.shields.io/badge/Status-Development%20%2F%20Review-orange?style=for-the-badge)
![AI](https://img.shields.io/badge/AI-Multilingual-00A896?style=for-the-badge)

<br/>

*Built with React, FastAPI, Python, and an optional local or hosted AI model.*

</div>

---

## ✨ About the Project

BillWise AI is a personal finance management platform designed to make everyday money management simpler and more organized.

Instead of jumping between notes, spreadsheets, reminders, and different finance apps, users can manage important financial information from one workspace.

From tracking upcoming bills and subscription renewals to reviewing income, expenses, and money expected back, BillWise AI aims to give users a clearer picture of their finances.

Its AI-powered financial assistant can answer questions about the signed-in user's financial records using read-only tools. The assistant is designed to respond in **English, Hindi, Marathi, and Hinglish**, following the language of the latest user message.

> **Project stage:** This repository represents a development/review build. Complete the testing and deployment checklist before treating it as a production release.

---

## 🚀 What Can You Do With BillWise AI?

<table>
<tr>
<td width="50%" valign="top">

### 📊 Finance Dashboard
Get a central view of key financial information and summaries.

### 🧾 Bill Management
Create and manage bills, monitor due dates, and track Pending, Paid, and Overdue statuses.

### 🔁 Subscription Tracker
Keep subscription amounts and renewal dates organized. Review price changes and possible duplicates.

### 💰 Cash Flow
Record income and expenses and review cash-flow summaries.

</td>
<td width="50%" valign="top">

### 📂 Smart Upload Center
Upload supported PDF, TXT, and CSV documents, extract suggested bill details, and review them before creating a bill.

### ↩️ Money to Recover
Track refunds, reimbursements, deposits, and other amounts expected back.

### 🕒 Waiting Approval
Create approval requests and record Pending, Approved, or Rejected decisions.

### 🤖 AI Financial Assistant
Ask questions about your finance records with an LLM-powered assistant and read-only finance tools.

</td>
</tr>
</table>

### 🌙 A little more

- Light and dark themes.
- JWT-based user authentication.
- Account-scoped financial records.
- Audit log support.
- Local AI inference through Ollama, or a hosted OpenAI-compatible provider.

---

## 🧠 Meet the AI Assistant

BillWise AI includes an AI assistant that can help users understand their own recorded financial information.

**Designed language behavior**

| User writes in | Assistant should respond in |
|---|---|
| English | English |
| हिंदी | हिंदी |
| मराठी | मराठी |
| Hinglish | Hinglish |

**What it can help with**
- Summarizing bills and upcoming payments.
- Reviewing subscription information.
- Understanding income, expenses, and cash flow.
- Answering questions using the available read-only finance tools.

**Important:** The assistant does not initiate payments, transfer funds, cancel subscriptions, or perform external financial actions. Its response quality depends on the selected model and provider.

---

## 🧑‍💻 The Team Behind BillWise AI

A collaborative project built through separate development and contribution areas.

<table>
<tr>
<th align="left">Team Member</th>
<th align="left">Role / Contribution Area</th>
<th align="left">Branch</th>
</tr>
<tr>
<td><strong>Aditya Ghadi</strong><br/>Project Lead</td>
<td>
<ul>
<li>Backend development and API integration</li>
<li>AI assistant and agent implementation</li>
<li>Database and application architecture</li>
<li>Core system integration</li>
</ul>
</td>
<td><code>aditya-core-agent</code></td>
</tr>
<tr>
<td><strong>Swarupa</strong></td>
<td>
<ul>
<li>Testing and quality assurance</li>
<li>Research and validation</li>
<li>Project documentation</li>
<li>Test planning and supporting project work</li>
</ul>
</td>
<td><code>swarupa-data-tests-docs</code></td>
</tr>
</table>

*The contribution areas above reflect the team's assigned workstreams and branch responsibilities.*

---

## 🛠️ Tech Stack

<div align="center">

| Frontend | Backend | Data & AI |
|:---:|:---:|:---:|
| React 19 | Python | SQLite |
| Vite 6 | FastAPI | PostgreSQL-compatible |
| JavaScript | SQLAlchemy | OpenAI-compatible API |
| CSS | Pydantic | Ollama |
| Recharts | Uvicorn | LLM tool calling |

</div>

**Additional tools:** JWT authentication, password hashing, pytest, pypdf, Lucide React.

---

## 🏗️ How It Fits Together

```text
                    ┌────────────────────────┐
                    │      User / Browser   │
                    └───────────┬────────────┘
                                │
                                ▼
                    ┌────────────────────────┐
                    │   React + Vite UI      │
                    └───────────┬────────────┘
                                │ HTTP + JWT
                                ▼
                    ┌────────────────────────┐
                    │     FastAPI Backend    │
                    └───────────┬────────────┘
                                │
              ┌─────────────────┼──────────────────┐
              ▼                 ▼                  ▼
       ┌─────────────┐  ┌──────────────┐   ┌────────────────┐
       │ Finance APIs│  │ Auth & Users │   │ AI Assistant   │
       └──────┬──────┘  └──────────────┘   └───────┬────────┘
              │                                    │
              ▼                                    ▼
       ┌─────────────┐                    ┌────────────────┐
       │ SQLAlchemy  │                    │ Read-only tools│
       └──────┬──────┘                    └───────┬────────┘
              │                                    │
              ▼                                    ▼
       ┌─────────────┐                    ┌────────────────┐
       │ SQLite /    │                    │ Ollama /       │
       │ PostgreSQL  │                    │ Hosted LLM API │
       └─────────────┘                    └────────────────┘
```

---

## 📁 Project Structure

```text
BillWise-AI/
│
├── backend/
│   ├── app/
│   │   ├── agent.py          # AI assistant and tool-calling logic
│   │   ├── database.py       # Database connection and setup
│   │   ├── main.py           # FastAPI application and routes
│   │   ├── models.py         # SQLAlchemy models
│   │   ├── schemas.py        # Pydantic schemas
│   │   └── security.py       # Authentication and security helpers
│   ├── tests/                # Backend tests
│   ├── uploads/              # Uploaded document storage
│   ├── requirements.txt
│   └── .env.example
│
├── frontend/
│   ├── src/
│   │   ├── App.jsx
│   │   ├── main.jsx
│   │   ├── styles.css
│   │   └── logo.svg
│   ├── package.json
│   ├── package-lock.json
│   ├── vercel.json
│   └── .env.example
│
├── .env.example
├── DEPLOYMENT.md
├── VERIFICATION.md
├── CHANGELOG_2026-12-01.md
├── render.yaml
└── README.md
```

---

## ⚙️ Getting Started

### Prerequisites

Make sure you have installed:

- **Python 3.10+**
- **Node.js 20+**
- **npm**
- **Git** (if cloning the repository)
- **Ollama** or access to an OpenAI-compatible model provider (for AI features)

### 1. Get the project

```bash
git clone <your-repository-url>
cd BillWise-AI
```

Or download and extract the project ZIP, then open a terminal in the extracted folder.

### 2. Start the backend

Open PowerShell in the project folder:

```powershell
cd backend
py -3.14 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
```

If PowerShell blocks activation:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

Configure `backend/.env`, then run:

```powershell
uvicorn app.main:app --reload
```

Backend endpoints:

- API: `http://127.0.0.1:8000`
- Health: `http://127.0.0.1:8000/health`
- API documentation: `http://127.0.0.1:8000/docs`

### 3. Start the frontend

Open a **second** PowerShell terminal:

```powershell
cd frontend
npm install
Copy-Item .env.example .env
npm run dev
```

Set the frontend API URL in `frontend/.env`:

```env
VITE_API_URL=http://127.0.0.1:8000
```

Open the local URL printed by Vite, usually `http://localhost:5173`.

---

## 🔐 Environment Variables

### Backend

Create `backend/.env` from `backend/.env.example`.

Common settings include:

| Variable | Description |
|---|---|
| `DATABASE_URL` | Database connection URL |
| `JWT_SECRET` | Secret used to sign authentication tokens |
| `CORS_ORIGINS` | Allowed frontend origins |
| `UPLOAD_DIR` | Uploaded document storage directory |
| `MAX_UPLOAD_MB` | Maximum upload size |
| `ENVIRONMENT` | Runtime environment |
| `OPENAI_API_KEY` | Provider API key |
| `OPENAI_BASE_URL` | OpenAI-compatible API base URL |
| `OPENAI_MODEL` | Model identifier |

Example local setup:

```env
DATABASE_URL=sqlite:///./billwise.db
JWT_SECRET=replace-with-a-long-random-secret
CORS_ORIGINS=http://localhost:5173,http://127.0.0.1:5173
UPLOAD_DIR=./uploads
MAX_UPLOAD_MB=10
ENVIRONMENT=development

OPENAI_API_KEY=
OPENAI_BASE_URL=https://api.openai.com/v1
OPENAI_MODEL=gpt-4o-mini
```

Never commit real secrets or `.env` files.

---

## 🤖 Configure the AI Model

### Option A — Ollama (Local)

Configure Ollama and download a model:

```powershell
ollama pull llama3.2:3b
ollama list
```

Set these values in `backend/.env`:

```env
OPENAI_API_KEY=ollama
OPENAI_BASE_URL=http://127.0.0.1:11434/v1
OPENAI_MODEL=llama3.2:3b
```

Check that Ollama is reachable:

```powershell
Invoke-RestMethod http://127.0.0.1:11434/v1/models
```

Restart the backend after changing `.env`.

### Option B — Hosted API

For the OpenAI API, for example:

```env
OPENAI_API_KEY=your_api_key
OPENAI_BASE_URL=https://api.openai.com/v1
OPENAI_MODEL=gpt-4o-mini
```

A ChatGPT subscription and API usage billing are separate.

---

## 🔄 Key Finance Workflows

| Workflow | What happens |
|---|---|
| Bill marked Paid | A linked expense is recorded in Cash Flow |
| Subscription renewal marked Paid | A linked expense is recorded and the renewal date advances |
| Recovery marked Received | A linked income transaction is recorded |
| Approval marked Approved / Rejected | The decision is saved; no payment or external action occurs |
| Uploaded bill reviewed | User can correct extracted details before creating a bill |

**Please note:** These are tracking and record-keeping workflows. BillWise AI does not directly pay bills, move funds, process refunds, or execute approval actions.

---

## 🧪 Testing Before Release

From the backend directory:

```powershell
pip install -r requirements-dev.txt
python -m pytest -q
```

Also complete these checks before production:

- [ ] Backend tests pass.
- [ ] Frontend production build succeeds (`npm run build`).
- [ ] Registration and login work.
- [ ] User data remains isolated between accounts.
- [ ] Bills, subscriptions and Cash Flow work end to end.
- [ ] Upload extraction and manual review work.
- [ ] Recovery and approval workflows work as expected.
- [ ] AI tool calls return correct information.
- [ ] English, Hindi, Marathi and Hinglish responses are tested live.
- [ ] Dark theme and responsive layouts are checked.
- [ ] Hosted database and file persistence are verified.

See [`VERIFICATION.md`](VERIFICATION.md) for the checks recorded for this package and the outstanding verification items.

---

## 🌐 Deployment

The repository includes deployment configuration for a possible setup using:

- **Frontend:** Vercel (`frontend` as the project root).
- **Backend:** Render (`backend` as the service root).
- **Database:** Managed PostgreSQL.
- **Uploads:** Durable, access-controlled persistent storage.

Read [`DEPLOYMENT.md`](DEPLOYMENT.md) before deploying. Configure environment variables and CORS for the actual production domains. Deployment configuration does not mean the app has already been deployed or production-audited.

---

## 🛡️ Security & Responsible Use

- Keep API keys, JWT secrets, `.env` files and database files private.
- Use HTTPS and strong secrets in production.
- Restrict CORS to trusted frontend origins.
- Protect uploaded documents and user financial records.
- Back up the production database.
- Review all extracted document information before saving it.
- Treat AI output as assistance, not professional financial advice.

**Current boundaries:** No bank connectivity, payment processing, automated bill payments, refund processing, email sending or external financial execution is provided by the application.

---

## ⚠️ Known Limitations

- Scanned/image-only PDFs are not processed with OCR.
- Document extraction is pattern-based and may need manual correction.
- AI response quality depends on the selected model and provider.
- Live AI behavior, hosted persistence, and complete browser workflows must be tested in the target deployment environment.
- The application is a finance-management aid, not a certified financial service.

---

## 🌱 Development Branch Workflow

The team uses separate workstreams before final integration:

```text
aditya-core-agent ───────────┐
                             ├──► review ───► main ───► Production
swarupa-data-tests-docs ─────┘
```

1. Team members develop and commit work on their assigned branches.
2. Bring the latest approved work into `review`.
3. Resolve conflicts and test the integrated project.
4. Fix issues and repeat the verification steps.
5. Create a pull request from `review` to `main`.
6. Merge and deploy only after the release checks pass.

Keep `.env`, `.venv`, `node_modules`, local databases, private uploads and generated secrets out of Git.

---

## 📌 Project Documents

- [`DEPLOYMENT.md`](DEPLOYMENT.md) — deployment setup and configuration.
- [`VERIFICATION.md`](VERIFICATION.md) — checks performed and checks remaining.
- [`CHANGELOG_2026-12-01.md`](CHANGELOG_2026-12-01.md) — recorded update notes.

---

<div align="center">

### 💜 Built to make personal finance feel a little simpler.

**BillWise AI — Track smarter. Understand better. Stay in control.**

<sub>Made with dedication by the BillWise AI team.</sub>

</div>
