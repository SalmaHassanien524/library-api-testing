# Test Plan: Library Loans API v1.0

| | |
|---|---|
| **Author** | Salma Hassanien |
| **Application** | Library Loans API (REST, FastAPI + SQLite) |
| **Test level** | API / integration, with unit tests for the fee rule |
| **Approach** | Requirements-based, risk-based prioritization |

## 1. Objective

Confirm that the API meets requirements REQ-01 to REQ-08 before release, and
that the data it writes to the database is accurate and consistent.

## 2. Scope

**In scope**
- Functional testing of every endpoint (books, members, loans, returns)
- Input validation: positive, negative, and boundary values
- Business rules: stock control, the 3-loan limit, due dates, late fees
- API contract: response structure and error format (JSON Schema)
- Data validation: SQL queries against the database after API calls

**Out of scope**
- Performance and load testing
- Security testing (authentication is not part of v1.0)
- UI testing (the API has no front end)

## 3. Requirements under test

| ID | Requirement |
|---|---|
| REQ-01 | Create a book. Title 1–200 chars, author required, ISBN exactly 13 digits and unique, copies 0–100. |
| REQ-02 | Get a book by id. Unknown id returns 404. |
| REQ-03 | Search books by partial title, **case-insensitive**. |
| REQ-04 | Create a member with a valid, unique email (case-insensitive). |
| REQ-05 | Borrow a book only if a copy is available. A member may hold at most **3** active loans. |
| REQ-06 | Borrowing lowers `available` by 1. Returning raises it by 1. |
| REQ-07 | Due 14 days after the loan date. Late fee $0.25/day, **capped at $10.00**. |
| REQ-08 | A loan can be returned only once, and not before its loan date. |

## 4. Test design techniques

- **Boundary value analysis:** title length (0, 1, 200, 201), copies (-1, 0, 100, 101), loan limit (3rd vs 4th loan), fee (day 14, 15, 53, 54, 55).
- **Equivalence partitioning:** valid / invalid ISBN and email formats.
- **Negative testing:** unknown ids, duplicates, missing fields, double returns.
- **State-based testing:** a loan moves from *open* to *returned* and cannot go back.
- **Data reconciliation:** SQL checks that stock, due dates, and fees agree across tables.

## 5. Test suites

| Suite | Marker | When it runs | Tests |
|---|---|---|---|
| Smoke | `smoke` | Every build | 2 |
| Regression | `regression` | Before every release | All |
| Contract | `contract` | Every build | 7 |
| SQL data validation | `db` | Before every release | 7 |

## 6. Environment

- Python 3.10+, FastAPI, SQLite
- Pytest with `pytest-html` for the report
- Each test gets its own fresh database, so tests are independent and can run in any order.

## 7. Entry and exit criteria

**Entry:** the build installs, and the smoke suite passes.

**Exit:**
- 100% of planned test cases executed
- No open Critical or High defects without an approved workaround
- All open defects logged with steps to reproduce and linked to a test case

## 8. Risks

| Risk | Impact | Mitigation |
|---|---|---|
| Wrong late fee charged to members | High: billing complaints | Unit tests on every fee boundary + an end-to-end fee test |
| Stock drifts out of sync with loans | High: books shown as available when they are not | SQL reconciliation after a mix of borrows and returns |
| Loan limit not enforced | Medium: policy violation | Boundary tests on the 3rd and 4th loan |

## 9. Deliverables

- Automated test suite (`tests/`)
- HTML test report (`reports/report.html`)
- [Bug reports](bug-reports.md)
- [Traceability matrix](traceability-matrix.md)
