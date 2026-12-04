# OWASP WSTG Practical Checklists

The OWASP Web Security Testing Guide transformed into working checklists: what
to actually test, what evidence to capture, and what most engagements skip.
WSTG is the best reference in web testing and the least operational, because
it is an encyclopedia where engagements need a sequence; this repository is
the translation layer.

## Format per control

Every control carries five fields. The WSTG ID and title anchor it to the
reference, because clients and auditors both track by ID. What to do
concretizes the test steps past the reference's generality: not "test
authorization" but the exact requests to send with which identities. Evidence
to capture names the request and response pairs that make the finding
defensible, because evidence chosen during the test is the difference between
a finding and a claim. Common miss documents how the test usually gets skipped
or botched, written from engagements rather than theory. Severity anchors
state what makes the finding low versus critical in practice, which kills the
majority of severity arguments before they start.

## The checks that get skipped

Business logic (WSTG-BUSL) is the highest-yield category with no tooling, and
the checklist gives it the most concrete treatment for exactly that reason:
rate logic, workflow bypass, negative values, and the sequencing tricks that
only a human following the application's intent can find. Session management
(WSTG-SESS) is second: fixation and invalidation across password change and
logout, where most applications fail at least one and almost none are tested
on all transitions. Horizontal authorization (WSTG-ATHZ) is third: object-ID
access tested once per application instead of per endpoint class, which is how
the tenth endpoint keeps the bug the first nine had fixed. Error handling
(WSTG-ERRH) is fourth and perpetually underrated: error pages as an
information disclosure surface, and the checklist treats stack traces as a
finding class with its own evidence standard rather than as noise.

## Coverage tracking

The checklist exports to CSV for per-engagement coverage tracking: which
controls were tested, by whom, with what result. Uncovered controls are
explicitly marked, not silently dropped, because the difference between "not
tested" and "tested, no finding" is the difference between a scoping
conversation and a false assurance. The coverage file ships with the report;
clients that mature past the first engagement start requesting it, and it is
the artifact that lets the next engagement start where evidence says the gaps
are rather than where the proposal template says.

## Why checklists do not kill creativity

The checklist is the floor, not the ceiling. It guarantees nothing important
is forgotten; it does not limit what else gets tested. The best testers run
the floor first, then follow the application's own logic wherever it leads,
and the checklist's role in that flow is to make the floor fast enough that
the ceiling gets hours. Teams that fear checklists are usually teams that have
only seen them used as bureaucracy; used as a floor, they are the opposite:
the thing that buys the freedom to follow the interesting bugs.

## Scope and authorization

The checklists govern authorized web assessments and assume the scoping,
evidence, and disclosure discipline of the engagement they serve. Severity
anchors are starting points calibrated against the client's context, and the
checklist expects that calibration rather than pretending one set of anchors
fits every estate.
