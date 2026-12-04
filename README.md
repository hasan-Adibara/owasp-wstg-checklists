# OWASP WSTG Checklists

Working checklists derived from the OWASP Web Security Testing Guide, built the way I actually use them on engagements: each control states what to test, what evidence makes the finding defensible, and what the failure looks like in real applications.

## The problem with WSTG as shipped

WSTG is a reference document, not a workflow. It has 100+ test cases written at different depths by different authors. An examiner who opens it on Monday morning and follows it top-to-bottom produces coverage theater: lots of activity, no prioritization, and a report full of low-value checks while the business logic - where real money is lost - gets twenty minutes of attention.

These checklists exist because I spent years watching engagements fail in the same predictable way: the mechanical tests get done because they are easy to do, and the judgment-dependent tests get skipped because nobody translated them into a procedure.

## How these checklists are structured

Each entry carries five fields:

1. **WSTG ID and the test in operational terms** - not "test for IDOR" but "for every object reference in every authenticated endpoint, request it as a second identity; record which return 200"
2. **Evidence standard** - the exact request/response pair that makes the finding survive client pushback. A finding without reproduction steps is an opinion, and clients negotiate with opinions.
3. **Common miss** - how this test gets botched. For session tests: everyone checks the session cookie flag; almost nobody checks whether logout invalidates server-side state, because the client-side deletion makes the cookie disappear and the tester assumes the session died with it.
4. **Severity anchors** - what moves this from informational to critical in practice. Horizontal authz on a profile page is medium; the same flaw on an export endpoint is critical. Anchors stop severity inflation and deflation at once.
5. **Time budget** - realistic minutes to test properly. Budget discipline is what turns a checklist into a scoping tool: multiply the budgets, add judgment time, and your estimate for the engagement stops being a guess.

## The four checks that get skipped and shouldn't be

**Business logic (WSTG-BUSL).** No tool covers it, which is precisely why it is the highest-yield category. The operational test: enumerate every state transition the application permits (cart contents, order status, account settings, workflow approvals) and ask what happens when each transition is replayed, reordered, skipped, or executed concurrently. Negative quantities, zero-price line items, and coupon stacking all live here. When I brief a tester, this category gets a full day, not a checklist line.

**Session invalidation across state changes (WSTG-SESS).** Test the token after every identity-relevant event: logout, password change, email change, MFA enrollment. Most applications fail at least one, and the failure is an account-takeover persistence primitive: an attacker who steals a session once keeps it after the victim rotates the password.

**Horizontal authorization per endpoint class (WSTG-ATHZ).** Teams test one object ID and conclude. Object-level authorization must be verified per endpoint class, because each class usually has its own authorization code path - and the path that handles exports, reports, or admin views was written last and tested least.

**Error handling as an information surface (WSTG-ERRH).** Not "does it show a stack trace" but a deliberate enumeration: send malformed types, oversized fields, broken JSON, and null bytes at input boundaries and read what the framework volunteers. ORM names, file paths, library versions, and query fragments all train the next stage of the attack.

## Coverage tracking

The checklist exports to CSV with per-control columns: tested by, result, evidence link. Uncovered controls are marked explicitly as uncovered - never silently dropped. On delivery, the coverage sheet is part of the report appendix, and the client sees exactly what was and was not examined. That transparency does more for report credibility than any severity label.

## Why a checklist does not kill creativity

The checklist is the floor. It guarantees the important things are not forgotten; it does not cap what else gets tested. The best results I have produced came after the checklist was complete - once the mechanical layer is covered, the tester's full attention goes to the application's own logic, and that is where the findings nobody else reports come from.
