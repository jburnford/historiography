"""Pilot thesis-topic coding: draw the stratified sample, write codebook.md, the JSON output
schema and the per-pass batch prompts.

Run from the repo root:  python3 data/field-research/canon-tests-2026-12-03/thesis-topics/prepare.py SCRATCH
SCRATCH = directory outside the repo for prompts sent to Sol (copies of prompts are also kept here).
Sol receives only: opaque item number, title, year, awarding country. Nothing else.
"""
import csv, json, math, random, sys, collections
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = Path("data/field-research/dissertation-citations-2026-10-11/dissertations.csv")
SEED = 20261203
PER_COUNTRY = 40
COUNTRIES = ["US", "CA", "GB", "BR", "FR"]
COUNTRY_NAME = {"US": "United States", "CA": "Canada", "GB": "United Kingdom", "BR": "Brazil", "FR": "France"}
BATCH = 25

cb = json.load(open(HERE / "codebook.json"))
scratch = Path(sys.argv[1])

# ---------- sample ----------
rows = [r for r in csv.DictReader(open(SRC, encoding="utf-8")) if r["in_analysis"] == "True" and r["country"] in COUNTRIES]
rng = random.Random(SEED)
sample = []
for c in COUNTRIES:
    pool = [r for r in rows if r["country"] == c]
    by_dec = collections.defaultdict(list)
    for r in pool:
        y = r["year"].strip()
        dec = (y[:3] + "0s") if y[:4].isdigit() else "unknown"
        by_dec[dec].append(r)
    # allocation proportional to sqrt(count) (oversamples older decades), min 1 for decades with >=10 theses
    decs = sorted(by_dec)
    w = {d: math.sqrt(len(by_dec[d])) if len(by_dec[d]) >= 10 else 0 for d in decs}
    tot = sum(w.values())
    raw = {d: PER_COUNTRY * w[d] / tot for d in decs}
    alloc = {d: (max(1, int(raw[d])) if w[d] else 0) for d in decs}
    # largest remainder to reach PER_COUNTRY
    while sum(alloc.values()) < PER_COUNTRY:
        d = max((d for d in decs if w[d]), key=lambda d: raw[d] - alloc[d])
        alloc[d] += 1
    while sum(alloc.values()) > PER_COUNTRY:
        d = max((d for d in decs if alloc[d] > 1), key=lambda d: alloc[d] - raw[d])
        alloc[d] -= 1
    for d in decs:
        sample += [(c, d, r) for r in rng.sample(by_dec[d], min(alloc[d], len(by_dec[d])))]

ids = rng.sample(range(100, 1000), len(sample))
out = []
for (c, d, r), n in zip(sample, ids):
    out.append({"item": f"T{n}", "thesis_id": r["id"], "country": c, "decade": d, "year": r["year"].strip(),
                "title": " ".join(r["title"].split())})
out.sort(key=lambda x: x["item"])
with open(HERE / "pilot-sample.csv", "w", newline="", encoding="utf-8") as f:
    w_ = csv.DictWriter(f, fieldnames=list(out[0]))
    w_.writeheader(); w_.writerows(out)

# ---------- codebook.md ----------
L = [f"# Thesis topic codebook ({cb['version']})", "", cb["purpose"], "", "## Rules", ""]
L += [f"- {x}" for x in cb["rules"]]
for facet, title in [("period", "Period studied (max 3)"), ("region", "Region studied (max 3)"), ("subfield", "Subfield (1 primary + up to 2 secondary)")]:
    L += ["", f"## {title}", "", "| code | label | definition |", "|---|---|---|"]
    L += [f"| `{x['code']}` | {x['label']} | {x['definition']} |" for x in cb[facet]]
L += ["", "Reconciliation with the 2026-10-31 draft (`data/field-research/topic-model-2026-10-31/subfields.json`): "
      "women + gender merged (gender recall was weakest in the judge evaluation, 0.56); economic + business merged; "
      "migration_ethnicity split into migration_diaspora and race_ethnicity (race_black absorbed); legal_crime split into "
      "law_crime and carceral_policing; arts_performance split into art_visual and music_performance; "
      "new: digital_methods, borderlands, human_rights, other; global_transnational moved to the region facet.", "",
      "## Other fields", "", "- `place`: free text, specific places named in the title, in English.",
      "- `confidence`: high / medium / low.", "- `uninformative`: true/false."]
(HERE / "codebook.md").write_text("\n".join(L) + "\n", encoding="utf-8")

# ---------- output schema ----------
codes = {f: [x["code"] for x in cb[f]] for f in ("period", "region", "subfield")}
item_schema = {
    "type": "object", "additionalProperties": False,
    "required": ["item", "period", "region", "place", "primary", "secondary", "confidence", "uninformative"],
    "properties": {
        "item": {"type": "string"},
        "period": {"type": "array", "items": {"type": "string", "enum": codes["period"]}},
        "region": {"type": "array", "items": {"type": "string", "enum": codes["region"]}},
        "place": {"type": "string"},
        "primary": {"type": "string", "enum": codes["subfield"]},
        "secondary": {"type": "array", "items": {"type": "string", "enum": codes["subfield"]}},
        "confidence": {"type": "string", "enum": ["high", "medium", "low"]},
        "uninformative": {"type": "boolean"},
    },
}
schema = {"type": "object", "additionalProperties": False, "required": ["items"],
          "properties": {"items": {"type": "array", "items": item_schema}}}
(scratch / "schema.json").write_text(json.dumps(schema, indent=1))
(HERE / "output-schema.json").write_text(json.dumps(schema, indent=1))

# ---------- prompts ----------
def codelist(f):
    return "\n".join(f"- {x['code']}: {x['label']}. {x['definition']}" for x in cb[f])

HEAD = f"""You are coding history doctoral dissertations by topic, using ONLY each dissertation's title, year and the country of the awarding university. Do not search, browse, run commands or read files; answer from the title alone. Titles may be in English, French, Portuguese or other languages.

For each item, return:
- period: 1 to 3 codes from the PERIOD list
- region: 1 to 3 codes from the REGION list
- place: specific places named or unambiguously implied in the title, in English, separated by "; " (empty string if none)
- primary: exactly 1 code from the SUBFIELD list
- secondary: 0 to 2 further SUBFIELD codes, not repeating primary
- confidence: high, medium or low
- uninformative: true or false

Rules:
{chr(10).join('- ' + r for r in cb['rules'])}

PERIOD codes:
{codelist('period')}

REGION codes:
{codelist('region')}

SUBFIELD codes:
{codelist('subfield')}

Use these codes exactly; no other values. Return one object per item, every item exactly once, with the item number unchanged, as JSON matching the output schema: {{"items": [...]}}.

ITEMS (one JSON object per line):
"""

for p, seed in [(1, SEED + 1), (2, SEED + 2)]:
    items = list(out)
    random.Random(seed).shuffle(items)
    pdir = scratch / f"pass{p}"; pdir.mkdir(parents=True, exist_ok=True)
    keep = HERE / "prompts" / f"pass{p}"; keep.mkdir(parents=True, exist_ok=True)
    for b in range(0, len(items), BATCH):
        lines = [json.dumps({"item": x["item"], "title": x["title"], "year": x["year"] or "unknown",
                             "country": COUNTRY_NAME[x["country"]]}, ensure_ascii=False) for x in items[b:b + BATCH]]
        txt = HEAD + "\n".join(lines) + "\n"
        name = f"batch{b // BATCH + 1:02d}.txt"
        (pdir / name).write_text(txt, encoding="utf-8")
        (keep / name).write_text(txt, encoding="utf-8")

print(len(out), collections.Counter((x["country"], x["decade"]) for x in out))
