# Regression and release QA — 3 Dec 2026

**Branch:** `swarupa-data-tests-docs`  
**Status:** Execution checklist; complete only after running the checks.

## Backend regression
- [ ] From `backend`, run `python -m compileall app`.
- [ ] From `backend`, run `pytest -q`.
- [ ] Record exact test count, pass/fail count, and skipped tests.
- [ ] Verify authentication and account isolation with two synthetic users.

## Frontend regression
- [ ] From `frontend`, run `npm install`.
- [ ] Run `npm run build`.
- [ ] Test signup/login/logout and session expiry.
- [ ] Test dashboard, bills, subscriptions, cash flow, document upload/review, and AI assistant.
- [ ] Check empty, loading, validation, and API-error states.
- [ ] Check desktop and mobile viewport layouts.

## Deployment smoke test
- [ ] Verify production frontend loads.
- [ ] Verify backend health endpoint and API docs load.
- [ ] Verify frontend-to-backend requests succeed.
- [ ] Verify AI assistant responds to one non-tool prompt and one prompt requiring a financial data tool.
- [ ] Verify no test or sample financial data is displayed as a real user's data.

## Defect report template
For each defect, record:
- Defect ID/title:
- Severity (Critical/High/Medium/Low):
- Environment and commit SHA:
- Preconditions / test account:
- Reproduction steps:
- Expected result:
- Actual result:
- Evidence (sanitized screenshot/log):
- Status / retest result:

## Final QA summary
- Date/time:
- Backend tests:
- Frontend build:
- Manual regression:
- Account-isolation checks:
- Open defects:
- Known limitations:
- QA recommendation (Pass / Pass with issues / Block):
