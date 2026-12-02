# Thompson split: E. J. Thompson's corpus person (2026-12-02) — NOT APPLIED

The owner split the corpus bucket `thompson|edward` by title (person-splits.csv, 22 rules, commit 98a9ae0e):
`#john` (E. J. Thompson, India works), `#maunde` (Edward Maunde Thompson: Hatton, Cocks), `#1738` (The Courtesan),
and E. P. Thompson's works to `thompson|edward p` (p-380). The corpus graph was rebuilt with the rules on 2026-12-02.

`01-attach-ej-thompson.json`: one attach, `diss-person:thompson|edward#john` → p-193388 (Thompson, Edward John, 1886-1946,
lcnaf n50008340). Corpus persons are anchored as `diss-person:<corpus key>` anchors (how the canon maps and other
readers resolve them via `State.lookup`); the one earlier `#` split person in the log (`white|richard#australia`,
p-140876) was recorded as a member only, which lookups do not resolve, so the anchor form is used here.
No proposal for `#maunde` or `#1738` (no existing key checked) nor for E. P. (his works now sit on `thompson|edward p`,
already anchored to p-380).

Dry run: `python3 scripts/keylog_dryrun.py data/identifiers/thompson-split-2026-12-02/01-attach-ej-thompson.json`
(output in dry-run.txt). Apply: `identifiers.py apply` on the owner's word only.
