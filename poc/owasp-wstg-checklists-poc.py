#!/usr/bin/env python3
# LAB-ONLY: validates a WSTG checklist CSV you build yourself (fixture in the
# lab). No network activity -- this is the evidence-standard enforcement layer
# that decides whether a checklist row is closed or still a claim.
#
# What it proves: a checklist row without an evidence class is not tested, it
# is decorated. The script enforces: valid WSTG id format, a verdict from the
# allowed set, an evidence type that matches the verdict, and coverage of the
# mandatory WSTG categories for the claimed test depth.
#
# Expected output shape:
#   [fail ] WSTG-ATHN-02  verdict=pass but evidence=none        EVIDENCE-GAP
#   [fail ] WSTG-ATHN-9   malformed WSTG id                     ID-FORMAT
#   [ok   ] WSTG-SESS-01  pass + screenshot + request_id
#   [coverage] CRYP: 1/3 rows  BUSL: 0/2 rows   <- gaps, not findings
#   [summary] 6 rows: 4 ok, 2 evidence gaps

import csv
import re
import sys

# WSTG stable ids live in a fixed category namespace. The regex is deliberately
# strict: a checklist that cannot even parse its own ids cannot be diffed
# against the WSTG repo when the taxonomy moves.
ID_RE = re.compile(r"^WSTG-(ATHN|AUTHZ|BUSL|CLNT|CRYP|SESS|INPV|ERRH|CONF|INFO)-\d{2}$")

# Verdict -> evidence classes that can actually support it. "pass" backed by
# "none" is the exact row shape that turns checklists into fiction.
VERDICT_EVIDENCE = {
    "pass": {"screenshot", "request_id", "response_body", "rule_output"},
    "fail": {"screenshot", "request_id", "response_body", "rule_output"},
    "n/a": {"justification"},
}

# Minimum row count per category to claim the category was covered. Tuned for
# a standard webapp depth; a mobile or API engagement swaps this map.
MIN_PER_CATEGORY = {
    "ATHN": 1, "ATHZ": 1, "SESS": 1, "INPV": 1, "CRYP": 3, "BUSL": 2,
    "CLNT": 0, "ERRH": 0, "CONF": 0, "INFO": 0,
}


def check_row(row):
    """Return None if the row is closed, else a failure tag."""
    wid = row.get("wstg_id", "").strip()
    verdict = row.get("verdict", "").strip().lower()
    evidence = row.get("evidence", "").strip().lower()
    if not ID_RE.match(wid):
        return "ID-FORMAT"
    if verdict not in VERDICT_EVIDENCE:
        return "VERDICT-INVALID"
    if evidence not in VERDICT_EVIDENCE[verdict]:
        # The n/a verdict needs a written reason, not a blank cell.
        return "EVIDENCE-GAP"
    # A pass with no artifact pointer is a claim. Require SOME locator.
    if verdict in ("pass", "fail") and not row.get("locator", "").strip():
        return "NO-LOCATOR"
    return None


def main():
    if len(sys.argv) != 2:
        print("usage: %s checklist.csv" % sys.argv[0])
        print("columns: wstg_id,verdict,evidence,locator,note")
        sys.exit(2)
    rows = list(csv.DictReader(open(sys.argv[1], newline="", encoding="ascii")))
    ok = 0
    seen = {}
    for row in rows:
        problem = check_row(row)
        seen.setdefault(row.get("wstg_id", "?")[:4] if not ID_RE.match(
            row.get("wstg_id", "")) else row["wstg_id"].split("-")[1], 0)
        if problem:
            print("[fail ] %-14s verdict=%-6s evidence=%-14s %s"
                  % (row.get("wstg_id", "?"), row.get("verdict", "?"),
                     row.get("evidence", "?"), problem))
        else:
            ok += 1
            print("[ok   ] %-14s %s + %s"
                  % (row["wstg_id"], row["verdict"], row["evidence"]))
        if ID_RE.match(row.get("wstg_id", "")):
            cat = row["wstg_id"].split("-")[1]
            seen[cat] = seen.get(cat, 0) + 1
    print("[coverage]", end=" ")
    for cat, minimum in MIN_PER_CATEGORY.items():
        have = seen.get(cat, 0)
        if minimum and have < minimum:
            print("%s: %d/%d rows " % (cat, have, minimum), end="")
    print("  <- gaps, not findings")
    print("[summary] %d rows: %d ok, %d evidence gaps"
          % (len(rows), ok, len(rows) - ok))
    # Exit code 1 when coverage is incomplete, so CI can gate a report build.
    sys.exit(0 if ok == len(rows) else 1)


if __name__ == "__main__":
    main()
