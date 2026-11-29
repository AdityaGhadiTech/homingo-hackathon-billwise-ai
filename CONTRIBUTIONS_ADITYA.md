# Aditya Ghadi — Contribution Package

This package is a source snapshot of the BillWise AI application from the latest project archive shared in this conversation. It groups the existing implementation relevant to the planned 28–29 November contribution entries; it does not independently prove when each file was first written.

## 28 November — Foundation and account services
- Application foundation and FastAPI entry point: `backend/app/main.py`
- Database engine and session dependency: `backend/app/database.py`
- SQLAlchemy entities for users, bills, subscriptions and uploads: `backend/app/models.py`
- Request/response schemas: `backend/app/schemas.py`
- Password hashing, JWT creation and bearer authentication: `backend/app/security.py`

## 29 November — Core financial services
- Bill list/create API: `GET/POST /bills`
- Subscription list/create API: `GET/POST /subscriptions`
- Dashboard aggregation API: `GET /dashboard`
- Basic rule-based subscription insights: `GET /insights`
- Authenticated file upload and upload listing: `POST/GET /uploads`
- React application and API integration: `frontend/src/App.jsx`

## Current implementation boundaries
- Bill and subscription APIs support list/create; update/delete workflows are not included in this snapshot.
- PDF text extraction uses `pypdf`; TXT and CSV are decoded as text.
- Image uploads are stored but OCR is not implemented.
- Upload review/approval and conversion into a bill record are not implemented in this snapshot.
- Savings insights are rule-based checks for subscription price increases and duplicate service names, not a general-purpose AI agent.
- Some interface sections contain demo/static content or unfinished actions.

Please review this snapshot against your local working copy before uploading. Do not replace newer files in the repository with an older copy.
