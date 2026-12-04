"""Parse the two Sol passes and write pass1.json, pass2.json, agreement.md, pilot-eyeball.md.
Run from repo root:  python3 data/field-research/canon-tests-2026-12-03/thesis-topics/analyse.py SCRATCH
"""
import csv, json, random, re, sys, collections
from pathlib import Path

HERE = Path(__file__).resolve().parent
S = Path(sys.argv[1])
cb = json.load(open(HERE / "codebook.json"))
CODES = {f: {x["code"] for x in cb[f]} for f in ("period", "region", "subfield")}
sample = {r["item"]: r for r in csv.DictReader(open(HERE / "pilot-sample.csv", encoding="utf-8"))}

FR = {"de", "la", "le", "les", "des", "et", "du", "en", "au", "aux", "une", "un", "à", "dans", "pour", "entre", "sur", "l'", "d'"}
PT = {"de", "da", "do", "das", "dos", "e", "em", "na", "no", "nas", "nos", "uma", "um", "para", "entre", "sobre", "à", "ao", "pela", "pelo"}
EN = {"the", "of", "and", "in", "a", "an", "to", "for", "on", "at", "from", "with", "between"}
def lang(t):
    w = re.findall(r"[a-zà-ÿ']+", t.lower())
    s = {"en": sum(x in EN for x in w), "fr": sum(x in FR - PT for x in w) + sum(x in ("les", "des", "du", "et") for x in w),
         "pt": sum(x in PT - FR for x in w) + sum(x in ("da", "do", "dos", "das", "e") for x in w)}
    return max(s, key=s.get) if max(s.values()) else "en"

problems = collections.Counter(); notes = []
passes = {}
for p in ("pass1", "pass2"):
    got = {}
    for f in sorted((S / "out" / p).glob("*.json")):
        try:
            data = json.load(open(f))["items"]
        except Exception as e:
            problems[f"{p}: unparsable batch"] += 1; notes.append(f"{p}/{f.name}: {e}"); continue
        for it in data:
            i = it.get("item")
            if i not in sample: problems[f"{p}: unknown item id"] += 1; continue
            if i in got: problems[f"{p}: duplicate item"] += 1; continue
            for fac in ("period", "region"):
                bad = [c for c in it[fac] if c not in CODES[fac]]
                if bad: problems[f"{p}: out-of-vocabulary {fac}"] += 1
                if len(it[fac]) > 3: problems[f"{p}: >3 {fac} codes"] += 1
                if len(it[fac]) == 0: problems[f"{p}: empty {fac}"] += 1
                if "not_determinable" in it[fac] and len(it[fac]) > 1: problems[f"{p}: not_determinable mixed with codes ({fac})"] += 1
            for c in [it["primary"]] + it["secondary"]:
                if c not in CODES["subfield"]: problems[f"{p}: out-of-vocabulary subfield"] += 1
            if len(it["secondary"]) > 2: problems[f"{p}: >2 secondary"] += 1
            if it["primary"] in it["secondary"]: problems[f"{p}: primary repeated in secondary"] += 1
            got[i] = it
    miss = sorted(set(sample) - set(got))
    if miss: problems[f"{p}: items missing"] += len(miss); notes.append(f"{p} missing: {miss}")
    passes[p] = got
    rows = [dict(item=i, **{k: v for k, v in got[i].items() if k != "item"}) for i in sorted(got)]
    (HERE / f"{p}.json").write_text(json.dumps({"model": "gpt-6.2-astra via codex exec (reasoning effort high), no web search",
                                                "items": rows}, ensure_ascii=False, indent=1), encoding="utf-8")

A, B = passes["pass1"], passes["pass2"]
both = sorted(set(A) & set(B))

def kappa(pairs):
    n = len(pairs)
    if not n: return float("nan")
    po = sum(a == b for a, b in pairs) / n
    ca = collections.Counter(a for a, _ in pairs); cb_ = collections.Counter(b for _, b in pairs)
    pe = sum(ca[k] * cb_[k] for k in ca) / n / n
    return (po - pe) / (1 - pe) if pe < 1 else 1.0

def jac(a, b):
    a, b = set(a), set(b)
    return len(a & b) / len(a | b) if a | b else 1.0

def facet_stats(items, fac):
    if fac == "primary":
        pr = [(A[i]["primary"], B[i]["primary"]) for i in items]
        len_ = sum(A[i]["primary"] == B[i]["primary"] or A[i]["primary"] in B[i]["secondary"] or B[i]["primary"] in A[i]["secondary"] for i in items)
        allset = [jac([A[i]["primary"]] + A[i]["secondary"], [B[i]["primary"]] + B[i]["secondary"]) for i in items]
        return {"n": len(items), "exact": sum(a == b for a, b in pr) / len(items), "kappa": kappa(pr),
                "lenient": len_ / len(items), "all3_jaccard": sum(allset) / len(items)}
    pr = [(tuple(sorted(A[i][fac])), tuple(sorted(B[i][fac]))) for i in items]
    codes = sorted(CODES[fac])
    pck = []
    for c in codes:
        bp = [(c in A[i][fac], c in B[i][fac]) for i in items]
        if sum(a or b for a, b in bp) >= 5: pck.append(kappa(bp))
    return {"n": len(items), "exact": sum(a == b for a, b in pr) / len(items), "kappa_set": kappa(pr),
            "kappa_percode_mean": sum(pck) / len(pck) if pck else float("nan"),
            "jaccard": sum(jac(a, b) for a, b in pr) / len(items), "any_overlap": sum(bool(set(a) & set(b)) for a, b in pr) / len(items)}

def fmt(x): return "n/a" if x != x else f"{x:.2f}"

L = ["# Thesis topic pilot: agreement between two Sol passes", "",
     f"Sample: {len(sample)} theses (`pilot-sample.csv`), coded twice from title + year + awarding country only, "
     "different shuffled order and batch composition per pass (8 batches of 25 per pass). "
     "Model: gpt-6.2-astra via `codex exec` (reasoning effort high, read-only sandbox, no web search), output constrained by `output-schema.json`.", "",
     f"Items coded in both passes: {len(both)}.", "", "## Validity", ""]
L += [f"- {k}: {v}" for k, v in sorted(problems.items())] or ["- none"]
L += ["- (Out-of-vocabulary codes were structurally prevented by the JSON schema enum; this checks it held.)"] + [f"- {n}" for n in notes]
L += ["", "## Overall agreement", "", "Kappa for multi-selects treats the whole code set as one label (`kappa_set`, strict); `kappa_percode_mean` averages a presence/absence kappa over codes used at least 5 times.", ""]
L += ["| facet | n | exact | kappa | per-code kappa (mean) | Jaccard | any overlap |", "|---|---|---|---|---|---|---|"]
for fac in ("period", "region"):
    s = facet_stats(both, fac)
    L.append(f"| {fac} | {s['n']} | {fmt(s['exact'])} | {fmt(s['kappa_set'])} | {fmt(s['kappa_percode_mean'])} | {fmt(s['jaccard'])} | {fmt(s['any_overlap'])} |")
s = facet_stats(both, "primary")
L += ["", "| primary subfield | n | exact | kappa | primary in other's primary/secondary | Jaccard of all 3 subfield codes |", "|---|---|---|---|---|---|",
      f"| all | {s['n']} | {fmt(s['exact'])} | {fmt(s['kappa'])} | {fmt(s['lenient'])} | {fmt(s['all3_jaccard'])} |"]

def breakdown(title, keyf):
    groups = collections.defaultdict(list)
    for i in both: groups[keyf(i)].append(i)
    out = ["", f"## By {title}", "", "| group | n | period exact | period Jaccard | region exact | region Jaccard | primary exact | primary kappa | primary lenient |", "|---|---|---|---|---|---|---|---|---|"]
    for g in sorted(groups, key=lambda g: (-len(groups[g]), str(g))):
        it = groups[g]; p = facet_stats(it, "period"); r = facet_stats(it, "region"); q = facet_stats(it, "primary")
        out.append(f"| {g} | {len(it)} | {fmt(p['exact'])} | {fmt(p['jaccard'])} | {fmt(r['exact'])} | {fmt(r['jaccard'])} | {fmt(q['exact'])} | {fmt(q['kappa'])} | {fmt(q['lenient'])} |")
    return out

L += breakdown("awarding country", lambda i: sample[i]["country"])
L += breakdown("title language (stopword guess)", lambda i: lang(sample[i]["title"]))
L += breakdown("pass-1 confidence", lambda i: A[i]["confidence"])
L += breakdown("confidence in both passes", lambda i: A[i]["confidence"] + "/" + B[i]["confidence"] if A[i]["confidence"] == B[i]["confidence"] else "differs")
L += breakdown("decade", lambda i: sample[i]["decade"])

# confidence + uninformative
L += ["", "## Confidence and uninformative flags", ""]
for p, X in (("pass1", A), ("pass2", B)):
    c = collections.Counter(X[i]["confidence"] for i in both)
    L.append(f"- {p}: confidence " + ", ".join(f"{k} {c[k]}" for k in ("high", "medium", "low")) +
             f"; uninformative {sum(X[i]['uninformative'] for i in both)} ({sum(X[i]['uninformative'] for i in both)/len(both):.1%})")
L.append(f"- uninformative in both: {sum(A[i]['uninformative'] and B[i]['uninformative'] for i in both)}; in either: {sum(A[i]['uninformative'] or B[i]['uninformative'] for i in both)}")
L.append(f"- period not_determinable (either pass): {sum(('not_determinable' in A[i]['period']) or ('not_determinable' in B[i]['period']) for i in both)}; region not_determinable (either pass): {sum(('not_determinable' in A[i]['region']) or ('not_determinable' in B[i]['region']) for i in both)}")

# per-subfield
L += ["", "## Primary subfield by code", "", "Use = times chosen as primary (pass1 + pass2); agree = items where both passes chose it; consistency = 2*agree/use.", "",
      "| code | use | agree | consistency | in any of 3 codes, both passes / either |", "|---|---|---|---|---|"]
use = collections.Counter(); agree = collections.Counter(); anyb = collections.Counter(); anye = collections.Counter()
for i in both:
    use[A[i]["primary"]] += 1; use[B[i]["primary"]] += 1
    if A[i]["primary"] == B[i]["primary"]: agree[A[i]["primary"]] += 1
    sa = {A[i]["primary"], *A[i]["secondary"]}; sb = {B[i]["primary"], *B[i]["secondary"]}
    for c in sa & sb: anyb[c] += 1
    for c in sa | sb: anye[c] += 1
for c in sorted(CODES["subfield"], key=lambda c: (-use[c], c)):
    if use[c] or anye[c]:
        L.append(f"| {c} | {use[c]} | {agree[c]} | {fmt(2*agree[c]/use[c]) if use[c] else 'n/a'} | {anyb[c]}/{anye[c]} |")
unused = sorted(c for c in CODES["subfield"] if not anye[c])
L.append(""); L.append("Never used in either pass: " + (", ".join(unused) or "none"))

# region by code
L += ["", "## Region codes", "", "| code | items with code in both / either |", "|---|---|"]
rb = collections.Counter(); re_ = collections.Counter()
for i in both:
    for c in set(A[i]["region"]) & set(B[i]["region"]): rb[c] += 1
    for c in set(A[i]["region"]) | set(B[i]["region"]): re_[c] += 1
for c in sorted(re_, key=lambda c: -re_[c]): L.append(f"| {c} | {rb[c]}/{re_[c]} |")
L += ["", "## Period codes", "", "| code | items with code in both / either |", "|---|---|"]
pb = collections.Counter(); pe = collections.Counter()
for i in both:
    for c in set(A[i]["period"]) & set(B[i]["period"]): pb[c] += 1
    for c in set(A[i]["period"]) | set(B[i]["period"]): pe[c] += 1
for c in sorted(pe, key=lambda c: -pe[c]): L.append(f"| {c} | {pb[c]}/{pe[c]} |")

# confusion
L += ["", "## Most frequently swapped primary subfields", "", "Unordered pairs of disagreeing primaries; 'covered' = the other pass still listed it as secondary.", "", "| pair | n | covered by secondary |", "|---|---|---|"]
conf = collections.Counter(); cov = collections.Counter()
for i in both:
    a, b = A[i]["primary"], B[i]["primary"]
    if a != b:
        k = " / ".join(sorted((a, b))); conf[k] += 1
        if a in B[i]["secondary"] or b in A[i]["secondary"]: cov[k] += 1
for k, n in conf.most_common(25): L.append(f"| {k} | {n} | {cov[k]} |")
L += ["", "## Most frequent region disagreements (pass1 set vs pass2 set)", "", "| pass1 | pass2 | n |", "|---|---|---|"]
rc = collections.Counter((",".join(sorted(A[i]["region"])), ",".join(sorted(B[i]["region"]))) for i in both if set(A[i]["region"]) != set(B[i]["region"]))
for (a, b), n in rc.most_common(12): L.append(f"| {a} | {b} | {n} |")
L += ["", "## Most frequent period disagreements", "", "| pass1 | pass2 | n |", "|---|---|---|"]
pc = collections.Counter((",".join(sorted(A[i]["period"])), ",".join(sorted(B[i]["period"]))) for i in both if set(A[i]["period"]) != set(B[i]["period"]))
for (a, b), n in pc.most_common(12): L.append(f"| {a} | {b} | {n} |")
(HERE / "agreement.md").write_text("\n".join(L) + "\n", encoding="utf-8")

# eyeball
rng = random.Random(20261203 + 30)
pick = sorted(rng.sample(both, 30), key=lambda i: (sample[i]["country"], sample[i]["year"]))
def cell(x): return ", ".join(x) if isinstance(x, list) else str(x)
E = ["# Pilot eyeball: 30 random items, both Sol passes", "",
     "P = period, R = region, S = primary subfield (secondary in brackets), conf = confidence; `!` marks an uninformative flag. "
     "Rows where the passes differ on primary subfield are marked **≠**.", "",
     "| item | title | year | country | pass 1 | pass 2 |", "|---|---|---|---|---|---|"]
def code(X):
    t = f"P: {cell(X['period'])}<br>R: {cell(X['region'])}<br>S: {X['primary']}" + (f" [{cell(X['secondary'])}]" if X["secondary"] else "") + f"<br>conf: {X['confidence']}" + (" !" if X["uninformative"] else "")
    if X["place"]: t += f"<br>place: {X['place']}"
    return t
for i in pick:
    a, b = A[i], B[i]
    mark = " **≠**" if a["primary"] != b["primary"] else ""
    E.append(f"| {i}{mark} | {sample[i]['title'].replace('|', '/')} | {sample[i]['year']} | {sample[i]['country']} | {code(a)} | {code(b)} |")
(HERE / "pilot-eyeball.md").write_text("\n".join(E) + "\n", encoding="utf-8")
print("\n".join(L[:40]))
