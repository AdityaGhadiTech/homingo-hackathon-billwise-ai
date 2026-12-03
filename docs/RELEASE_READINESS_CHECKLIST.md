# BillWise AI — Release readiness checklist

Use this checklist before merging `aditya-core-agent` into `main`. Mark each item only after performing it.

## Backend
- [ ] Install backend requirements in a clean virtual environment.
- [ ] Run `python -m compileall app` from `backend`.
- [ ] Run `pytest -q` from `backend`.
- [ ] Confirm `/docs` loads and health endpoint responds.
- [ ] Confirm authentication is required for private endpoints.
- [ ] Confirm every database query for personal records is scoped to the authenticated owner.
- [ ] Confirm provider errors do not expose secrets.

## AI assistant
- [ ] Test a general question that does not require tools.
- [ ] Test bills, subscriptions, cash flow, and savings prompts separately.
- [ ] Confirm empty data produces a truthful no-records response.
- [ ] Confirm the selected language is maintained after tool calls.
- [ ] Confirm read-only boundary: no payment/cancellation action is claimed.
- [ ] Confirm possible duplicates are labelled as possible, not confirmed.

## Frontend
- [ ] Run `npm install` and `npm run build` from `frontend`.
- [ ] Test login, logout, navigation, and session expiry.
- [ ] Test dashboard, bills, subscriptions, cash flow, and AI assistant.
- [ ] Test loading, empty, validation, and API-error states.
- [ ] Check mobile and desktop layouts.

## Deployment and privacy
- [ ] Verify production environment variables in hosting dashboards without copying values into Git.
- [ ] Verify CORS permits only the intended production frontend origin(s).
- [ ] Verify user A cannot read or modify user B's records.
- [ ] Review logs for tokens, API keys, passwords, and unnecessary personal data.
- [ ] Confirm production frontend and backend URLs are current.

## Release record
- Date/time:
- Commit SHA:
- Backend test result:
- Frontend build result:
- Manual smoke-test result:
- Known issues:
- Reviewer:
