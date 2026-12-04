# OWASP WSTG Practical Checklists

OWASP Web Security Testing Guide transformed into working checklists â€” what to actually test, what evidence to capture, and what most engagements skip.

## Format per control
- **WSTG ID + title**
- **What to do** â€” the test steps, concretized
- **Evidence to capture** â€” the exact request/response pairs that make the finding defensible
- **Common miss** â€” how this test usually gets skipped or botched
- **Severity anchors** â€” what makes this low vs critical in practice

## The checks that get skipped (and shouldn't)
1. WSTG-BUSL (business logic): the highest-yield category with no tooling â€” rate logic, workflow bypass, negative values
2. WSTG-SESS: session fixation/invalidation across password change and logout â€” most apps fail at least one
3. WSTG-ATHZ: horizontal authz per object ID â€” tested once, should be tested per endpoint class
4. WSTG-ERRH: error handling as an information-disclosure surface

## Coverage tracking
Checklist is exportable to CSV for per-engagement coverage tracking â€” which controls were tested, by whom, with what result. Uncovered controls are explicitly marked, not silently dropped.

## Why checklists don't kill creativity
The checklist is the floor, not the ceiling. It guarantees nothing important is forgotten; it doesn't limit what else gets tested. The best testers run the floor first, then follow the application's own logic wherever it leads.

