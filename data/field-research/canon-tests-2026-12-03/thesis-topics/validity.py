"""Blind validity check: Opus (Claude) codes for 1,200 stratified titles (validity/opus/sheetNN.tsv, written before any
Sol code for those items was read) against Sol's full-run codes. Writes validity.md and validity-eyeball.md.
Run from repo root under the heavy lock:  python3 .../validity.py
Opus TSV columns: item, periods, regions, region_basis, primary, secondaries, confidence, flags (u = uninformative,
x = not history, - = none), with short aliases expanded below.
"""
import csv, json, random, sys, collections
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import solv2

HERE = Path(__file__).resolve().parent
V = HERE / "validity"
P = dict(an="ancient", med="medieval", em="early_modern", l19="long_19th", w="c1914_1945", pw="c1945_1990",
         n="since_1990", many="many_periods", nd="not_determinable")
R = dict(ca="canada", us="united_states", bi="britain_ireland", fr="france", de="german_central_europe",
         nl="low_countries_nordic", ib="iberia", it="italy", gb="greece_balkans", ru="russia_eastern_europe",
         mdt="mediterranean", eu="europe_general", mx="mexico", sa="spanish_america", br="brazil", cb="caribbean",
         wa="west_africa", cea="central_east_africa", za="southern_africa", me="middle_east_north_africa",
         sas="south_asia", eas="east_asia", sea="southeast_asia", oc="oceania", atl="atlantic_world",
         gl="global_transnational", nd="not_determinable")
B = dict(n="named", i="inferred", d="not_determinable")

def load_opus():
    out = {}
    for f in sorted((V / "opus").glob("sheet*.tsv")):
        for line in open(f, encoding="utf-8"):
            if not line.strip(): continue
            it, per, reg, bas, pri, sec, conf, fl = line.rstrip("\n").split("\t")
            out[it] = {"period": [P[x] for x in per.split(",")], "region": [R[x] for x in reg.split(",")],
                       "region_basis": B[bas], "primary": pri, "secondary": [s for s in sec.split(",") if s],
                       "confidence": conf, "uninformative": "u" in fl, "not_history": "x" in fl}
    return out

def load_sol():
    out = {}
    for f in sorted((HERE / "runs" / "full" / "checkpoints").glob("*.json")):
        for it in json.load(open(f))["items"]: out.setdefault(it["item"], it)
    return out

def kappa(pairs):
    n = len(pairs); po = sum(a == b for a, b in pairs) / n
    ca = collections.Counter(a for a, _ in pairs); cb = collections.Counter(b for _, b in pairs)
    pe = sum(ca[k] * cb[k] for k in ca) / n / n
    return (po - pe) / (1 - pe) if pe < 1 else 1.0

def jac(a, b):
    a, b = set(a), set(b); return len(a & b) / len(a | b)

def f2(x): return "n/a" if x != x else f"{x:.2f}"

def stats(items, O, S):
    n = len(items); out = {"n": n}
    for fac in ("period", "region"):
        pr = [(tuple(sorted(O[i][fac])), tuple(sorted(S[i][fac]))) for i in items]
        out[fac + "_exact"] = sum(a == b for a, b in pr) / n
        out[fac + "_kappa"] = kappa(pr)
        out[fac + "_jac"] = sum(jac(a, b) for a, b in pr) / n
        out[fac + "_any"] = sum(bool(set(a) & set(b)) for a, b in pr) / n
        codes = set().union(*[set(a) | set(b) for a, b in pr])
        ks = [kappa([(c in a, c in b) for a, b in pr]) for c in codes if sum((c in a) or (c in b) for a, b in pr) >= 10]
        out[fac + "_pck"] = sum(ks) / len(ks) if ks else float("nan")
    pp = [(O[i]["primary"], S[i]["primary"]) for i in items]
    out["prim_exact"] = sum(a == b for a, b in pp) / n
    out["prim_kappa"] = kappa(pp)
    out["prim_len"] = sum(O[i]["primary"] == S[i]["primary"] or O[i]["primary"] in S[i]["secondary"] or S[i]["primary"] in O[i]["secondary"] for i in items) / n
    out["sub_jac"] = sum(jac([O[i]["primary"]] + O[i]["secondary"], [S[i]["primary"]] + S[i]["secondary"]) for i in items) / n
    out["basis"] = sum(O[i]["region_basis"] == S[i]["region_basis"] for i in items) / n
    return out

def main():
    O = load_opus(); S = load_sol()
    samp = {r["item"]: r for r in csv.DictReader(open(V / "validity-sample.csv", encoding="utf-8"))}
    items = sorted(i for i in samp if i in O and i in S)
    st = stats(items, O, S)
    L = ["# Validity check: Opus (blind) vs Sol, codebook v2", "",
         f"Sample: {len(samp)} titles stratified by awarding country (sqrt-proportional; pilot and probe titles excluded), "
         "drawn before the full run (`validity/validity-sample.csv`). Opus (Claude, this session) coded all 1,200 from the "
         "same inputs Sol saw (title, year, awarding country) and wrote them to `validity/opus/` before any Sol code for "
         f"these items was read. Compared: {len(items)} items (Opus coded {len(O)}, Sol returned {sum(i in S for i in samp)}).", "",
         "## Overall", "",
         "| facet | exact | kappa (whole set) | per-code kappa (mean, codes used >=10) | Jaccard | any overlap |", "|---|---|---|---|---|---|"]
    for fac in ("period", "region"):
        L.append(f"| {fac} | {f2(st[fac+'_exact'])} | {f2(st[fac+'_kappa'])} | {f2(st[fac+'_pck'])} | {f2(st[fac+'_jac'])} | {f2(st[fac+'_any'])} |")
    L += ["", f"- primary subfield: exact {f2(st['prim_exact'])}, kappa {f2(st['prim_kappa'])}; one side's primary among the other's three codes: {f2(st['prim_len'])}; Jaccard of all subfield codes {f2(st['sub_jac'])}",
          f"- region_basis exact: {f2(st['basis'])}"]
    nh = [(O[i]["not_history"], S[i]["not_history"]) for i in items]
    L.append(f"- not_history flag: Opus {sum(a for a, _ in nh)}, Sol {sum(b for _, b in nh)}, both {sum(a and b for a, b in nh)}; kappa {f2(kappa(nh))}")
    un = [(O[i]["uninformative"], S[i]["uninformative"]) for i in items]
    L.append(f"- uninformative flag: Opus {sum(a for a, _ in un)}, Sol {sum(b for _, b in un)}, both {sum(a and b for a, b in un)}")

    def table(title, key):
        g = collections.defaultdict(list)
        for i in items: g[key(i)].append(i)
        out = ["", f"## By {title}", "", "| group | n | period exact | period Jaccard | region exact | region Jaccard | primary exact | primary kappa | primary lenient |", "|---|---|---|---|---|---|---|---|---|"]
        for k in sorted(g, key=lambda k: -len(g[k])):
            s = stats(g[k], O, S)
            out.append(f"| {k} | {s['n']} | {f2(s['period_exact'])} | {f2(s['period_jac'])} | {f2(s['region_exact'])} | {f2(s['region_jac'])} | {f2(s['prim_exact'])} | {f2(s['prim_kappa'])} | {f2(s['prim_len'])} |")
        return out
    L += table("awarding country", lambda i: samp[i]["country"] if samp[i]["country"] in ("US", "GB", "BR", "CA", "FR", "DE", "SE", "MX") else "other")
    L += table("title language (stopword guess)", lambda i: solv2.lang(samp[i]["title"]))
    L += table("Sol confidence", lambda i: S[i]["confidence"])

    # per primary code
    use_o = collections.Counter(O[i]["primary"] for i in items); use_s = collections.Counter(S[i]["primary"] for i in items)
    agree = collections.Counter(O[i]["primary"] for i in items if O[i]["primary"] == S[i]["primary"])
    L += ["", "## Primary subfield by code", "", "F1-style agreement = 2*agree/(Opus uses + Sol uses).", "",
          "| code | Opus | Sol | agree | agreement |", "|---|---|---|---|---|"]
    for c in sorted(set(use_o) | set(use_s), key=lambda c: -(use_o[c] + use_s[c])):
        L.append(f"| {c} | {use_o[c]} | {use_s[c]} | {agree[c]} | {f2(2*agree[c]/(use_o[c]+use_s[c]))} |")
    conf = collections.Counter(); cov = collections.Counter()
    for i in items:
        a, b = O[i]["primary"], S[i]["primary"]
        if a != b:
            conf[(a, b)] += 1
            if a in S[i]["secondary"] or b in O[i]["secondary"]: cov[(a, b)] += 1
    L += ["", "## Commonest primary disagreements (Opus → Sol)", "", "| Opus | Sol | n | other side lists it as secondary |", "|---|---|---|---|"]
    for (a, b), n in conf.most_common(30): L.append(f"| {a} | {b} | {n} | {cov[(a, b)]} |")
    rc = collections.Counter()
    for i in items:
        for c in set(O[i]["region"]) ^ set(S[i]["region"]):
            rc[(c, "Opus only" if c in O[i]["region"] else "Sol only")] += 1
    L += ["", "## Region codes used by one side only", "", "| code | side | n |", "|---|---|---|"]
    for (c, s), n in rc.most_common(20): L.append(f"| {c} | {s} | {n} |")
    pc = collections.Counter()
    for i in items:
        for c in set(O[i]["period"]) ^ set(S[i]["period"]):
            pc[(c, "Opus only" if c in O[i]["period"] else "Sol only")] += 1
    L += ["", "## Period codes used by one side only", "", "| code | side | n |", "|---|---|---|"]
    for (c, s), n in pc.most_common(20): L.append(f"| {c} | {s} | {n} |")
    (HERE / "validity.md").write_text("\n".join(L) + "\n", encoding="utf-8")

    # eyeball: 40 disagreement rows, drawn from the commonest primary-disagreement pairs first, then period/region
    rng = random.Random(20261203 + 40)
    dis = [i for i in items if O[i]["primary"] != S[i]["primary"]]
    top = [k for k, _ in conf.most_common(12)]
    pick = []
    for k in top:
        cand = [i for i in dis if (O[i]["primary"], S[i]["primary"]) == k and i not in pick]
        pick += rng.sample(cand, min(2, len(cand)))
    rest = [i for i in dis if i not in pick]; pick += rng.sample(rest, min(30 - len(pick), len(rest))) if len(pick) < 30 else []
    other = [i for i in items if i not in pick and O[i]["primary"] == S[i]["primary"] and (set(O[i]["region"]) != set(S[i]["region"]) or set(O[i]["period"]) != set(S[i]["period"]))]
    pick += rng.sample(other, min(40 - len(pick), len(other)))
    ver = {}
    jf = V / "judgements.tsv"
    if jf.exists():
        for line in open(jf, encoding="utf-8"):
            if line.strip():
                k, v, note = line.rstrip("\n").split("\t"); ver[k] = (v, note)
    def cell(X):
        t = f"P: {', '.join(X['period'])}<br>R: {', '.join(X['region'])} ({X['region_basis']})<br>S: **{X['primary']}**"
        if X["secondary"]: t += f" [{', '.join(X['secondary'])}]"
        return t + ("<br>NOT-HIST" if X["not_history"] else "")
    E = ["# Validity eyeball: 40 disagreements between Opus (blind) and Sol", "",
         "Rows 1–30: primary-subfield disagreements, two from each of the commonest pairs, then random. Rows 31–40: same primary, different period or region. "
         "'Verdict' is Opus's judgement after unblinding (Opus / Sol / both defensible).", "",
         "| # | item | title | year | country | Opus | Sol | verdict |", "|---|---|---|---|---|---|---|---|"]
    for n, i in enumerate(pick, 1):
        v = ver.get(i, ("", ""))
        E.append(f"| {n} | {i} | {samp[i]['title'].replace('|', '/')} | {samp[i]['year']} | {samp[i]['country']} | {cell(O[i])} | {cell(S[i])} | {v[0]}{': ' + v[1] if v[1] else ''} |")
    (HERE / "validity-eyeball.md").write_text("\n".join(E) + "\n", encoding="utf-8")
    print("\n".join(L[:30]))

if __name__ == "__main__":
    main()
