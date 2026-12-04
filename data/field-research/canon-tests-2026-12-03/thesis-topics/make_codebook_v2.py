"""Derive codebook-v2.json/.md and output-schema-v2.json from codebook.json (v1), per the user's approved changes
(2026-12-03): split political; add violence_genocide and jewish_history; social and cultural secondary-only; drop
other in favour of not_determinable; add region_basis; add a not_history flag.
Run from repo root: python3 data/field-research/canon-tests-2026-12-03/thesis-topics/make_codebook_v2.py
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
cb = json.load(open(HERE / "codebook.json"))
cb["version"] = "v2 (2026-12-03)"
cb["purpose"] = cb["purpose"] + " v2 applies the pilot's recommended changes (see recommendations.md)."
cb["rules"] = [r for r in cb["rules"] if not r.startswith("primary:") and not r.startswith("uninformative:")] + [
    "primary: exactly one subfield code, the subfield the thesis would most likely be shelved under. social and cultural may NOT be primary; they are secondary-only. If the title gives no subject at all, primary = not_determinable. secondary: 0 to 2 further codes, not repeating primary.",
    "political is now narrow (parties, elections, leaders, legislatures, high politics). Government machinery, bureaucracy, public finance and policy implementation go to state_administration; protest, activism, reform and social movements go to activism_social_movements.",
    "region_basis: named = a place in the region is named in the title; inferred = region inferred from a person, institution, event or language in the title (or, for an unnamed local subject, the awarding country); not_determinable = region code is not_determinable.",
    "uninformative: true when the title alone gives too little to code at least two of the three facets (for example a metaphorical title with no subtitle).",
    "not_history: true when the title suggests the thesis is not a history thesis at all (for example present-day law, management, engineering, medicine or education practice with no historical subject). Still code it as best you can.",
]
subs = []
for s in cb["subfield"]:
    if s["code"] == "other":
        continue
    if s["code"] == "political":
        s = dict(s, label="Political (parties, elections, leaders)",
                 definition="Parties, elections, political leaders, legislatures, high politics and contests for political power.",
                 draft="political (narrowed in v2)")
    if s["code"] in ("social", "cultural"):
        s = dict(s, secondary_only=True)
    subs.append(s)
    if s["code"] == "political":
        subs.append({"code": "state_administration", "label": "State and administration",
                     "definition": "Government machinery: bureaucracy, civil service, public finance and taxation, local government, policy-making and implementation, state formation.",
                     "draft": "(v2, split from political)"})
        subs.append({"code": "activism_social_movements", "label": "Activism and social movements",
                     "definition": "Protest, radicalism, reform campaigns, revolutionary and civil-rights movements, activists and organised dissent.",
                     "draft": "(v2, split from political)"})
subs.append({"code": "violence_genocide", "label": "Violence, genocide and the Holocaust",
             "definition": "Holocaust, genocide, massacres, pogroms, terror, political and collective violence.", "draft": "(v2)"})
subs.append({"code": "jewish_history", "label": "Jewish history",
             "definition": "Jews and Jewish communities, Judaism, antisemitism, Zionism.", "draft": "(v2)"})
subs.append({"code": "not_determinable", "label": "Not determinable",
             "definition": "The title gives no subject that can be coded.", "draft": "(v2, replaces other)"})
cb["subfield"] = subs
cb["region_basis"] = [
    {"code": "named", "label": "Named in title", "definition": "A place in the coded region is named in the title."},
    {"code": "inferred", "label": "Inferred", "definition": "Region inferred from a person, institution, event or language, or from the awarding country for an unnamed local subject."},
    {"code": "not_determinable", "label": "Not determinable", "definition": "Region is not_determinable."},
]
cb["dropped_from_v1"] = {"other": "never used in the pilot; replaced by not_determinable"}
(HERE / "codebook-v2.json").write_text(json.dumps(cb, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")

L = [f"# Thesis topic codebook {cb['version']}", "", cb["purpose"], "", "## Rules", ""]
L += [f"- {x}" for x in cb["rules"]]
for facet, title in [("period", "Period studied (max 3)"), ("region", "Region studied (max 3)"), ("region_basis", "Region basis"),
                     ("subfield", "Subfield (1 primary + up to 2 secondary; * = secondary-only)")]:
    L += ["", f"## {title}", "", "| code | label | definition |", "|---|---|---|"]
    L += [f"| `{x['code']}`{' *' if x.get('secondary_only') else ''} | {x['label']} | {x['definition']} |" for x in cb[facet]]
L += ["", "Changes from v1: political narrowed and split (state_administration, activism_social_movements); violence_genocide and "
      "jewish_history added; social and cultural secondary-only; other dropped, not_determinable added; region_basis field; "
      "not_history flag.", "", "## Other fields", "", "- `place`: free text, specific places named in the title, in English.",
      "- `confidence`: high / medium / low.", "- `uninformative`, `not_history`: true/false."]
(HERE / "codebook-v2.md").write_text("\n".join(L) + "\n", encoding="utf-8")

codes = {f: [x["code"] for x in cb[f]] for f in ("period", "region", "subfield", "region_basis")}
primary = [c for c in codes["subfield"] if not next(s for s in cb["subfield"] if s["code"] == c).get("secondary_only")]
item = {"type": "object", "additionalProperties": False,
        "required": ["item", "period", "region", "region_basis", "place", "primary", "secondary", "confidence", "uninformative", "not_history"],
        "properties": {
            "item": {"type": "string"},
            "period": {"type": "array", "items": {"type": "string", "enum": codes["period"]}},
            "region": {"type": "array", "items": {"type": "string", "enum": codes["region"]}},
            "region_basis": {"type": "string", "enum": codes["region_basis"]},
            "place": {"type": "string"},
            "primary": {"type": "string", "enum": primary},
            "secondary": {"type": "array", "items": {"type": "string", "enum": codes["subfield"]}},
            "confidence": {"type": "string", "enum": ["high", "medium", "low"]},
            "uninformative": {"type": "boolean"},
            "not_history": {"type": "boolean"}}}
schema = {"type": "object", "additionalProperties": False, "required": ["items"],
          "properties": {"items": {"type": "array", "items": item}}}
(HERE / "output-schema-v2.json").write_text(json.dumps(schema, indent=1) + "\n")
print(len(subs), "subfields;", len(primary), "allowed as primary")
