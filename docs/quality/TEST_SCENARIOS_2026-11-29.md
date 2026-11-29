# Core API Test Scenarios — 29 November 2026

**Contributor:** Swarupa Thopate

| ID | Module | Scenario | Expected result |
|---|---|---|---|
| AUTH-01 | Registration | Register with valid name/email/password | 200 and bearer token returned |
| AUTH-02 | Registration | Register same email twice | 409 conflict |
| AUTH-03 | Login | Correct credentials | 200 and bearer token returned |
| AUTH-04 | Login | Incorrect password | 401 unauthorized |
| AUTH-05 | Protected APIs | Call without bearer token | 401 unauthorized |
| BILL-01 | Bills | Create a bill while authenticated | 200 and saved bill returned |
| BILL-02 | Bills | List bills as owner | Only owner's bills returned |
| SUB-01 | Subscriptions | Create and list subscription | Saved subscription returned to owner |
| DASH-01 | Dashboard | Add pending bill and active subscription | Aggregates include the records |
| INS-01 | Insights | Add duplicate active subscription names | Duplicate insight is returned |
| INS-02 | Insights | Increase subscription from previous amount | Price-hike insight is returned |
| UP-01 | Upload | Upload TXT/PDF with extractable text | 200 and review status returned |
| UP-02 | Upload | Upload unsupported extension | 415 rejected |
| UP-03 | Upload | List uploads | Only owner's uploads returned |
| ISO-01 | Account isolation | User B requests bills/uploads after User A creates records | User B receives no User A records |

Automated coverage is provided in `tests/test_api.py`. These tests exercise the API implementation present in the supplied project snapshot; they do not test unfinished review/approval UI actions or OCR.
