The OWASP Web Security Testing Guide is the most cited and least read document in application security. Teams print the checklist, hand it to a junior, and receive a spreadsheet of "pass" marks that certify nothing. My thesis after twelve years of web testing: WSTG is not a checklist -- it is a taxonomy of questions, and the value is in how each question is asked against a specific application. This repo maps the guide to findings and evidence because the mapping is where the engineering lives; the checklist itself is free.

## A checklist that cannot fail is not a test

The mechanism: most WSTG adaptations turn each item into a yes/no field. "WSTG-ATHN-02: Default credentials -- Pass." The pass/fail form removes the only information that matters: what was actually attempted, against which endpoint, with what response. A default-credential test against `admin:admin` on a login page behind a WAF lockout is a different act from spraying vendor-default passwords against a discovered API gateway management interface, and both fit in the same checkbox.

The second-order meaning: the checkbox form optimizes for evidence of diligence rather than evidence of testing, which is exactly what a negligent party and a diligent party both produce in court. When I review a prior assessment before a retest, checkbox completeness tells me nothing about whether the tester understood the application. Response differential -- what the server did differently between two crafted requests -- is the actual test artifact, and it does not fit in a pass/fail column.

## The guide's structure is an ordering problem

The mechanism: WSTG is organized by discipline (Information Gathering, Authentication, Authorization, Session Management, Input Validation, Error Handling, Cryptography, Business Logic), not by attack sequence. Running it in order means you test authorization before you have enumerated the object identifiers that authorization controls, and you test input validation before you know which parser -- JSON, XML, template, SQL -- sits behind each parameter. The productive ordering is discovery-dense chapters first: information gathering and identity management enumerate the surface that later chapters attack.

The second-order meaning: checklists hide sequencing because they present a flat list, and flat lists are why checkbox-driven assessments find a random scatter of low-severity issues while missing the chained path from information disclosure to session fixation to account takeover. The chain is the finding. A stored XSS worth Low becomes Critical when it executes in an admin queue; only an ordered methodology sees the queue.

## Every WSTG item has a minimum evidentiary standard

The mechanism: consider WSTG-BUSL (Business Logic) -- the chapter everyone marks "tested" and nobody can evidence. A real business-logic test is a state model: enumerate the transitions (coupon applied, order placed, refund issued, account linked), then test each transition under violation of its preconditions (apply coupon twice via race, refund before payment settles, link an OAuth identity to another user's account). The evidence is a request pair showing the precondition violation and the server's acceptance. Contrast that with the checkbox form: "business logic reviewed: yes."

The second-order meaning: the evidentiary standard is what separates a finding from an opinion, and it is also what makes findings survive triage. A developer who receives "race condition possible in coupon endpoint" with a concurrent-request pair and two applied coupons cannot argue the point. The same finding written as speculation gets closed as theoretical and stays exploitable. WSTG tells you the category; only the evidence standard makes the category pay.

## Mapped findings must carry the test ID, not the scanner signature

The mechanism: the discipline this repo encodes is tagging every finding with its WSTG identifier -- WSTG-INPV-02 for stored injection, WSTG-SESS-08 for session puzzling, WSTG-ATHZ-02 for bypassing authorization schema -- and linking the ID to the reproduced request, the response differential, and the impact chain. The ID does three jobs: it forces the tester to know which class of failure they are claiming, it gives the remediation owner a canonical reference for the fix pattern, and it makes cross-engagement metrics meaningful.

The second-order meaning: scanner findings and WSTG-tagged findings age differently. A scanner signature dies when the scanner updates or the endpoint changes; a properly evidenced WSTG-ATHZ-02 finding teaches the organization something permanent -- that their object-identifier scheme is guessable and their tenant filter lives in the frontend. That second kind of finding is why mature clients re-engage the same testers: they are buying compounding understanding, not a fresh scan.

## The checklist is for the client; the questions are for the tester

There is a legitimate use for the checklist form: coverage accounting after the fact, and scope negotiation before it. "We will exercise all WSTG v4.2 classes applicable to a REST API with session auth" is a useful sentence for a proposal. The error is letting the accounting artifact become the testing method. Testing is generative -- each response suggests the next request, and the best findings on any engagement are usually one step outside the enumerated list, in the gap between the guide's taxonomy and this application's actual logic.

That is also why the mapping in this repo exists: to keep the guide honest. When every WSTG ID links to a real evidence pattern from real engagements, the checklist stops being a compliance costume and becomes a curriculum. New testers learn what a question looks like when it is asked properly; clients learn what "tested" was supposed to mean.

The takeaway I will attach my name to: a checkbox proves you visited the question; only a captured response differential proves you asked it -- and in this trade, the differential is the entire product.
