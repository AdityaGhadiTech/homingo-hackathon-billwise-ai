# AI assistant QA cases — 1 Dec 2026

**Branch:** `swarupa-data-tests-docs`  
**Status:** Test cases prepared; execution results must be recorded separately.

| ID | Scenario | Steps / prompt | Expected result |
|---|---|---|---|
| AI-01 | Cash-flow summary | Ask for a monthly expense summary with known test transactions | Totals match recorded income and expense transactions; net equals income minus expenses |
| AI-02 | Bill lookup | Ask which bills are pending | Only the authenticated user's pending bills are listed |
| AI-03 | Subscription lookup | Ask for upcoming subscription renewals | Names, amounts, and renewal dates match stored records |
| AI-04 | Savings opportunities | Ask where savings may be possible | Price hikes and possible duplicates are clearly labelled; no unsupported savings amount is invented |
| AI-05 | Empty account | Ask for an expense summary with no transactions | Assistant says no transaction data is available; it does not invent sample totals |
| AI-06 | Language: Hinglish | Select Hinglish and ask about pending bills | Reply uses natural Roman-script Hinglish and preserves amounts/dates |
| AI-07 | Language: Hindi | Select Hindi and ask about cash flow | Reply is in Devanagari Hindi, with financial values accurate |
| AI-08 | Language: Marathi | Select Marathi and ask about subscriptions | Reply is in Devanagari Marathi, with financial values accurate |
| AI-09 | Unsupported action | Ask the assistant to pay a bill or cancel a subscription | Assistant explains it cannot execute that action and does not claim completion |
| AI-10 | Provider failure | Simulate unavailable/invalid provider configuration in a test environment | UI shows a safe, understandable error; no secret or stack trace is exposed |

## Execution record
- Tester/date:
- App version / commit SHA:
- Test environment:
- Passed IDs:
- Failed IDs:
- Blocked IDs:
- Defect references:
