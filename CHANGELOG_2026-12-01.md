# BillWise AI — 1 December 2026

## New functionality

- Added database-backed Money to Recover records with create/list/update/status/delete API routes.
- Marking a recovery Received records linked income in Cash Flow. Reverting to Pending or deleting the recovery removes the linked income entry.
- Added database-backed Waiting Approval requests with create/list/approve/reject workflows and account ownership checks.
- Added multilingual preference handoff to the AI endpoint for English, Hindi, Marathi and Hinglish, with instructions to mirror the language of the latest user message.
- Added persistent Light/Dark theme selection.
- Replaced hard-coded recovery and approval placeholders with record-driven UI and dynamic pending counts.

## Safety

- Approval records are decisions only; they do not execute financial or external actions.
- Recovery income is recorded only when a user marks the item as Received.
