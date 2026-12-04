# Thesis topic pilot: findings, codebook changes, full-run estimate

Pilot of 2026-12-03: 200 in_analysis theses (40 each US, CA, GB, BR, FR; decades sampled at sqrt-proportional weights), coded twice by Sol (gpt-6.2-astra through `codex exec`, reasoning effort high, no web search, read-only sandbox in an empty folder) from title + year + awarding country only. Files: `codebook.md/json`, `pilot-sample.csv`, `prompts/`, `pass1.json`, `pass2.json`, `agreement.md`, `pilot-eyeball.md`; scripts `prepare.py`, `run-sol.sh`, `analyse.py`.

## What the numbers mean

Agreement between the two passes is near ceiling: period exact 0.98 (kappa 0.98), region exact 0.98 (kappa 0.98), primary subfield exact 0.95 (kappa 0.95), and in 100% of items one pass's primary appears among the other pass's three codes. No missing items, no invalid codes (the output schema enforces the vocabularies), no constraint breaks.

This is test-retest stability of one model, not validity. The same model on the same title gives the same answer whatever the order or batch mates, so a second pass of the same model adds almost no information. It does show that batch context does not move the codes. Validity still needs an outside check: a historian's spot check (`pilot-eyeball.md`) and/or a different coder on a subsample.

My own reading of the 30 eyeball rows and the full pass-1 output: the codes are sensible. The model names places correctly, e.g. Rupert's Land, Contestado, Treblinka as occupied Poland, Ferrara. Where the passes disagree on the primary code, the disagreement is a genuine two-subfield title, e.g. "conquest of the Caribs" (empire vs Indigenous) or "identity of São Caetano do Sul" (cultural vs urban).

## Weak spots

- `political` is a catch-all: 61 of 400 primary codes, and in some code for 76 of 200 items. As a topic control it separates little. `cultural` and `social` act the same way as secondaries (social: 5 primary uses, 31 items as any code).
- Unused or near-unused: `human_rights`, `other` (never); `sexuality_queer` (1 item as secondary); `digital_methods` and `disability` (1 item each). That is expected at n=200, but these codes cannot be tested here.
- The Holocaust, genocide and mass violence have no code. Treblinka was coded `race_ethnicity` + `carceral_policing`. Jewish history has no home either (religion or race_ethnicity).
- `not_determinable`: period 15 items (7.5%), region 9 (4.5%); 3 items (1.5%) flagged uninformative. Titles rarely defeat the coder.
- The home-country region was coded for 112 of 200 items. In the uncertain cases checked, the place was named or clearly implied (Paraíba, Petrópolis, Rupert's Land), not defaulted from the awarding country. One Brazilian thesis on a late-20th-century economic crisis was left `not_determinable`, as the rules ask. The rule works, but `place` alone does not record whether a region came from the title or from inference.
- Side finding, not about coding: some FR in_analysis titles look like non-history theses, e.g. digital health innovation law, constitutional law, and virtual-reality tools for archaeology. The eligibility screen for the French set is worth a look.

## Recommended codebook changes

1. Split or sharpen `political`. Keep `political` for states, parties and elections. Add `state_administration` (government, bureaucracy, fiscal state, local administration) and move "political movements and activism" into a new `activism_social_movements`. Alternatively keep it whole and rely on secondaries in the analysis. Re-pilot the split on the 61 political items before adopting it.
2. Add `violence_genocide` (Holocaust, genocide, massacres, political violence) and `jewish_history`, or a broader `religious_minorities_jewish` if fewer codes are wanted.
3. Make `social` and `cultural` secondary-only ("use as primary only when no specific subfield fits"), or keep them and expect them to carry little signal.
4. Merge low-frequency codes only after the full run shows their counts: `disability` → `medicine_health`, `digital_methods` → `historiography_theory`, `human_rights` → `political`/`diplomatic_international`. They were stable whenever used, so there is no reliability case for merging yet. Drop `other` (never used).
5. Add a `region_basis` field (`named` / `inferred`) so region coded from implication can be separated from region named in the title.
6. Leave periods as they are (0.98). Keep the 1914–45 bin; it was coded consistently.
7. Before the full run, check languages the pilot did not cover: German (DE 1,203), Swedish (SE 705), Spanish (MX 591, ES 131) and Italian (IT 174). A 25-title probe per language would do.

## Full run: size and estimate

in_analysis theses: 17,538 — US 4,229; GB 2,664; BR 2,618; CA 2,392; FR 2,304; DE 1,203; SE 705; MX 591; IT 174; ES 131; AU 130; ZZ 104; BE 101; PT 41; CO 37; GR 24; FI 20; ZA 15; LV 14; AR 10; PL 8; HU 7; IE 5; CH 4; TR 3; MT 3; KZ 1.

Pilot cost: 16 calls × 25 titles = 400 codings, 356,779 tokens in total (about 22,300 per call, about 890 per title, including Codex's fixed overhead and high-effort reasoning). Each call took 35–42 s; at 3 in parallel, one pass of 200 took about 2.5 minutes.

One pass over 17,538 titles at 25 per call is 702 calls, about 15.7M tokens and about 2.5 hours at 3 parallel. Batches of 50 per call would cut the fixed overhead (about 351 calls), but the 50-item batch size should be tested first for dropped items. A second full pass would double this and, given 0.95–0.98 retest agreement, buys little.

Recommendation: run one pass. For validation, have a historian check about 100 random items, stratified by country, and run a second coder on a 10% subsample (Sol at a different reasoning effort, or another model) to measure inter-coder rather than test-retest agreement. Run the full job country by country with resumable batch files (`run-sol.sh` already skips finished batches).
