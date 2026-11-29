# 💸 BillWise AI
### Your AI-Powered Financial Intelligence Assistant

**Making personal finance smarter, simpler, and more manageable.**

---

## 👥 Meet the Team

We are a two-member team building BillWise AI to simplify financial management through intelligent automation, data-driven insights, and AI-powered assistance.

| Team Member | Role |
|---|---|
| **Aditya Ghadi** | System Architecture, Backend Development & AI Integration |
| **Swarupa Thopate** | Product Research, Quality Engineering & User Experience |

### Our Contributions

**Aditya Ghadi — System Architecture & AI Engineering**
- System architecture and application design.
- Backend development and API integration.
- Database design and financial data management.
- AI agent and intelligent financial assistant development.
- Policy engine and financial decision logic.
- Bill, subscription and document processing implementation.
- Frontend and backend integration.

**Swarupa Thopate — Product Engineering & Quality Assurance**
- User research and requirement analysis.
- Product workflows and user experience planning.
- Test architecture and automated test development.
- Financial data validation and test scenario design.
- Security, privacy and account-isolation testing.
- AI advisor and financial insight validation.
- Frontend usability testing and quality assurance.
- Demo preparation and project presentation.

*Both members collaborate on implementation, integration, testing and final delivery.*

---

## 🚨 Problem Statement

Managing personal finances has become increasingly complicated.

People regularly deal with electricity bills, mobile recharges, internet payments, insurance premiums, OTT subscriptions and other recurring expenses. However, this information is often scattered across emails, documents, applications and payment platforms.

This creates several challenges:

- **Scattered Financial Information:** Users struggle to manage bills and subscriptions from multiple sources.
- **Missed Payment Deadlines:** Without proper tracking, users may forget due dates and face late fees.
- **Hidden Subscription Costs:** Recurring subscriptions can continue unnoticed, resulting in unnecessary expenses.
- **Unnoticed Price Increases:** Users may overlook changes in recurring bill amounts and subscription prices.
- **Lack of Financial Insights:** Traditional bill-management solutions often provide records without meaningful recommendations.
- **Manual Management:** Reviewing documents and tracking expenses manually consumes time and effort.

### The Core Problem

Users don't just need another application to store bills. They need an intelligent system that helps them understand, organize and manage their financial commitments.

---

## 💡 Our Solution — BillWise AI

BillWise AI is an intelligent financial management platform designed to bring bills, subscriptions, financial documents and useful financial insights together in one place.

By combining structured financial tracking, document processing and AI-powered assistance, BillWise AI aims to help users make more informed financial decisions.

Our vision is to move beyond simply tracking expenses and towards understanding financial activity.

---

## ✨ Key Features

### 1. 📄 Smart Bill Management
- Organize and manage bills in one place.
- Track bill amounts and payment information.
- Maintain a centralized financial record.

### 2. 🔄 Subscription Management
- Track recurring subscriptions.
- Monitor subscription costs.
- Identify potentially duplicate subscriptions.

### 3. 📊 Intelligent Financial Dashboard
- View an overview of financial activity.
- Monitor bills and subscriptions.
- Access important financial information from one interface.

### 4. 🤖 AI Financial Assistant
- Provide intelligent financial assistance.
- Help users understand financial information.
- Support smarter financial decisions.

### 5. 💡 AI-Powered Savings Insights
- Identify potential price increases.
- Highlight duplicate subscriptions.
- Surface opportunities to review recurring expenses.

### 6. 📁 Financial Document Processing
- Upload financial documents.
- Extract supported text from uploaded files.
- Organize document information for further processing.

### 7. ⚙️ Policy Engine
- Apply structured rules to financial data.
- Support consistent validation and decision-making.
- Provide a foundation for intelligent financial workflows.

### 8. 🔐 Secure User Accounts
- User registration and login.
- Token-based authentication.
- User-specific financial data access.

---

## 🏗️ System Architecture

BillWise AI follows a frontend-backend architecture.

```text
              USER
                |
                v
       REACT FRONTEND
                |
                v
          FASTAPI BACKEND
                |
       +--------+---------+
       |        |         |
       v        v         v
   DATABASE  AI ENGINE  DOCUMENT
                       PROCESSING
       |        |         |
       +--------+---------+
                |
                v
      FINANCIAL INSIGHTS
                |
                v
        USER DASHBOARD
```

The system is designed to separate the user interface, application logic, data management and intelligent processing components.

---

## 🛠️ Technology Stack

| Component | Technology |
|---|---|
| Frontend | React.js |
| Frontend Tooling | Vite |
| Backend | Python |
| Backend Framework | FastAPI |
| Database Layer | SQLAlchemy |
| Authentication | JWT |
| API Documentation | Swagger / OpenAPI |
| Version Control | Git & GitHub |

---

## 📂 Project Structure

```text
BillWise-AI/
│
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── database.py
│   │   └── ...
│   └── requirements.txt
│
├── frontend/
│   ├── src/
│   ├── package.json
│   └── ...
│
├── README.md
└── render.yaml
```

---

## ⚙️ Getting Started

### Prerequisites

- Python 3.12+
- Node.js and npm
- Git

### 1. Clone the Repository

```bash
git clone https://github.com/AdityaGhadiTech/BillWise-AI.git
cd BillWise-AI
```

### 2. Backend Setup

```bash
cd backend
python -m venv .venv
```

Activate the virtual environment.

**Windows PowerShell:**

```powershell
.venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Start the backend server:

```bash
uvicorn app.main:app --reload
```

Backend URL: `http://127.0.0.1:8000`

API Documentation: `http://127.0.0.1:8000/docs`

### 3. Frontend Setup

Open another terminal:

```bash
cd frontend
npm install
npm run dev
```

Frontend URL: `http://localhost:5173`

*Configure the frontend API URL and backend environment variables according to the provided environment examples before running the application.*

---

## 🔮 Future Scope

We aim to expand BillWise AI with:

- Advanced AI-powered financial recommendations.
- Automated bill categorization.
- Smart payment reminders and notifications.
- OCR-based extraction from scanned documents.
- Advanced expense analytics and spending patterns.
- Enhanced subscription cancellation and management workflows.
- Personalized financial assistance.
- Multi-language support.

---

## 🎯 Our Vision

We believe financial management should not be complicated.

With BillWise AI, we aim to make financial information more accessible, understandable and actionable — helping users stay informed, identify unnecessary expenses and make smarter financial decisions.

---

## 🤝 Built By

**Aditya Ghadi & Swarupa Thopate**

Two minds. One goal. Smarter financial management.

**Built with ❤️ for the Hackathon.**

---

*BillWise AI — Know Your Bills. Understand Your Money. Make Smarter Decisions.*
