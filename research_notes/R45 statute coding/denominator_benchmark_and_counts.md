# Denominator benchmark and tool counts (look-ups, 2026-12-05)

Quotes only; no conclusions drawn. "Opened" means the text was retrieved in this session; anything else is labelled.

## a) Denominator benchmark

### a1. World Economic Forum / Boston Consulting Group, "Green Public Procurement: Catalysing the Net-Zero Economy" (white paper, January 2022)

**The report was NOT opened.** Routes tried on 2026-12-05, none bypassed or worked around:
- weforum.org publication page (curl and the fetch tool): HTTP 403 "Access Denied" (WAF block). Not retried with any other client identity.
- weforum.org/docs/WEF_Green_Public_Procurement_2022.pdf: HTTP 403 "Access Denied".
- www3.weforum.org/docs/WEF_Green_Public_Procurement_2022.pdf (the address a web search returned): HTTP 504 on three curl attempts; the fetch tool timed out twice ("No data for 30s").
- BCG press release (bcg.com/press/13january2022-green-government-procurement-practices-cut-global-emissions): curl returned a "Page Not Found" page, the fetch tool HTTP 403.
- A trade-press article citing the report (supplychaindigital.com): HTTP 403.
- No web-archive copy was sought (rule: no archive copies of blocked pages).

What exists only as web-search-engine summary text (a paraphrase by the search tool of the WEF page and the BCG press release, NOT the report's wording, not verified against the document):
- "governments currently spend $11 trillion every year, producing 7.5 billion tonnes of direct or indirect GHG emissions, roughly 15% of the world's total" (attributed by the search tool to the WEF page; the BCG release is said to give the same 15%).
- "up to 75% of the total" of procurement emissions said to stem from six industries; "approximately 40% ... abated for less than $15 per tonne".
- Year of the estimate, emissions scopes included, spending definition and data source or MRIO model: **not obtained**. A second search summary said the WEF paper and an SEI briefing "treat the 15% figure as an estimate" and do not describe it as an EXIOBASE, ICIO, GTAP or Eora model output; that is also unverified search-tool text.

### a2. Peer-reviewed global MRIO estimates of the footprint of government consumption (opened: abstracts only; full texts blocked or not tried)

1. Hertwich, E. G. and Peters, G. P. (2009), "Carbon footprint of nations: a global, trade-linked analysis", Environmental Science & Technology 43(16): 6414-6420, doi:10.1021/es803496a. Opened: the PubMed record (NCBI E-utilities, PMID 19746745), **abstract only**; the publisher page and PDF (pubs.acs.org) return a Cloudflare challenge ("Just a moment...") and were not opened. Abstract, verbatim: "We quantify greenhouse gas emissions associated with the final consumption of goods and services for 73 nations and 14 aggregate world regions." and "On the global level, 72% of greenhouse gas emissions are related to household consumption, 10% to government consumption, and 18% to investments." Scope per abstract: all GHGs (CO2e), global MRIO, final-consumption (consumption-based) allocation. The abstract gives no reference year; a secondary summary I opened (EDHEC Climate Institute policy note, Sept 2025, not peer-reviewed) says "With data from the early 2000s". No absolute Gt figure for government consumption in the abstract.

2. Chen, Z. M. (2013), "Embodied carbon dioxide emission by the globalized economy: a systems ecological input-output simulation", Journal of Environmental Informatics 21(1): 35-44, doi:10.3808/jei.201300230. Opened: abstract via the OpenAlex API (**abstract only**). Verbatim: "This study presents an embodiment analysis of carbon dioxide (CO2) emission originated in fossil fuels combustion for the world economy in 2004." and "Globally, CO2 emissions embodied in household fossil fuels combustion, in household commodity consumption, in government commodity consumption, and in investment are 3.99, 13.83, 2.07, and 5.22 Gt, respectively." Scope per abstract: 2004, CO2 from fossil-fuel combustion only, 112 regions and 57 sectors, final-demand categories as listed. (My arithmetic, not stated in the abstract: 2.07 / (3.99 + 13.83 + 2.07 + 5.22) = 2.07 / 25.11 = 8.2%.)

3. None further opened. Not global (so not counted): Wiedmann and Barrett (2011) on UK central government (seen only as described in the EDHEC note: "approximately 6-7% of the UK's total carbon footprint between 1990 and 2008"; the paper was not opened); the Finnish studies surfaced by search (abstract of Envir. Sci. Policy 2018, "share of public services and investments is 19% of the carbon footprint", seen in an OpenAlex abstract snippet, national scope). I did not find, in the searches run (web search, Crossref, OpenAlex), a peer-reviewed article that estimates global public-procurement emissions (as opposed to government final consumption) from an MRIO.

## b) Why the tool-by-tool comparison uses 88 tools and coder agreement uses 93

Sources: scripts/revival/r45a_merge_codes.py, scripts/revival/r45e_tracker_vs_statute.py, results/revival/r45_coder_agreement.json, results/revival/r45_tracker_vs_statute.json, results/revival/r45_statute_codes_adjudicated.csv; recounted from the CSV and the survey parquet on 2026-12-05.

- Frame: 107 original tools (+ 9 China tools, added by Amendment 1, which are reported separately: `agreement_china`). 14 of the 107 have no statute text found, leaving **93** with text found by both coders. The coder-agreement JSON compares the downstream codes (binding, environmental, numeric, scopes) on exactly those 93 tools (the code only requires both coders to have found text; it does not condition on in-force status).
- r45e keeps only tools with text found AND `in_force_ref == 1` in the adjudicated codes (the line `D = C[(C.text_found == 1) & (C.in_force_ref == 1)]`) and then compares each tool's tracker majority with the statute code. That is **88** tools. (Its inner join with the survey table drops the 9 China tools, which have no survey rows, before the count `n_tools_text_found = 93`; no other tool drops out at the join: all 107 original tools are in the survey file.)
- The 5 tools that drop out (text found, statute `in_force_ref` = 0), with the coders' stated reason:
  1. california#1 (CARB Advanced Clean Fleets Regulation Amendments): coded tool is the 2025 amendments, effective 10 Sep 2026, so not in force on 2025-12-31 (both coders flag that the pre-amendment 2023 rule was in force).
  2. colombia#1 (ANCP-Colombia Compra Eficiente 2025 standard tender documents for social infrastructure): Res. 539/2025 "rige a partir de su publicación" (16 Sep 2025) but applies only to procedures published from 16 Feb 2026 (art. 23), so not yet applicable.
  3. poland#1 (State Purchasing Policy 2026-2029): adopted 31 Mar 2026 (M.P. 2026 poz. 413), in force 2026-04-25, after the reference date.
  4. south-africa#1 (Public Procurement Act 28 of 2024): assented 2024, no commencement proclamation under s 69 by 2025-12-31 (later declared invalid by the Constitutional Court on 17 Sep 2026, per the coders' notes).
  5. united-states-of-america#3 (EPA and GSA Low Embodied Carbon Construction Materials Initiative): coded not in force because the unobligated IRA balances it rests on (secs. 60112, 60116, 60503) were rescinded by Pub. L. 119-21 on 4 Jul 2025.
- Four of the five (all but south-africa#1, whose tracker in-force mean is 0) are listed in the JSON key `tracker_in_force_but_statute_not` (the tracker's `status_in_force` majority is at least 0.5 for them).
- Check: 93 - 5 = 88, equal to `n` under binding, env and numeric in r45_tracker_vs_statute.json.
