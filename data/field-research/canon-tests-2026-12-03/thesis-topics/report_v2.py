"""Reports for the v2 runs. Run from repo root under the heavy lock.
  python3 .../report_v2.py retest   -> v2-retest.md (v1 pass1 vs v2 on the pilot 200; where former political items went)
  python3 .../report_v2.py probe    -> language-probe.md (eyeball table for DE/SE/ES/IT titles)
"""
import csv, json, sys, collections
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import solv2

HERE = Path(__file__).resolve().parent

def load(name):
    out = {}
    for f in sorted((HERE / "runs" / name / "checkpoints").glob("*.json")):
        for it in json.load(open(f))["items"]: out.setdefault(it["item"], it)
    return out

def cell(X):
    t = f"P: {', '.join(X['period'])}<br>R: {', '.join(X['region'])} ({X['region_basis']})<br>S: {X['primary']}"
    if X["secondary"]: t += f" [{', '.join(X['secondary'])}]"
    t += f"<br>conf: {X['confidence']}" + (" UNINF" if X["uninformative"] else "") + (" NOT-HIST" if X["not_history"] else "")
    if X["place"]: t += f"<br>place: {X['place']}"
    return t

def kappa(pairs):
    n = len(pairs); po = sum(a == b for a, b in pairs) / n
    ca = collections.Counter(a for a, _ in pairs); cb = collections.Counter(b for _, b in pairs)
    pe = sum(ca[k] * cb[k] for k in ca) / n / n
    return (po - pe) / (1 - pe)

def retest():
    reg = solv2.load_registry("retest"); v2 = load("retest")
    v1 = {x["item"]: x for x in json.load(open(HERE / "pass1.json"))["items"]}
    both = sorted(set(v1) & set(v2))
    L = ["# Codebook v2 re-test on the pilot 200 (one pass)", "",
         f"Items returned: {len(v2)} of {len(reg)}. Compared with v1 pass 1 (`pass1.json`). Same model and settings; v2 schema (`output-schema-v2.json`).", ""]
    per = sum(sorted(v1[i]["period"]) == sorted(v2[i]["period"]) for i in both) / len(both)
    reg_ = sum(sorted(v1[i]["region"]) == sorted(v2[i]["region"]) for i in both) / len(both)
    L += [f"- period identical v1→v2: {per:.2f}; region identical: {reg_:.2f}",
          f"- primary unchanged: {sum(v1[i]['primary'] == v2[i]['primary'] for i in both)} of {len(both)}",
          f"- region_basis: " + ", ".join(f"{k} {v}" for k, v in collections.Counter(v2[i]['region_basis'] for i in both).most_common()),
          f"- flagged not_history: {sum(v2[i]['not_history'] for i in both)}; uninformative: {sum(v2[i]['uninformative'] for i in both)}", ""]
    pol = [i for i in both if v1[i]["primary"] == "political"]
    L += [f"## Where the {len(pol)} former `political` primaries went", "", "| v2 primary | n |", "|---|---|"]
    for k, n in collections.Counter(v2[i]["primary"] for i in pol).most_common(): L.append(f"| {k} | {n} |")
    L += ["", "## Where former `social` / `cultural` primaries went", "", "| v1 primary | v2 primary | n |", "|---|---|---|"]
    for k, n in collections.Counter((v1[i]["primary"], v2[i]["primary"]) for i in both if v1[i]["primary"] in ("social", "cultural")).most_common():
        L.append(f"| {k[0]} | {k[1]} | {n} |")
    L += ["", "## v2 primary counts (new codes marked)", "", "| code | n |", "|---|---|"]
    new = {"state_administration", "activism_social_movements", "violence_genocide", "jewish_history", "not_determinable"}
    for k, n in collections.Counter(v2[i]["primary"] for i in both).most_common():
        L.append(f"| {k}{' (new)' if k in new else ''} | {n} |")
    L.append(""); L.append("New codes in any position: " + ", ".join(f"{c} {sum(c in [v2[i]['primary']] + v2[i]['secondary'] for i in both)}" for c in sorted(new)))
    L += ["", "## All former political items", "", "| item | title | v1 | v2 |", "|---|---|---|---|"]
    for i in pol:
        L.append(f"| {i} | {reg[i]['title'].replace('|', '/')} | {v1[i]['primary']} [{', '.join(v1[i]['secondary'])}] | {v2[i]['primary']} [{', '.join(v2[i]['secondary'])}] |")
    L += ["", "## Other items whose primary changed", "", "| item | title | v1 | v2 |", "|---|---|---|---|"]
    for i in both:
        if v1[i]["primary"] != v2[i]["primary"] and i not in pol:
            L.append(f"| {i} | {reg[i]['title'].replace('|', '/')} | {v1[i]['primary']} [{', '.join(v1[i]['secondary'])}] | {v2[i]['primary']} [{', '.join(v2[i]['secondary'])}] |")
    (HERE / "v2-retest.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L[:60]))

def probe():
    reg = solv2.load_registry("probe"); got = load("probe")
    L = ["# Language probe: 25 titles each from German, Swedish, Spanish-language and Italian institutions (codebook v2)", "",
         f"Returned {len(got)} of {len(reg)}. Language = stopword guess on the title.", "",
         "| item | country | lang | year | title | Sol v2 |", "|---|---|---|---|---|---|"]
    for i in sorted(reg, key=lambda i: (reg[i]["country"], reg[i]["year"])):
        X = got.get(i)
        L.append(f"| {i} | {reg[i]['country']} | {solv2.lang(reg[i]['title'])} | {reg[i]['year']} | {reg[i]['title'].replace('|', '/')} | {cell(X) if X else 'MISSING'} |")
    (HERE / "language-probe.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print(collections.Counter(solv2.lang(r["title"]) for r in reg.values()))

if __name__ == "__main__":
    {"retest": retest, "probe": probe}[sys.argv[1]]()
