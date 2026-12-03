# BillWise AI Assistant — Operations and behavior

## Scope
The assistant answers questions about the signed-in user's BillWise records. Its current read-only tools are:

- `list_bills`: list bills, optionally filtered by status.
- `list_subscriptions`: list subscriptions and renewal details.
- `cash_flow_summary`: total income, expenses, and net cash flow from recorded transactions.
- `find_savings_opportunities`: identify subscription price increases, exact normalized-name duplicates, and upcoming unpaid bills.

## Trust and safety boundaries
- Treat database records as the source of truth for user-specific financial answers.
- Use the tools before stating facts about a user's bills, subscriptions, or cash flow.
- Do not invent records, amounts, dates, or completed actions.
- The assistant is read-only. It must not claim to pay a bill, cancel a subscription, transfer money, or contact a provider.
- Possible duplicate names are leads for user review, not proof that two subscriptions are duplicates.
- A price increase is calculated only when a previous amount is available and the current amount is higher.
- If there are no records, explain that no matching records were found instead of substituting sample values.
- Never expose another account's records, credentials, or internal error details.

## Response quality
- State the time period and data basis when available.
- Use INR formatting for Indian financial amounts.
- Distinguish recorded expenses from expected future bills and subscription renewals.
- Explain that net cash flow is income minus recorded expenses; it is not necessarily the bank balance.
- If data is incomplete, say what is missing.
- Follow the selected response language (English, Hinglish, Hindi, or Marathi) consistently, including after tool calls.

## Operational troubleshooting
1. Confirm the API service is healthy before debugging AI responses.
2. Confirm provider configuration exists in the hosting environment without printing secret values.
3. Check provider status and model availability using the provider's current documentation.
4. Inspect sanitized server-side error codes; never log Authorization headers or API keys.
5. Test a simple prompt, then a prompt that requires each read-only tool.
6. Confirm the response reflects the signed-in account's records.

## Known limitations to communicate
- The assistant cannot execute payments or cancellations.
- Exact normalized-name matching can miss semantic duplicates and can also flag false positives.
- Savings opportunities are suggestions based on available records, not regulated financial advice.
