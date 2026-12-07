# Bug Reports: Library Loans API v1.0

Three defects found during testing. Each one is covered by an automated test
marked `xfail` with the bug ID, so the suite stays green while the bug is
open, and turns red (`XPASS`) the moment a fix lands, reminding the team to
close the ticket and remove the marker.

| ID | Title | Severity | Priority | Status | Found by |
|---|---|---|---|---|---|
| BUG-001 | Late fee is not capped at $10.00 | High | P1 | Open | TC-061 |
| BUG-002 | Title search is case-sensitive | Medium | P2 | Open | TC-019 |
| BUG-003 | Member can borrow a 4th book | Medium | P2 | Open | TC-045 |

---

## BUG-001: Late fee is not capped at $10.00

| | |
|---|---|
| **Severity / Priority** | High / P1 |
| **Requirement** | REQ-07 |
| **Test case** | TC-061 |
| **Component** | `app/fees.py`, `POST /loans/{id}/return` |

**Summary:** Returning a book more than 40 days late charges more than the
$10.00 maximum.

**Steps to reproduce**
1. `POST /books` and `POST /members` to create a book and a member.
2. `POST /loans` with `"loan_date": "2026-01-01"`.
3. `POST /loans/{id}/return` with `"return_date": "2027-01-01"`.

**Expected:** `"fee": 10.0`

**Actual:** `"fee": 87.75` (351 days late × $0.25)

**Impact:** Members are overcharged on every loan returned more than 40 days
late. This is a billing error that reaches customers.

**Root cause (suggested):** `late_fee()` defines `MAX_FEE` but never applies
it. Fix: `return min(round(days_late * DAILY_FEE, 2), MAX_FEE)`.

---

## BUG-002: Title search is case-sensitive

| | |
|---|---|
| **Severity / Priority** | Medium / P2 |
| **Requirement** | REQ-03 |
| **Test case** | TC-019 |
| **Component** | `GET /books?title=` |

**Summary:** Searching `harry` returns nothing even though *Harry Potter and
the Goblet of Fire* exists.

**Steps to reproduce**
1. `POST /books` with `"title": "Harry Potter and the Goblet of Fire"`.
2. `GET /books?title=harry`

**Expected:** 1 result.

**Actual:** `[]`. `GET /books?title=Harry` does return the book.

**Impact:** Users typing in lower case think the library doesn't have the
book.

**Root cause (suggested):** the query uses SQLite `GLOB`, which is
case-sensitive. Use `LIKE` (case-insensitive for ASCII in SQLite) or
`LOWER(title) LIKE LOWER(?)`.

---

## BUG-003: Member can borrow a 4th book

| | |
|---|---|
| **Severity / Priority** | Medium / P2 |
| **Requirement** | REQ-05 |
| **Test case** | TC-045 |
| **Component** | `POST /loans` |

**Summary:** The 3-active-loan limit lets a 4th loan through. The 5th is
blocked.

**Steps to reproduce**
1. Create one member and four books.
2. `POST /loans` for books 1, 2, and 3 → all `201` (correct).
3. `POST /loans` for book 4.

**Expected:** `409 Conflict`, "Members may have at most 3 active loans".

**Actual:** `201 Created`. The member now holds 4 books.

**Impact:** Library policy is not enforced.

**Root cause (suggested):** off-by-one. The check is
`if active > MAX_ACTIVE_LOANS`; it should be `>=`. Found by boundary value
analysis on the 3rd/4th loan.
