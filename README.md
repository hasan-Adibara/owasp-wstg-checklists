# OWASP WSTG checklists: the taxonomy is free, the evidence standard is the product

Print the OWASP Web Security Testing Guide checklist, hand it to a junior, and you will receive a spreadsheet of pass marks that certifies nothing. WSTG is the most cited and least read document in application security, and my thesis after twelve years of web testing is blunt: it is not a checklist -- it is a taxonomy of questions, and the value is in how each question is asked against a specific application. This repo maps the guide to findings and evidence because the mapping is where the engineering lives; the checklist itself is free, and pretending the checklist is the product is how our industry produces assessments that are diligent, defensible-looking, and blind.

## A checklist that cannot fail is not a test

The mechanism: most WSTG adaptations turn each item into a yes/no field. "WSTG-ATHN-02: Default credentials -- Pass." The pass/fail form removes the only information that matters: what was attempted, against which endpoint, with what response. A default-credential test of `admin:admin` against a login page behind a WAF lockout is a different act from spraying vendor-default passwords against a discovered API gateway management interface, and both fit in the same checkbox. The artifact that distinguishes them is the response differential -- what the server did differently between two crafted requests -- and a pass/fail column cannot hold a differential. The checkbox form optimizes for evidence of diligence rather than evidence of testing, which is exactly what a negligent party and a diligent party both produce in court. When I review a prior assessment before a retest, checkbox completeness tells me nothing about whether the tester understood the application; the captured request-response pairs tell me everything, and they are the artifacts most templates discard.

## The differential standard

The model this repo enforces on every WSTG item is what I call the differential standard: a test has not happened until the record contains at least two requests and one differing response, and the finding is the difference -- not the endpoint, not the scanner verdict, not the tester's impression. The standard is short enough to remember and sharp enough to audit against. "Tested for IDOR" fails the standard; "GET /api/orders/1042 as user B returned order 1041's contents, while the same request as user A returned 1041's contents correctly -- differential is object ownership, not content" passes it. "Session management reviewed" fails; "session token ABC123 issued pre-auth, same value post-auth (WSTG-SESS-03)" passes. The model earns its place because it settles the argument that consumes every assessment's quality review. With juniors, it converts "I tested it" into a checkable artifact -- if there are no request pairs in the run log, the test did not happen, whatever the tracker says. The standard is the reason this repo's templates have a differential field and no pass/fail column at all.

## The guide's structure is an ordering problem

WSTG is organized by discipline -- Information Gathering (WSTG-INFO), Authentication and Testing (WSTG-ATHN), Authorization (WSTG-ATHZ), Session Management (WSTG-SESS), Input Validation (WSTG-INPV), Error Handling (WSTG-ERRH), Cryptography (WSTG-CRYP), Business Logic (WSTG-BUSL) -- not by attack sequence. Running it in order means testing authorization before you have enumerated the object identifiers that authorization controls, and testing input validation before you know which parser -- JSON, XML, template, SQL -- sits behind each parameter. The productive ordering is discovery-dense first: information gathering and identity management enumerate the surface that later chapters attack:

```
# WSTG-INFO before WSTG-ATHZ: enumerate what authorization controls
curl -s https://app.tld/robots.txt https://app.tld/sitemap.xml
curl -s https://app.tld/.well-known/openapi.json | jq -r '.paths | keys[]'
# only now does the ATHZ-04 object-ID work have targets to test
```

Checklists hide sequencing because they present a flat list, and flat lists are why checkbox-driven assessments find a random scatter of low-severity issues while missing the chained path from information disclosure (WSTG-INFO-05, endpoint documentation leakage) to session fixation (WSTG-SESS-03) to account takeover. The chain is the finding. A stored XSS worth Low becomes Critical when it executes in an admin queue; only an ordered methodology ever sees the queue.

## The arithmetic of checklist time

The full WSTG v4.2 checklist runs to roughly ninety test items across its categories, and the honest arithmetic of that number decides engagements. At a nominal fifteen minutes per item -- the pace of an experienced tester on a familiar application with no obstacles -- ninety items is about 22 hours of pure execution. Real engagements multiply that: each item needs surface discovery, two-account setup, and re-testing after fix discussions. Now the decision the arithmetic forces: a one-week assessment cannot honestly claim full WSTG coverage of a large estate, and proposals that promise it are selling the checkbox, not the coverage. The professional response is risk-ranked partial coverage, declared in the proposal: the authorization, session, and business-logic classes get deep coverage because they carry the high-severity findings; the information-gathering class gets automated sweep plus manual review; the cryptography class gets targeted checks (cipher suites, token entropy -- 128 bits of session ID entropy means a 2^64 birthday-bound search, which is why half-length session tokens matter) rather than exhaustive ones.

## Every WSTG item has a minimum evidentiary standard

Consider WSTG-BUSL, the chapter everyone marks tested and nobody can evidence. A real business-logic test is a state model: enumerate the transitions (coupon applied, order placed, refund issued, account linked), then test each transition under violation of its preconditions -- apply the coupon twice via a concurrent-request race, request the refund before payment settles, link an OAuth identity to another user's account. The evidence is a request pair showing the precondition violation and the server's acceptance:

```
# race pair: same coupon, two concurrent redemptions
curl -s -X POST https://app.tld/api/coupon/apply -H "Authorization: Bearer A" \
  -d '{"code":"WELCOME10"}' & \
curl -s -X POST https://app.tld/api/coupon/apply -H "Authorization: Bearer A" \
  -d '{"code":"WELCOME10"}' & wait
# two 200s with two discounts applied = the finding, evidenced
```

Contrast the checkbox form: "business logic reviewed: yes." The same standard applies everywhere in the guide. WSTG-ATHZ-04 (Insecure Direct Object References) is not tested until you hold two identities with different entitlements and a captured response showing one reading the other's object; WSTG-SESS-08 (session puzzling) is not tested until you have enumerated every session-relevant action -- logout, password change, email change, admin force-logout -- and replayed the old token after each.

The evidentiary standard is what separates a finding from an opinion, and it is also what makes findings survive triage. A developer who receives "race condition in coupon endpoint" with a concurrent request pair and two applied coupons cannot argue the point. WSTG tells you the category; only the evidence standard makes the category pay.

## The operator decision path across a WSTG-mapped engagement

The forks in a checklist-driven assessment are the same every time, and the wrong turns are predictable. Fork one: scanner first or manual first? The tempting option is the scanner, because it produces a findings list in an hour and the engagement clock is running. Wrong turn, for a subtle reason: scanner output anchors the tester -- once the tool has named twenty reflections, the human brain starts closing WSTG-INPV as "covered" and the unenumerated surface (the logic, the authorization, the object model) never gets the generative testing that finds the criticals. The right order is manual discovery first, scanner as a parallel sweep whose output gets deduplicated into the manual map, never the reverse. Fork two: one finding per class or exhaust the class? The tempting option is to log the first IDOR found and move on, because the class is "covered." Wrong turn: one IDOR is a bug; an object-ID enumeration that works across three endpoints is a design flaw, and the difference is worth 10x in severity and in what the client learns. Exhaust the class once the first differential is found -- the pattern generalizes mechanically. All three forks share one property: the tempting option optimizes the appearance of progress, and the differential standard is what makes the appearance checkable.

## Tag the finding with the test ID, not the scanner signature

The discipline this repo encodes: every finding carries its WSTG identifier -- WSTG-INPV-02 for stored injection, WSTG-SESS-08 for session puzzling, WSTG-ATHZ-02 for testing bypass of the authorization schema -- linked to the reproduced request, the response differential, and the impact chain. The ID does three jobs: it forces the tester to know which class of failure they are claiming, it gives the remediation owner a canonical reference for the fix pattern, and it makes cross-engagement metrics meaningful -- three consecutive engagements with WSTG-ATHZ-04 findings in the same product line is a systemic authorization-design problem, not three bugs.

Scanner findings and WSTG-tagged findings age differently. A scanner signature dies when the scanner updates or the endpoint changes; a properly evidenced WSTG-ATHZ-04 finding teaches the organization something permanent -- that their object-identifier scheme is guessable and their tenant filter lives in the frontend.

## Cost accounting: which WSTG classes are loud, which are free

The checklist doubles as a noise plan, because the classes differ enormously in what they spend. Information gathering is free -- robots, sitemaps, OpenAPI specs, certificate logs, all passive or near-passive, and they should be exhausted before anything that writes to an access log. Session and authorization testing are quiet: two accounts, a handful of crafted GETs, a differential that looks like ordinary traffic -- the entire ATHZ and SESS classes can be executed inside the noise envelope of one legitimate user's browsing. The loud classes are the input-validation and authentication extremes: fuzzing a parameter list at 200 requests per second, credential-stuffing a login form, or running the full injection canon against a WAF is an hour of uniform noise that every monitoring stack is built to flag -- and on a gray-box engagement the professional move is scheduling those windows with whitelisted tester IPs, which converts the noise into a detection-quality finding for free. Business-logic testing sits in the middle: a race pair is two requests and nearly silent, but a race won sixty times during automation tuning is a real state change in a production order system -- which is why race testing runs against staged data, with totals reconciled before the run is considered over. The rule that falls out of the ledger: exhaust the free and quiet classes first, because they feed the loud ones their targets, and an assessment that opens with the WAF-loud classes has spent its noise budget buying targets it could have had for nothing.

## What each class needs to count as tested

| WSTG class | Minimum evidence | Common counterfeit | Signal value |
|---|---|---|---|
| WSTG-ATHZ-04 (IDOR/BOLA) | two-account diff, foreign object returned 200 | "tested IDs manually" | high -- proves authz model |
| WSTG-BUSL (business logic) | request pair violating a state precondition | "reviewed logic" | high -- survives triage |
| WSTG-SESS-03 (fixation) | token value pre/post auth capture | "session flags checked" | medium |
| WSTG-INPV-02 (stored injection) | stored payload rendered in a second context | reflected scanner hit | high -- chain enabler |
| WSTG-ERRH-02 (stack traces) | error page naming framework/paths | "errors look fine" | low alone, chain fuel |
| WSTG-ATHN-02 (default creds) | vendor-default list per identified component | admin:admin once | medium -- proves census depth |

The counterfeit column is the honest part of this table: it lists what I most often find in prior assessments where the class was marked covered.

## Failure modes and how they announce themselves

Failure one: the race pair shows one 200 and one 429, and the junior logs "no race condition." The wrong recovery is closing the item; the right one is recognizing the 429 as rate limiting -- a control to bypass (parallel connections, distributed sources, or the single-packet trick on HTTP/2) -- and noting the limiter itself as the compensating control under test, because "rate limited" and "race-safe" are different claims. Failure two: the two-account setup fails because registration needs a corporate email domain or an SMS ring. Wrong recovery: test IDOR with one account and inferred IDs. Right recovery: ask the client for a second provisioned test account -- it costs them five minutes, and the differential standard is unsatisfiable without it, which makes the account request part of engagement logistics, not a nice-to-have. Failure three: the evidence captures exist but contain other users' real data from an over-eager IDOR probe -- the differential was demonstrated against production PII. Wrong recovery: ship the evidence as-is with a blush. Right recovery: redact the response body down to the ownership field, keep the headers and status codes intact, and note the redaction explicitly, because the differential lives in the ownership field, not the PII. Failure four, the one that gets firms sued: the previous assessment's checklist shows "pass" on a class, the new engagement finds a critical in that class, and the client asks what changed. The honest answer -- the prior marks were counterfeit against the differential standard -- must be delivered as a methodology finding, because the template that produced the counterfeit is usually the client's own procurement requirement.

## The checklist is for the client; the questions are for the tester

There is a legitimate use for the checklist form: coverage accounting after the fact and scope negotiation before it. "We will exercise all WSTG v4.2 classes applicable to a REST API with session authentication" is a useful proposal sentence. The error is letting the accounting artifact become the testing method. Testing is generative -- each response suggests the next request, and the best findings on any engagement are usually one step outside the enumerated list, in the gap between the guide's taxonomy and this application's actual logic -- and the checklist mapping in this repo exists to keep the guide honest. When every WSTG ID links to a real evidence pattern from real engagements, the checklist stops being a compliance costume and becomes a curriculum.

The highest-value retest I ever performed started with reading the previous assessor's checklist: eleven consecutive "pass" marks in the session management chapter, zero captured tokens anywhere in the appendix. The application had a full session-fixation chain that survived two assessments because it had passed a form twice. I do not conclude that the previous testers were lazy; I conclude that the template they were given made diligence and testing indistinguishable, and that is a template problem before it is a people problem.

A checkbox proves you visited the question; only a captured response differential proves you asked it -- and in this trade, the differential is the entire product.

---

**Hasan Adibara** -- Pentest Team Lead (MTN Irancell), Red Team Operations, Web & Network Penetration Testing. PTES / OWASP / MITRE ATT&CK.
