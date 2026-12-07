# Library Loans API: Test Automation Project

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![Pytest](https://img.shields.io/badge/Pytest-71%20checks-0A9EDC?logo=pytest&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-REST%20API-009688?logo=fastapi&logoColor=white)
![SQL](https://img.shields.io/badge/SQL-data%20validation-4479A1)
![Defects](https://img.shields.io/badge/defects%20found-3-red)

End-to-end QA of a REST API: test plan, requirements traceability,
automated API tests in Pytest, SQL validation of the database, API contract
checks, and Jira-style bug reports.

The application under test is a small library system (books, members,
loans, late fees) that I built for this project. **Three defects were
planted in it on purpose** so the suite has real bugs to find. The tests
found all three, and each is documented in [bug-reports.md](docs/bug-reports.md).

## Highlights

- **44 test cases / 71 executions** covering 8 of 8 requirements
- **Boundary value analysis** on every rule: title length, copies, the 3-loan limit, and the late-fee cap
- **SQL data validation:** reconciles book stock against the loans table, checks due dates and fees, finds orphan rows, and confirms that rejected requests write nothing
- **API contract tests** with JSON Schema, including the error format
- **Smoke and regression suites** split with Pytest markers
- **Postman collection** for manual and Newman-automated API checks
- **3 defects found** and tracked, each linked to a requirement and a test case
- A small **test framework**: API client layer, data factories, and an isolated database per test so tests run in any order

## Project structure

```
library-api-testing/
├── app/                  # application under test (FastAPI + SQLite)
├── framework/
│   ├── api_client.py     # one method per endpoint, so tests never hard-code URLs
│   ├── data_factory.py   # unique test data (ISBNs, emails) on every call
│   └── schemas.py        # JSON Schemas for contract tests
├── postman/              # Postman collection (runs with Newman)
├── tests/
│   ├── conftest.py       # fixtures: fresh DB per test, API client, builders
│   ├── test_smoke.py     # critical path
│   ├── test_books.py     # REQ-01 to REQ-03
│   ├── test_members.py   # REQ-04
│   ├── test_loans.py     # REQ-05, REQ-06, REQ-08
│   ├── test_late_fees.py # REQ-07, fee boundaries
│   ├── test_db_validation.py  # SQL checks against the database
│   └── test_contract.py  # response schemas
└── docs/
    ├── test-plan.md
    ├── traceability-matrix.md
    └── bug-reports.md
```

## Run it

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

pytest                      # everything
pytest -m smoke             # smoke suite only (2 tests, under a second)
pytest -m db                # SQL data validation only
pytest --html=reports/report.html --self-contained-html   # HTML report
```

Run the API yourself and try it in the browser at http://127.0.0.1:8000/docs:

```bash
uvicorn app.main:app --reload
```

### Postman / Newman

The same API is covered by a [Postman collection](postman/library-api.postman_collection.json)
(10 requests with test scripts, chained with collection variables). Import it
into Postman, or run it from the command line while the API is running:

```bash
npx newman run postman/library-api.postman_collection.json
```

The last request is expected to fail: it reproduces BUG-002.

## Results

```
66 passed, 5 xfailed

XFAIL test_books.py::test_tc019_search_is_case_insensitive      - BUG-002: title search is case-sensitive
XFAIL test_late_fees.py::test_tc061_late_fee_never_exceeds_cap  - BUG-001: late fee is not capped at $10.00  (x3)
XFAIL test_loans.py::test_tc045_fourth_active_loan_is_rejected  - BUG-003: a member can borrow a 4th book
```

The 5 `xfail` results are the known open defects. They are marked with
`xfail_strict = true`, so when a developer fixes a bug the test flips to a
failure (`XPASS`) and reminds the team to close the ticket and remove the
marker. Open defects stay visible in every run without breaking the build.

## Defects found

| ID | Defect | Severity | How it was found |
|---|---|---|---|
| [BUG-001](docs/bug-reports.md#bug-001-late-fee-is-not-capped-at-1000) | Late fee is not capped at $10.00 (a year late charges $87.75) | High | Boundary test just above the cap |
| [BUG-002](docs/bug-reports.md#bug-002-title-search-is-case-sensitive) | Title search is case-sensitive | Medium | Equivalence class: lower-case input |
| [BUG-003](docs/bug-reports.md#bug-003-member-can-borrow-a-4th-book) | The 3-loan limit lets a 4th loan through | Medium | Boundary test on the 3rd / 4th loan |

## Example: SQL reconciliation check

After a mix of borrows and returns, every book's stock must match its open
loans. Any row this query returns is a data defect:

```sql
SELECT b.id, b.copies, b.available, COUNT(l.id) AS open_loans
FROM books b
LEFT JOIN loans l ON l.book_id = b.id AND l.return_date IS NULL
GROUP BY b.id
HAVING b.available != b.copies - COUNT(l.id);
```

## Author

**Salma Hassanien**, QA Analyst · [LinkedIn](https://linkedin.com/in/salmahassanien) · [GitHub](https://github.com/SalmaHassanien524)
