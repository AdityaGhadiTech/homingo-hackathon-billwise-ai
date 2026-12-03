# Data integrity, account isolation, and security QA — 2 Dec 2026

**Branch:** `swarupa-data-tests-docs`  
**Status:** Test cases prepared; execute using synthetic accounts only.

| ID | Scenario | Steps | Expected result |
|---|---|---|---|
| SEC-01 | Unauthenticated private API | Call bills, subscriptions, cash-flow, and agent endpoints without a token | Request is rejected with the documented authentication status |
| SEC-02 | Cross-account read | Create account A and B; create a bill under A; list bills as B | B cannot see A's bill |
| SEC-03 | Cross-account mutation | As B, attempt to update/delete A's record using its ID | Operation is rejected or returns not-found; A's record remains unchanged |
| SEC-04 | Cross-account AI query | Create distinct records for A and B; ask B's assistant about bills | No data belonging to A appears in B's answer |
| SEC-05 | Invalid token | Send malformed, expired, and tampered tokens | Request is rejected; no private data is returned |
| DATA-01 | Bill payment idempotency | Mark a bill paid, then repeat the same request | No duplicate cash-flow expense is created |
| DATA-02 | Undo bill payment | Mark paid, then revert to pending if supported | Linked expense is reversed exactly once |
| DATA-03 | Subscription renewal duplicate | Submit the same renewal payment twice | Second stale submission is rejected; no duplicate expense |
| DATA-04 | Subscription undo | Undo a recorded renewal payment | Renewal date and linked cash-flow entry return to the prior state |
| DATA-05 | Missing optional fields | Create records with optional fields omitted | API validates consistently; no server traceback is exposed |
| SEC-06 | Secret/log review | Trigger a provider error and inspect application logs | No API key, Authorization header, password, or database URL is logged |

## Execution record
- Tester/date:
- Commit SHA:
- Test environment:
- Passed IDs:
- Failed IDs:
- Blocked IDs:
- Defect references:
