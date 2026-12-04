"""Assemble the full v2 run: topics.csv (keyed by dissertation id), summary.md, possible-non-history.csv.
Run from repo root under the heavy lock:  python3 .../assemble.py
"""
import csv, json, sys, collections
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import solv2

HERE = Path(__file__).resolve().parent

def main():
    reg = solv2.load_registry("full")
    got = {}
    for f in sorted((HERE / "runs" / "full" / "checkpoints").glob("*.json")):
        for it in json.load(open(f))["items"]: got.setdefault(it["item"], it)
    rows = []
    for i, r in reg.items():
        X = got.get(i)
        base = {"id": r["thesis_id"], "item": i, "country": r["country"], "year": r["year"]}
        if not X:
            rows.append({**base, "status": "missing"}); continue
        fl = [f for f in ("uninformative", "not_history") if X[f]]
        rows.append({**base, "status": "coded", "periods": "|".join(X["period"]), "regions": "|".join(X["region"]),
                     "place": X["place"], "region_basis": X["region_basis"], "primary": X["primary"],
                     "secondaries": "|".join(X["secondary"]), "confidence": X["confidence"], "flags": "|".join(fl)})
    rows.sort(key=lambda r: r["id"])
    cols = ["id", "item", "country", "year", "status", "periods", "regions", "place", "region_basis", "primary", "secondaries", "confidence", "flags"]
    with open(HERE / "topics.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols); w.writeheader(); w.writerows(rows)
    coded = [r for r in rows if r["status"] == "coded"]

    def win(y):
        if not y[:4].isdigit(): return "unknown"
        y = int(y[:4]); s = y - y % 5
        return f"{s}–{s+4}" if s >= 1960 else "before 1960"
    main_c = ["US", "GB", "BR", "CA", "FR", "DE", "SE", "MX"]
    cgrp = lambda c: c if c in main_c else "other"
    L = ["# Thesis topics, full run (codebook v2): summary", "",
         f"All in_analysis theses: {len(rows)}; coded: {len(coded)}; missing: {len(rows) - len(coded)}. "
         "One Sol pass (gpt-6.2-astra via `codex exec`, reasoning effort high, no web search), 25 titles per call; "
         "inputs were the title, year and awarding country only. Codes in `topics.csv` (keyed by dissertation id).", ""]
    L += ["## Coded theses by country and 5-year window", ""]
    wins = sorted({win(r["year"]) for r in coded}, key=lambda w: (w == "unknown", w != "before 1960", w))
    L += ["| window | " + " | ".join(main_c + ["other", "all"]) + " |", "|---" * (len(main_c) + 3) + "|"]
    for wv in wins:
        cnt = collections.Counter(cgrp(r["country"]) for r in coded if win(r["year"]) == wv)
        L.append(f"| {wv} | " + " | ".join(str(cnt[c]) for c in main_c + ["other"]) + f" | {sum(cnt.values())} |")
    tot = collections.Counter(cgrp(r["country"]) for r in coded)
    L.append("| all | " + " | ".join(str(tot[c]) for c in main_c + ["other"]) + f" | {len(coded)} |")

    def share_table(title, key, groups, gkey, top=None):
        cnt = {g: collections.Counter() for g in groups}
        for r in coded:
            g = gkey(r)
            if g in cnt:
                for k in key(r): cnt[g][k] += 1
        allc = collections.Counter()
        for g in groups: allc.update(cnt[g])
        codes = [k for k, _ in allc.most_common(top)]
        out = ["", f"## {title}", "", "Percent of coded theses in the group.", "",
               "| code | " + " | ".join(groups) + " |", "|---" * (len(groups) + 1) + "|"]
        n = {g: sum(1 for r in coded if gkey(r) == g) for g in groups}
        for k in codes:
            out.append(f"| {k} | " + " | ".join(f"{100*cnt[g][k]/n[g]:.1f}" if n[g] else "" for g in groups) + " |")
        out.append("| (n) | " + " | ".join(str(n[g]) for g in groups) + " |")
        return out
    groups = main_c + ["other"]
    L += share_table("Primary subfield by country", lambda r: [r["primary"]], groups, lambda r: cgrp(r["country"]))
    L += share_table("Any subfield code (primary or secondary) by country", lambda r: [r["primary"]] + [s for s in r["secondaries"].split("|") if s], groups, lambda r: cgrp(r["country"]), top=25)
    L += share_table("Period studied (any) by country", lambda r: r["periods"].split("|"), groups, lambda r: cgrp(r["country"]))
    L += share_table("Region studied (any) by country", lambda r: r["regions"].split("|"), groups, lambda r: cgrp(r["country"]), top=20)
    wgroups = [w for w in wins if w != "unknown" and sum(1 for r in coded if win(r["year"]) == w) >= 100]
    L += share_table("Primary subfield by 5-year window (windows with 100+ theses)", lambda r: [r["primary"]], wgroups, lambda r: win(r["year"]), top=25)
    fl = collections.Counter(f for r in coded for f in r["flags"].split("|") if f)
    cf = collections.Counter(r["confidence"] for r in coded); rb = collections.Counter(r["region_basis"] for r in coded)
    L += ["", "## Flags", "", f"- confidence: " + ", ".join(f"{k} {cf[k]}" for k in ("high", "medium", "low")),
          f"- region_basis: " + ", ".join(f"{k} {v}" for k, v in rb.most_common()),
          f"- uninformative: {fl['uninformative']}; not_history: {fl['not_history']} (listed in `possible-non-history.csv`)"]
    (HERE / "summary.md").write_text("\n".join(L) + "\n", encoding="utf-8")

    # possible non-history: Sol flag, plus Opus flag from the validity sample
    src = {r["id"]: r for r in csv.DictReader(open(solv2.SRC, encoding="utf-8")) if r["in_analysis"] == "True"}
    opus = {}
    vd = HERE / "validity" / "opus"
    if vd.exists():
        item2id = {i: r["thesis_id"] for i, r in reg.items()}
        for f in sorted(vd.glob("sheet*.tsv")):
            for line in open(f, encoding="utf-8"):
                p = line.rstrip("\n").split("\t")
                if len(p) == 8 and "x" in p[7]: opus[item2id[p[0]]] = True
    out = []
    for r in coded:
        s = "not_history" in r["flags"]; o = opus.get(r["id"], False)
        if s or o:
            t = src[r["id"]]
            out.append({"id": r["id"], "country": r["country"], "year": r["year"], "institution": t["institution"],
                        "title": " ".join(t["title"].split()), "flagged_by": "+".join(x for x, y in (("sol", s), ("opus", o)) if y),
                        "sol_primary": r["primary"], "eligibility": t["eligibility"]})
    out.sort(key=lambda r: (r["country"], r["institution"], r["year"]))
    with open(HERE / "possible-non-history.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["id", "country", "year", "institution", "title", "flagged_by", "sol_primary", "eligibility"])
        w.writeheader(); w.writerows(out)
    print(len(rows), len(coded), len(out), collections.Counter(r["country"] for r in out).most_common(10))

if __name__ == "__main__":
    main()
