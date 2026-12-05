# Prior-work search: ledger of dated, quantified national climate/energy/forest targets (deadline <= 2025) scored against independent data

Searched 2026-12-05. Public pages only. No bypasses. OPENED = page or file loaded and read this session. SEARCH-only = seen only as a search snippet or OpenAlex metadata, not verified.

## Verdict: PARTLY TAKEN

Each ingredient exists. The assembled claim does not, in anything I could find.

- Taken, narrow slices:
  - Ex-post scoring of 2020 emission pledges on measured data (Li et al. 2024; de Silva & Tenreyro 2021).
  - EU 2020 targets (Eurostat; Gontkovicova 2023; Zyczynski 2025).
  - Renewable-target over- and under-achievement (G20 conference paper; 18-country thesis).
  - Forest and restoration pledge delivery (Forest Declaration Assessment; IUCN; Fagan 2020).
  - NLP extraction of targets (Climate Policy Radar).
  - LLM matching of NDC targets to national law (Maamoun & Kornek, preliminary).
- Not found: one ledger, more than 100 countries, mixed target types (emissions, renewables, efficiency, coal dates, EVs, forests, methane and flaring), dated by machine reading, scored on independent measured data, with a headline "X% met" and a split by target type, legal status and income.
- Still unfilled:
  1. The cross-domain ledger.
  2. Targets in national laws and policies beyond UN pledges, scored ex post at scale.
  3. Independent-data scoring for most target types (EV shares, coal dates, flaring, methane, efficiency).
  4. Determinants of delivery (in law versus not, income) as a tested result.
- Is it broad enough to carry a headline alone? Yes, if the ledger is large and clean and validated. A narrower piece would not carry it, because the single-domain results already exist.
- Main risk: Erlangen (Lilliestam group) already holds hand-coded target datasets for about 150-183 countries and is working on "targets as drivers or reflections of past action". See below.

## Closest works (aim 20; 17 listed)

1. Li, Meng, Hubacek, Eskander, Li, Chen, Guan (2024), Nature Climate Change 14:468-475, "Revisiting Copenhagen climate mitigation targets".
   - Status: published. URL: https://researchonline.lse.ac.uk/id/eprint/122815. LSE abstract page OPENED. nature.com page redirects to an identity-provider cookie authorisation, so treated as blocked and not followed.
   - Scope: 34 countries; Copenhagen 2020 CO2 pledges; territorial and consumption-based national CO2 emissions.
   - Result: 12 failed, 7 met on territorial emissions, partly via leakage.
   - Difference: one pledge round, one gas, 34 countries, no ledger, no other target types, no law-versus-pledge split.
2. de Silva & Tenreyro (2021), JEEA (Presidential Address) and working paper "Climate-Change Pledges, Actions and Outcomes" (Sept 2021).
   - URL: https://personal.lse.ac.uk/tenreyro/emissions.pdf. Working paper OPENED (text read). JEEA version SEARCH-only (OpenAlex metadata).
   - Scope: Kyoto (30 quantified-target countries; the group met its target in aggregate and most countries met theirs) and Copenhagen Accord.
   - Copenhagen result: 21 countries reached the target by 2018, 35 had not (interim, 2 years before the deadline). Most that had met were countries whose pledge allowed an emissions increase.
   - Also: panel effects of signing and of quantified targets; CCLOW with 1,809 laws in 200 countries used for policy counts, not as targets scored.
   - Difference: emissions only; 2018 data; not a multi-domain ledger.
3. UNEP Emissions Gap Report 2020, chapter 2, section 2.3 and 2.4.
   - Status: OPENED via the PBL-hosted PDF.
   - Scope: G20 (EU27+UK treated as one; Argentina, Saudi Arabia and Turkey have no 2020 pledge).
   - Result: collectively overachieve the Cancun pledges. Australia, Brazil, China, EU27+UK, India, Japan, Russia and South Africa projected to meet them. Canada, Indonesia, Mexico, South Korea and the US projected to miss them.
   - Data: projections from governments, CAT and JRC, not measured outcomes.
   - Difference: projections made before the deadline, 17 jurisdictions, emissions only.
4. Chaianong, Lilliestam, Malhotra, Milioritsas, Weko (FAU Erlangen-Nuernberg), "Targets as drivers of future progress or reflections of past action?".
   - Status: ECPR General Conference paper, 27 Aug 2025; the NFDI4Energy showcase page describes it as a research article. No journal version found.
   - Pages OPENED: https://ecpr.eu/Events/Event/PaperDetails/79824 and https://nfdi4energy.uol.de/showcases/targets-as-drivers-of-future-progress-or-reflections-of-past-action/
   - Scope: renewable electricity and emissions targets, about 150 countries.
   - Method: descriptive and cluster analysis.
   - Result: before about 2020, targets mostly recorded past results; many were already met when set.
   - Difference: framed as target ambition against past trend, not "share met by the deadline". No machine-read ledger. It is the group most likely to publish the nearest paper.
5. Erlangen Climate Policy Atlas datasets (Zenodo, CC BY 4.0; the page text says CC BY-SA 4.0, a conflict). OPENED the Zenodo records and downloaded the CSVs for counts.
   - Climate (emission) targets, V1 Feb 2025 (DOI 10.5281/zenodo.15476049). Counted from the CSV: 141 rows, EU-27 only, 42 rows with a target year of 2025 or earlier. V2 Jan 2026 (10.5281/zenodo.18482359) is EU-27, 1997-2026.
   - Renewable targets V3, July 2026 (https://zenodo.org/records/21106558). Counted from the CSV: 900 rows (635 electricity, 265 final energy), 183 countries, 438 rows with a target year of 2025 or earlier across 154 countries. Fields include income group and source (mostly REN21 reports). All rows marked "active".
   - Hand-coded, not machine-read. Dates and counts are my own tallies from the files.
6. Climate Policy Radar: Juhasz et al. (2024), "Identifying Climate Targets in National Laws and Policies using Machine Learning", ICLR 2024 workshop; arXiv:2404.02822. https://arxiv.org/html/2404.02822v2. OPENED.
   - Corpus of more than 4,000 laws, policies and UNFCCC submissions.
   - Classifier F1 0.849. The model-generated dataset has 24,583 target mentions from 201 governments (5,223 net zero, 7,019 reduction, 13,617 other).
   - Hugging Face dataset OPENED: 2,610 annotated passages, 1,193 target mentions, CC BY 4.0. No target-year or base-year fields. The card says it is not a complete list of targets.
   - Difference: finds target paragraphs only. No structured value, year or base year; no achievement scoring.
7. Maamoun & Kornek (Kiel / Maynooth), "Compliance with international commitments: evidence from the Paris Agreement", Malmsten Workshop slides, Jan 2026. OPENED (slides, preliminary): https://www.gu.se/sites/default/files/2026-02/Ulrike_Kornek_Measuring_compliance_23012026.pdf
   - GPT-4 checks whether each NDC target appears in national law or policy (strict) or strategy (broad), using the DIE NDC Explorer and FAOlex.
   - 27 countries plus EU-27 (the slide says 54 countries), 70 target subcategories, index 0 to 1.
   - Difference: tests whether NDC targets are written into domestic documents, not whether outcomes were met. The slide mentions outcome adherence as a question. Small country set. Closest LLM precedent for the method.
8. Grantham/WRI (Nov 2018 brief) on quantified targets in NDCs versus national laws and policies. https://www.lse.ac.uk/granthaminstitute/publication/targets/ OPENED.
   - 157 of 197 Parties have economy-wide NDC targets. 58 countries have economy-wide targets in law or policy, and only 17 of those match their NDC. 140 countries have sector targets. More than 60% of targets in laws and policies run to 2020.
   - Difference: consistency of targets, not achievement.
9. Suzuki & Jewell (ECPR paper; G20 renewable targets since 2000). SEARCH-only: the snippet did not confirm authors; the ECPR page returned 404. Reported finding: most targets significantly under- or over-achieved. Not verified.
10. Chalmers bachelor's thesis (2025), Langsjo et al., "Climate Change & Renewable Energy Targets: What Role Does Target Setting Play in National Energy Transitions?". OPENED (abstract).
    - 18 countries since 1990; developed countries stagnate while rapidly developing countries improve. All-RES targets are achieved more precisely than technology-specific targets. Thesis, not peer reviewed.
11. Eurostat news (2022): 26 of 27 EU states met or exceeded their 2020 renewable target; France missed by 3.9 percentage points. OPENED.
12. Gontkovicova & Dulova Spisakova (2023), Frontiers in Environmental Science, Europe 2020 targets. OPENED.
    - Per indicator: renewables, 2 missed (France, Hungary); greenhouse gas, 5 missed; final energy consumption, 6 missed; primary energy consumption, 3 missed. Eurostat data, EU only.
13. Zyczynski, Sowa, Olejarz (2025), Sustainability, Europe 2020 ex-post assessment, 10.3390/su17209030. OPENED (OpenAlex abstract). EU only; composite indicator.
14. Fagan et al. (2020), Conservation Letters, "How feasible are global forest restoration commitments?". OPENED (OpenAlex abstract).
    - Feasibility of pledges, not delivery. A quarter of countries had recent forest loss larger than their pledged area.
15. Forest Declaration Assessment and IUCN restoration reporting.
    - The 2020 New York Declaration goal to halve natural forest loss was missed (SEARCH-only, secondary summaries).
    - IUCN pages: Bonn Challenge pledges 160-171 Mha against a 150 Mha goal; documented restoration about 124 Mha, lower bound, officially reported. SEARCH-only.
    - Difference: pledges to hectares, mostly self-reported, no cross-country ledger of national forest targets with satellite scoring.
16. Nascimento, den Elzen, Kuramochi (2023), J. Comparative Policy Analysis, "Comparing the sequence of climate change mitigation targets and policies in major emitting economies". OPENED (OpenAlex abstract). 25 countries; projections against original and updated NDCs; about a quarter updated NDCs without policies to meet the originals.
17. Damoah (2026), Sustainable Development, "Can climate and environmental SDG targets be met by 2030? A Target-Gap-Pace framework". OPENED (OpenAlex abstract). Global SDG indicators (access and energy intensity); proposes a "post-2030 ledger" for unfinished commitments; not national targets.

Also seen, SEARCH-only or metadata only:
- Tørstad, Hovi, Milkoreit et al. (2025), Global Environmental Politics, "The Ambition Trap". Ambitious NDCs are less likely to be implemented, but the likelihood is rated by CAT-type assessments, not measured delivery.
- Eskander & Fankhauser (2020), Nature Climate Change, effect of climate laws on emissions (about 133 countries). No abstract retrieved.
- Iacobuta, Dubash, Upadhyaya et al. (2018), Climate Policy, global update on legislation, strategies and targets. OPENED (abstract): counts adoption of GHG, renewable and efficiency targets, not delivery.
- Fransen et al. (2023), Nature Climate Change 13:752, implementation gap. SEARCH-only; adoption-gap and outcome-gap framing against the CCPI.
- Shishlov, Morel, Bellassen (2016), Climate Policy, Kyoto first-period compliance. SEARCH-only: of 36 countries, 9 emitted above their commitments; all Annex B in compliance after flexibility mechanisms.
- NewClimate/PBL/IIASA "Progress of major emitters" (about 25 countries): projections for 2030 and 2035. Direct fetch returned 403 (blocked).
- OECD Climate Action Monitor 2026: only 36 countries plus the EU have net zero in law. Direct fetch returned 403 (blocked).
- CEPR DP21018: fetch returned 403 (blocked); not read.
- The Promise Ledger (Garner, 2026, Zenodo): 151 promises by G20 states; not climate-specific. OPENED, irrelevant.
- Di Foggia & Beccarello (2024), Utilities Policy: European 2030 renewable roadmaps; forward-looking. OPENED.

Strands with no ex-post cross-country ledger found (few queries; low confidence): coal phase-out dates, EV share targets, flaring and methane targets, energy-efficiency national targets (SDG7 gives a global 2.6% intensity target only), IEA/IRENA/REN21 renewable targets (they count targets, and IEA gives some cases such as China NEV 2025).

## Open datasets of dated, quantified targets

| Dataset | Content | Count | Access |
|---|---|---|---|
| Erlangen Climate Policy Atlas, renewable V3 | Electricity and final-energy targets, 183 countries | 900 rows; 438 with year <= 2025 (my tally) | Open Zenodo CSV |
| Erlangen, emission targets V1/V2 | EU-27 only | 141 rows; 42 with year <= 2025 (V1) | Open Zenodo CSV |
| Climate Policy Radar national-climate-targets | Annotated passages | 2,610 passages, 1,193 targets | HF, CC BY 4.0; no structured year or value |
| CPR model output | 201 governments | 24,583 mentions (extraction only) | Model public |
| CCLOW targets (Grantham/CPR) | Law and policy targets | no count found | Full target CSV by request form (search result, not verified); site FAQ page returned only a cookie banner |
| Net Zero Tracker | Net-zero targets | 137 of 198 governments (2025 stocktake, SEARCH-only) | OWID CSV |
| REN21 tracker | 169 countries with renewable-share targets (SEARCH-only) | | |
| DIE NDC Explorer / Climate Watch | NDC content | no counts retrieved | not opened |

## Pitfalls reported
- Base-year and scope ambiguity: de Silva & Tenreyro recompute 2005-based targets (Sweden's Kyoto allowance becomes a large "target increase"); Copenhagen pledges are in GHG but outcomes were measured on fossil CO2.
- Many "met" cases are targets set at or above a past trend, or allowing an increase (de Silva & Tenreyro; Chaianong & Lilliestam).
- Conditional versus unconditional targets; BAU-relative targets and inventory revisions (Brazil, Argentina cases from CAT and WRI, SEARCH-only).
- Targets revised before the deadline; late NDC updates.
- Land use and offsets (Indonesia LULUCF uncertainty in EGR 2020); flexibility mechanisms and "hot air" in Kyoto; territorial versus consumption accounting (Li 2024: leakage).
- Self-reported versus independent data (IUCN restoration; UNEP uses projections, not outcomes).
- Document language and Global South under-representation in ML target extraction (CPR).
- COVID-19 effects on 2020 outcomes (EGR 2020).

## Groups likely to publish soon
- Erlangen (Lilliestam, Chaianong): hand-coded target datasets for about 150-183 countries, with an updating Zenodo release (V3 in July 2026).
- Kiel/Maynooth (Maamoun, Kornek): LLM compliance index.
- Climate Policy Radar: extraction model and a corpus of more than 4,000 documents.
- Grantham Institute (CCLOW) and LSE economists (Tenreyro).
- NewClimate/PBL/IIASA: major-emitter progress tracking.

## Search effort and blocks
- About 28 web searches (standard and extended), about 35 OpenAlex API queries and abstract lookups, and about 30 page or file fetches.
- Indexes that answered: OpenAlex, Zenodo, Hugging Face, arXiv, Eurostat, UNEP, LSE, ECPR.
- Not queried: Crossref, Semantic Scholar, Europe PMC, SSRN, EarthArXiv and NBER search interfaces directly (only through web search).
- Blocked (HTTP 403 or login redirect, not bypassed): nature.com (identity-provider redirect, 2 articles), CEPR DP21018, OECD Climate Action Monitor, NewClimate publication page, UCL press page. Wiley full text was not opened.
- ECPR 81684 returned 404.
- Several summaries come from search-engine snippets only and are labelled as such.
