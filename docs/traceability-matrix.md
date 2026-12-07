# Requirements Traceability Matrix

Every requirement maps to at least one test case, and every defect maps back
to the requirement it breaks.

| Requirement | Test cases | Type | Result | Defect |
|---|---|---|---|---|
| REQ-01 Create book + validation | TC-010, TC-011, TC-012, TC-013, TC-014, TC-015 | Positive, boundary, negative | Pass | |
| REQ-02 Get book | TC-016, TC-017, TC-070 | Positive, negative, SQL | Pass | |
| REQ-03 Search (case-insensitive) | TC-018, TC-020, **TC-019** | Positive, negative | **Fail** | BUG-002 |
| REQ-04 Members | TC-030, TC-031, TC-032, TC-033, TC-034 | Positive, negative | Pass | |
| REQ-05 Borrow rules (stock, 3-loan limit) | TC-042, TC-043, TC-044, TC-046, TC-047, **TC-045** | Boundary, negative | **Fail** | BUG-003 |
| REQ-06 Stock updates | TC-041, TC-071, TC-076 | Functional, SQL | Pass | |
| REQ-07 Due date + late fee | TC-040, TC-060, TC-062, TC-072, TC-073, TC-075, **TC-061** | Unit boundary, SQL | **Fail** | BUG-001 |
| REQ-08 Return rules | TC-048, TC-049, TC-050 | Negative, state | Pass | |
| Cross-cutting: end-to-end | TC-001, TC-002 | Smoke | Pass | |
| Cross-cutting: API contract | TC-080 to TC-084 | Contract (JSON Schema) | Pass | |
| Cross-cutting: referential integrity | TC-074 | SQL | Pass | |

**Coverage:** 8 of 8 requirements covered · 44 test cases (71 executions with parameters) · 3 defects open.
