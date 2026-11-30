# BillWise AI — Swarupa Thopate
## Daily Work Plan: 30 November 2026

**Role:** Product Engineering & Quality Assurance  
**Branch:** `swarupa-data-tests-docs`  
**Status:** Planned work. Mark tests or reviews complete only after they have actually been performed.

### Planned responsibilities

1. **AI assistant test scenarios**
   - Prepare scenarios for common financial questions.
   - Cover empty, incomplete, and invalid financial data.
   - Check that responses do not expose another user's information.

2. **Financial insight validation**
   - Define expected behavior for savings suggestions and spending insights.
   - Check calculations against known test data.
   - Identify unsupported, misleading, or static sample insights.

3. **Policy engine testing**
   - Prepare tests for policy rules, boundary conditions, and invalid inputs.
   - Check that decisions are consistent and explainable.
   - Record ambiguous rules that need clarification.

4. **Duplicate subscription validation**
   - Prepare positive and negative cases for possible duplicates.
   - Include similar names with different providers or billing details.
   - Verify possible matches are not incorrectly treated as confirmed duplicates.

5. **Security, privacy, and account-isolation documentation**
   - Document risks involving access to another user's bills, subscriptions, uploads, and insights.
   - Prepare account-isolation scenarios for authenticated endpoints.
   - Check that logs and errors do not reveal secrets or unnecessary personal data.

### QA checklist

- [ ] Review implemented behavior and API contracts before writing assertions.
- [ ] Add AI assistant test scenarios.
- [ ] Add financial insight and calculation validation tests.
- [ ] Add policy-engine boundary and invalid-input tests.
- [ ] Add duplicate-subscription positive and negative tests.
- [ ] Add account-isolation tests for relevant endpoints.
- [ ] Review audit-log privacy expectations.
- [ ] Execute tests and record actual pass/fail results.
- [ ] Report reproducible defects with steps and expected versus actual behavior.
- [ ] Update QA notes to reflect what was actually tested.

### Evidence to record after testing

- Test files and test-case names added or changed.
- Exact test command and actual pass/fail summary.
- Defects found, with reproduction steps.
- Items not tested and reasons they remain unverified.

> This document records the planned QA scope for 30 November. It does not claim that tests have been written, executed, or passed.
