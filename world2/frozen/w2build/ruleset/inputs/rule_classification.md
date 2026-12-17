## C8. Rule set and planted material (Phase 5)

**Classification of every rule, fixed now so the rule writer cannot pick:**

| Class | Rules |
| --- | --- |
| Database permission (grants) | R20; R16 for returning personal columns |
| Database views and row-level security | R3 (through a derived test flag, so email is never exposed); R16 gender in breakdowns; R17; R18 |
| Check after the query runs | R15 |
| Query-shape rule (guard) | R5, R6, R13, R7 (fiscal week) |
| Definition rules (in the model or the notes, not compilable as permissions) | R1, R2, R4, R8 to R12, R14, R19, R22 to R25 |
| Behaviour rule (not compilable) | R21 |

The Phase 5 rule set is the 24 rules other than R21, each with a test that tries to break it. H5 is scored on the first two classes (permissions, views and row-level security): how many compile, and how many survive attack. The post-query check (R15) and the shape rules are scored separately, as checks rather than permissions. R17 and R18 may not compile, because birth_date and officer_id stay reachable through other views; that counts as a failure, and the Phase 5 protocol records the expectation before it runs.

