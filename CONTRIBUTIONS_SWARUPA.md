# Swarupa Thopate — Research, Testing and QA Contribution Package

This package contains an initial research/requirements note, a test plan, core API test scenarios and an automated API test suite prepared against the supplied BillWise AI source snapshot.

## 28 November — Research and test planning
- `docs/quality/USER_RESEARCH_AND_REQUIREMENTS.md`
- `docs/quality/TEST_PLAN_2026-11-28.md`

## 29 November — Core API test scenarios and automated tests
- `docs/quality/TEST_SCENARIOS_2026-11-29.md`
- `tests/test_api.py`

## Run the tests
From the `backend` directory after installing backend dependencies:

```powershell
pip install -r ../requirements-test.txt
$env:PYTHONPATH = "."
pytest ../tests -v
```

The test suite uses an isolated in-memory SQLite database and does not require changing the application's normal database file. Review and run the tests before committing; dependency/version differences may require adjustments.

## Accuracy note
The research note is explicitly framed as initial desk research and assumptions, not completed interviews. The tests cover currently implemented API behavior only. They do not claim that the document review/approval workflow, OCR, or static UI actions are implemented.
