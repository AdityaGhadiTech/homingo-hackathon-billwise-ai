# User Research and Requirements — BillWise AI

**Contributor:** Swarupa Thopate  
**Planning date:** 28 November 2026

## Research framing

This document records the problem framing and user needs used to shape the initial QA plan. It is a desk-research/assumption-based requirements note, not a report of completed interviews or a statistically representative survey.

## Problem areas to validate
1. Bills and recurring subscriptions are often recorded in different places.
2. Users may overlook due dates or recurring charges.
3. Price changes can be hard to notice without comparing previous and current amounts.
4. Users need confidence that uploaded financial documents remain associated with their own account.
5. Extracted information should be reviewable before it is treated as a confirmed bill.

## Initial user needs
- Create an account and securely access a personal workspace.
- Add and view bills with amount, provider, due date, category and status.
- Add and view subscriptions with billing cycle and renewal information.
- See a summary of pending/overdue bills and active subscriptions.
- Receive understandable signals for potential duplicate subscriptions and price increases.
- Upload supported documents and see their processing/review status.

## Acceptance criteria for the current implementation
- Protected endpoints reject requests without a valid bearer token.
- Each authenticated user sees only their own bills, subscriptions and uploads.
- Invalid or duplicate registration is rejected with an appropriate HTTP status.
- Upload size/type restrictions are enforced by the API.
- A text-based PDF/TXT/CSV may yield extracted text; scanned-image OCR is outside current scope.
- Uploading a document does not imply that a reviewed/approved bill has been created.

## Follow-up research
Validate these assumptions with actual target users. Record participant count, questions, anonymized observations and resulting product changes before describing this as interview-based research.
