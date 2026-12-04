"""Codebook-v2 Sol runs: stage item sets and prompts, collect/validate checkpoints, requeue dropped items.

Run from repo root, always in the foreground under the heavy lock:
  python3 .../solv2.py stage {retest,probe,full,valsample} SCRATCH
  python3 .../solv2.py collect {retest,probe,full} SCRATCH
Sol sees only: opaque item number, title, year, awarding country.
Item registries (item -> dissertation id) and validated per-batch checkpoints live in runs/<name>/ in the repo;
prompts and raw Codex output live under SCRATCH (outside the repo).
"""
import csv, json, math, random, re, sys, collections
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = Path("data/field-research/dissertation-citations-2026-10-11/dissertations.csv")
SEED = 20261203
BATCH = 25
CB = json.load(open(HERE / "codebook-v2.json"))
CODES = {f: {x["code"] for x in CB[f]} for f in ("period", "region", "subfield", "region_basis")}
SECONDARY_ONLY = {x["code"] for x in CB["subfield"] if x.get("secondary_only")}
CNAME = {"US": "United States", "CA": "Canada", "GB": "United Kingdom", "BR": "Brazil", "FR": "France", "DE": "Germany",
         "SE": "Sweden", "MX": "Mexico", "IT": "Italy", "ES": "Spain", "AU": "Australia", "BE": "Belgium", "PT": "Portugal",
         "CO": "Colombia", "GR": "Greece", "FI": "Finland", "ZA": "South Africa", "LV": "Latvia", "AR": "Argentina",
         "PL": "Poland", "HU": "Hungary", "IE": "Ireland", "CH": "Switzerland", "TR": "Turkey", "MT": "Malta",
         "KZ": "Kazakhstan", "ZZ": "unknown"}

STOP = {
    "en": "the of and in a an to for on at from with between their its".split(),
    "fr": "le la les des du et une dans pour sur aux entre au d' l' leur".split(),
    "pt": "da do das dos e em na no nas nos uma para sobre ao pela pelo entre".split(),
    "es": "el la los las del y en una para sobre al por entre su sus".split(),
    "de": "der die das und im in den dem des von zur zum mit für ein eine zwischen".split(),
    "sv": "och i av för med till på en ett om från under mellan det den".split(),
    "it": "il la le gli dei delle della del e in un una per tra nel nella di".split(),
}
def lang(t):
    w = re.findall(r"[a-zà-ÿäöåß']+", t.lower())
    s = {k: sum(x in v for x in w) for k, v in STOP.items()}
    # disambiguate shared words by unique-word counts
    uniq = {k: sum(x in set(v) - set().union(*(set(STOP[o]) for o in STOP if o != k)) for x in w) for k, v in STOP.items()}
    best = max(STOP, key=lambda k: (uniq[k], s[k]))
    return best if s[best] else "en"

def rows():
    return [r for r in csv.DictReader(open(SRC, encoding="utf-8")) if r["in_analysis"] == "True"]

def clean(t): return " ".join(t.split())

def codelist(f):
    return "\n".join(f"- {x['code']}: {x['label']}. {x['definition']}" + (" (secondary only)" if x.get("secondary_only") else "") for x in CB[f])

HEAD = f"""You are coding history doctoral dissertations by topic, using ONLY each dissertation's title, year and the country of the awarding university. Do not search, browse, run commands or read files; answer from the title alone. Titles may be in any language.

For each item, return:
- period: 1 to 3 codes from the PERIOD list
- region: 1 to 3 codes from the REGION list
- region_basis: named, inferred or not_determinable
- place: specific places named or unambiguously implied in the title, in English, separated by "; " (empty string if none)
- primary: exactly 1 code from the SUBFIELD list (not social, not cultural)
- secondary: 0 to 2 further SUBFIELD codes, not repeating primary
- confidence: high, medium or low
- uninformative: true or false
- not_history: true or false

Rules:
{chr(10).join('- ' + r for r in CB['rules'])}

PERIOD codes:
{codelist('period')}

REGION codes:
{codelist('region')}

SUBFIELD codes:
{codelist('subfield')}

Use these codes exactly; no other values. Return one object per item, every item exactly once, with the item number unchanged, as JSON matching the output schema: {{"items": [...]}}.

ITEMS (one JSON object per line):
"""

def write_prompts(items, pdir, prefix="batch", seed=SEED):
    pdir.mkdir(parents=True, exist_ok=True)
    items = list(items); random.Random(seed).shuffle(items)
    n = 0
    for b in range(0, len(items), BATCH):
        lines = [json.dumps({"item": x["item"], "title": x["title"], "year": x["year"] or "unknown",
                             "country": CNAME.get(x["country"], x["country"])}, ensure_ascii=False) for x in items[b:b + BATCH]]
        (pdir / f"{prefix}{b // BATCH + 1:04d}.txt").write_text(HEAD + "\n".join(lines) + "\n", encoding="utf-8")
        n += 1
    return n

def save_registry(name, items):
    d = HERE / "runs" / name; d.mkdir(parents=True, exist_ok=True)
    with open(d / "items.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["item", "thesis_id", "country", "year", "title"]); w.writeheader(); w.writerows(items)

def load_registry(name):
    return {r["item"]: r for r in csv.DictReader(open(HERE / "runs" / name / "items.csv", encoding="utf-8"))}

def stage(name, S):
    if name == "retest":
        items = [{"item": r["item"], "thesis_id": r["thesis_id"], "country": r["country"], "year": r["year"], "title": r["title"]}
                 for r in csv.DictReader(open(HERE / "pilot-sample.csv", encoding="utf-8"))]
    elif name == "probe":
        R = rows(); rng = random.Random(SEED + 7); items = []
        ids = rng.sample(range(100, 1000), 100)
        for grp, cs in (("DE", ["DE"]), ("SE", ["SE"]), ("ES", ["MX", "ES", "CO", "AR"]), ("IT", ["IT"])):
            pool = [r for r in R if r["country"] in cs]
            # prefer titles in the group's language so the probe tests the language
            want = {"DE": "de", "SE": "sv", "ES": "es", "IT": "it"}[grp]
            inlang = [r for r in pool if lang(r["title"]) == want]
            pick = rng.sample(inlang, min(25, len(inlang)))
            if len(pick) < 25: pick += rng.sample([r for r in pool if r not in pick], 25 - len(pick))
            for r in pick:
                items.append({"item": f"P{ids.pop()}", "thesis_id": r["id"], "country": r["country"], "year": r["year"].strip(), "title": clean(r["title"])})
    elif name == "full":
        R = rows(); rng = random.Random(SEED + 11)
        ids = rng.sample(range(10000, 100000), len(R))
        items = [{"item": f"F{i}", "thesis_id": r["id"], "country": r["country"], "year": r["year"].strip(), "title": clean(r["title"])}
                 for i, r in zip(ids, R)]
    elif name == "valsample":
        reg = load_registry("full")
        seen = {r["thesis_id"] for r in csv.DictReader(open(HERE / "pilot-sample.csv", encoding="utf-8"))}
        seen |= {r["thesis_id"] for r in load_registry("probe").values()}
        pool = collections.defaultdict(list)
        for r in reg.values():
            if r["thesis_id"] not in seen:
                c = r["country"] if r["country"] in ("US", "GB", "BR", "CA", "FR", "DE", "SE", "MX") else "other"
                pool[c].append(r)
        w = {c: math.sqrt(len(v)) for c, v in pool.items()}; tot = sum(w.values())
        alloc = {c: round(1200 * w[c] / tot) for c in pool}
        diff = 1200 - sum(alloc.values()); alloc[max(alloc, key=alloc.get)] += diff
        rng = random.Random(SEED + 13); pick = []
        for c in sorted(pool): pick += rng.sample(pool[c], alloc[c])
        rng.shuffle(pick)
        d = HERE / "validity"; d.mkdir(exist_ok=True)
        with open(d / "validity-sample.csv", "w", newline="", encoding="utf-8") as f:
            wr = csv.DictWriter(f, fieldnames=["item", "thesis_id", "country", "year", "title"]); wr.writeheader(); wr.writerows(pick)
        # blind worksheets for the Opus coder: item, title, year, country only (100 per sheet)
        for b in range(0, len(pick), 100):
            with open(Path(S) / f"opus-sheet{b // 100 + 1:02d}.txt", "w", encoding="utf-8") as f:
                for r in pick[b:b + 100]: f.write(f"{r['item']}\t{r['year'] or '?'}\t{r['country']}\t{r['title']}\n")
        print({c: alloc[c] for c in sorted(alloc)}); return
    save_registry(name, items)
    n = write_prompts(items, Path(S) / "work" / name)
    print(name, len(items), "items,", n, "batches")

def validate(it):
    errs = []
    for f in ("period", "region"):
        if not it[f] or len(it[f]) > 3 or any(c not in CODES[f] for c in it[f]): errs.append(f)
        if "not_determinable" in it[f] and len(it[f]) > 1: errs.append(f + "_nd_mixed")
    if it["region_basis"] not in CODES["region_basis"]: errs.append("region_basis")
    if it["primary"] not in CODES["subfield"] or it["primary"] in SECONDARY_ONLY: errs.append("primary")
    if len(it["secondary"]) > 2 or any(c not in CODES["subfield"] for c in it["secondary"]) or it["primary"] in it["secondary"]: errs.append("secondary")
    return errs

def collect(name, S):
    reg = load_registry(name)
    raw = Path(S) / "out" / name; ck = HERE / "runs" / name / "checkpoints"; ck.mkdir(parents=True, exist_ok=True)
    stats = collections.Counter(); got = {}
    for f in sorted(raw.glob("*.json")):
        try:
            data = json.load(open(f))["items"]
        except Exception:
            stats["unparsable batch (deleted for rerun)"] += 1; f.unlink(); continue
        keep = []
        for it in data:
            if it.get("item") not in reg: stats["unknown item id"] += 1; continue
            e = validate(it)
            if e: stats["invalid item: " + ",".join(e)] += 1; continue
            keep.append(it)
        (ck / f.name).write_text(json.dumps({"items": keep}, ensure_ascii=False), encoding="utf-8")
    for f in sorted(ck.glob("*.json")):
        for it in json.load(open(f))["items"]:
            if it["item"] in got: stats["duplicate item (first kept)"] += 1; continue
            got[it["item"]] = it
    missing = sorted(set(reg) - set(got))
    stats["coded"] = len(got); stats["missing"] = len(missing)
    # items in batches that have not come back yet will be rerun as they are; only items dropped from a
    # returned batch are requeued, into new batches named requeue<round>_NNNN
    wd = Path(S) / "work" / name
    pending = set()
    for p in wd.glob("*.txt"):
        if not (ck / (p.stem + ".json")).exists():
            pending |= set(re.findall(r'"item": "([A-Z]\d+)"', p.read_text(encoding="utf-8")))
    stats["pending (batch not yet returned)"] = len(set(missing) & pending)
    dropped = [i for i in missing if i not in pending]
    stats["dropped from returned batches"] = len(dropped)
    if dropped:
        rnd = 1 + max([int(p.name[7:9]) for p in wd.glob("requeue*.txt")] or [0])
        todo = [reg[i] for i in dropped]
        n = write_prompts(todo, wd, prefix=f"requeue{rnd:02d}_", seed=SEED + rnd)
        stats[f"requeue round {rnd} batches written"] = n
    (HERE / "runs" / name / "collect-status.json").write_text(json.dumps(stats, indent=1))
    print(json.dumps(stats, indent=1))

if __name__ == "__main__":
    cmd, name, S = sys.argv[1:4]
    {"stage": stage, "collect": collect}[cmd](name, S)
