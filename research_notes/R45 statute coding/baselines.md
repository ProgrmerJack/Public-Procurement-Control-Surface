# R45 - Pre-rule baselines for numeric GPP thresholds

Purpose: for the rules that carry most of the quantified procurement-emissions coverage, test whether each threshold **binds beyond practice** (it requires more than buyers already did before the rule) or is **slack** (it ratifies existing practice). Reference date for status: **2025-12-31**. Machine-readable version: `baselines.csv` (same rows). Research date: 2026-12-04.

Verdict scale: *binds beyond practice* / *partly* / *slack* / *unknown* (no numeric threshold, never entered compliance, or no baseline found).

Source caveats:
- EUR-Lex returned empty pages to the fetch tool. EU legal text was taken from Council PE-CONS documents and legislation.gov.uk copies.
- Several pages (ICCT, SCMP, Okaz, T&E, ccgp.gov.cn 2024, federalregister.gov HTML) returned 403 or a bot-check redirect. They were **not** bypassed. Figures from those pages are marked "via search" and should be re-checked before citation.
- "Share computed" means I did the arithmetic from the cited counts.

---

## 1. European Union

### 1.1 EED recast (EU) 2023/1791, Art. 7 + Annex IV: energy-efficient public procurement

**Threshold.** Art. 7(1): contracting authorities and entities, for contracts at or above the procurement-directive thresholds, shall "purchase only products, services buildings and works with high energy-efficiency performance in accordance with the requirements referred to in Annex IV to this Directive, unless it is not technically feasible." Annex IV:
- (a) energy-labelled products must meet "the criterion laid down in Article 7(2)" of Reg. 2017/1369. That criterion is "the highest two significantly populated classes of energy efficiency" (Reg. 2017/1369 Art. 7(2), checked against the legislation.gov.uk retained text).
- (b) ecodesign products must meet the "energy efficiency benchmarks".
- (c) for EU GPP "core" criteria, buyers only have to "make best efforts".
- (d) tyres must be in the "highest fuel energy efficiency class".
- (f) buildings bought or newly rented must be at least nZEB.

Source: PE-CONS 15/23 (data.consilium.europa.eu), Art. 7 and Annex IV. Transposition deadline: two years after entry into force, i.e. 11 Oct 2025.

**Baseline.** The predecessor rule (2012/27/EU Art. 6) bound **central governments only**. The Commission's recast proposal estimates that "the Union's share of public procurement contracts attributed to central government bodies is estimated to be approximately 16%. At Member States' level this varies between 5% and 86%" (COM(2021) 558, explanatory memorandum; Council ST-10745-2021-INIT). The same memorandum says Art. 7 removes "conditionalities with regard to cost-effectiveness, technical and economic feasibility." I found no EU-wide measurement of the share of public purchases already in the top label classes before 2023. Indicative GPP uptake data come from national monitoring, found via search:
- France: 19% of above-threshold contract value had at least one environmental criterion (2020).
- Lithuania: 7.2% of procurement value in 2019 and 9.6% in 2020, against a 50% target.

**Verdict: partly (low confidence).**
- Extending the rule to sub-central bodies, which hold about 84% of contract volume, very likely goes beyond prior practice.
- The product criterion is relative to the market distribution (the top two *significantly populated* classes), so by design it moves with the market.
- Annex IV(c) is best-efforts only, and a technical-feasibility exception remains.
- In force on 2025-12-31. No compliance data yet.

### 1.2 EED recast Art. 6: 3%/yr renovation of public bodies' buildings to nZEB/ZEB

**Threshold.** "at least 3 % of the total floor area of heated and/or cooled buildings that are owned by public bodies is renovated each year to be transformed into at least nearly zero-energy buildings or zero-emission buildings". The rate is calculated on buildings over 250 m² that were not nZEB on 1 Jan 2024. Art. 6(6) allows an alternative approach: equivalent energy savings, with renovation passports for 3% of floor area per year and nZEB reached by 2040 at the latest (PE-CONS 15/23).

**Baseline.** The predecessor rule (2012/27/EU Art. 5) covered **central government only**, and its standard was national minimum energy performance requirements, not nZEB. Cumulative achievement of the 3% obligation in 2014-2020, for Member States using the default approach, from COM(2022) 641, Table 3 (JRC, from Member State reports):

| MS | 2014-2020 obligation achieved (floor area) |
|---|---|
| BG | 59.3% |
| EE | 105.4% |
| EL | 27.7% |
| ES | 95.7% |
| IT | 99.6% |
| LT | 113.8% |
| LU | 148.9% |
| LV | 91.9% |
| PT | 27.2% |

Most alternative-approach Member States reported meeting their savings-equivalent target (Table 4). Economy-wide, the Renovation Wave (COM(2020) 662) puts the weighted annual energy renovation rate at about 1%, and deep renovations (at least 60% savings) at about 0.2%.

**Verdict: binds beyond practice (medium).** The recast widens scope to every public body and raises depth to nZEB, against a prevailing deep-renovation rate of about 0.2%. Caveats: the alternative approach and the feasibility exemptions still apply, and there are no post-transposition data yet.

### 1.3 Clean Vehicles Directive 2019/1161: buses

**Threshold.** Minimum clean-bus shares of procurement (Annex, Table 4): DE/IT/ES/NL 45% for 2 Aug 2021-2025 and 65% for 2026-2030; FR 43%/61%; HR 27%/38%; RO 24%/33%. "Half of the target must be zero-emission buses", so the ZE sub-target is 22.5% for most large Member States in period 1 (legislation.gov.uk copy of the Annex).

**Baseline (2019).**
- Battery-electric buses were about 11.6-12% of city-bus registrations in Western Europe plus Poland (Chatrou CME, reported by Sustainable Bus).
- Across all EU new buses over 3.5 t (ACEA 2019, via Sustainable Bus): 85.0% diesel, 4.0% electrically chargeable, 4.8% hybrid, 6.2% alternative fuels (mostly natural gas).

**Verdict: binds beyond practice (medium).** A ZE baseline of about 12% sits well below the 22.5% ZE sub-target, and the clean share (including gas) was well below 45%. Outcome (ICCT market spotlight, registrations-based, via search): "just 15 of the 27 EU Member States achieved their CV target but 18 achieved their ZEV target" in 2021-2025. ZE bus and coach share rose from 18.5% (2024) to 24.8% (2025). The Directive was in force on 2025-12-31. The Commission's first official report (TED/eForms based) is due 18 Apr 2026 (Implementing Reg. 2025/2606).

### 1.4 Clean Vehicles Directive: light-duty vehicles

**Threshold.** Clean-LDV share of LDV procurement: DE/IT/NL 38.5%, FR 37.4%, ES 36.3%, HR/RO 18.7%. Until end-2025, "clean" means at most 50 gCO2/km and real-driving emissions at no more than 80% of the limits; from 2026 the CO2 threshold is 0 g/km (Annex, Tables 2-3).

**Baseline.** Electrically chargeable cars were 3.0% of EU new-car registrations in 2019 and 10.5% in 2020 (ACEA full-year 2020 release). I found no public-fleet-specific baseline.

**Verdict: binds beyond practice (medium; market proxy).**

---

## 2. United States

### 2.1 IRA s.60503 / s.60506: Low Embodied Carbon (LEC) construction materials

**Threshold.** EPA Interim Determination (22 Dec 2022) defines "substantially lower" as a GWP "in the best performing 20 percent (Top 20 percent or lowest 20 percent in embodied greenhouse-gas emissions)". If none is available locally, Top 40 percent applies. If that is also unavailable, the material qualifies "if its GWP is better than the estimated industry average". Agencies estimate the percentiles from EPD databases or industry-wide EPDs.

**Baseline.**
- The thresholds are percentiles of the EPD-reported market. By construction, about 80%, 60% and 50% of EPD-holding products fail each tier.
- GSA's 2023 pilot (11 projects, over $300m of LEC materials) found LEC glass and steel "widely available". It found compliant concrete availability "a challenge, particularly in remote project areas" (GSA blog, 12 Dec 2023; pilot report, Dec 2023).
- Spending: of GSA's $2.15bn, $767m (36%) was obligated and $102m (5%) expended for LEC materials as of Jan 2025 (GAO-25-107349).

**Status in 2025.** Public Law 119-21 (One Big Beautiful Bill Act, 4 Jul 2025):
- s.60021: "The unobligated balances of amounts made available to carry out section 60503 ... are rescinded."
- s.60024: rescinds unobligated balances for 23 U.S.C. 179 (FHWA low-carbon transportation materials, i.e. IRA s.60506).
- s.60015: rescinds the s.60116 EPD/labeling funds.

**Verdict: partly (low).** At the top-20% tier the relative threshold binds within the EPD pool. The cascade down to "better than average" makes it much weaker wherever local supply is thin. By end-2025 the requirements apply only to projects with funds already obligated.

### 2.2 FAR Case 2022-006: sustainable procurement (FAC 2024-05, 89 FR 30212, 22 Apr 2024)

**Threshold.** Agencies must procure sustainable products and services "to the maximum extent practicable". There is no numeric share.

**Status 2025.** Under the Revolutionary FAR Overhaul, a class-deviation memo (2 May 2025) and the Part 23 deviation guide made three changes:
- removed "services" from "sustainable products and services";
- narrowed "sustainable products" to four statutory programs (CPG recovered content, ENERGY STAR/FEMP, BioPreferred, SNAP);
- "removed all references to EPA purchasing programs" (WaterSense, Safer Choice, EPEAT).

The April 2024 rule "remains in effect until changed" (Beveridge & Diamond alert, 13 Nov 2025).

**Verdict: unknown.** There is no numeric threshold to test. The statutory programs that remain predate the rule.

### 2.3 DOE Clean Energy Rule (EISA 2007 s.433; 10 CFR 433/435 subpart B)

**Threshold.** For projects whose design for construction begins in FY2025-2029, a 90% reduction in on-site fossil-fuel-generated energy. From FY2030, on-site fossil fuel use is eliminated. Agencies can petition for a downward adjustment (89 FR 35384; DOE press release).

**Status.**
- The compliance date (1 May 2025) was stayed to 1 May 2026 (90 FR 18911, 5 May 2025).
- It was then "further stayed until September 1, 2026" (FR doc 2026-07628, RIN 1904-AG17, titled "Repeal of Fossil Fuel Restrictions for New Federal Buildings and Major Renovations of Federal Buildings").
- DOE: "Federal agencies are not required to comply ... during this time."

**Baseline.** No pre-rule measure of fossil-fuel use in new federal building designs was found.

**Verdict: unknown.** The rule never entered compliance and was not binding on 2025-12-31.

### 2.4 EO 14057: federal fleet ZEV acquisitions

**Threshold.** Light-duty acquisitions 100% ZEV by end FY2027; all acquisitions 100% ZEV by 2035 (GAO-25-106972).

**Baseline.**
- FY2021: "less than 1 percent of federal vehicles were classified as zero-emission" (GAO-23-105635).
- The White House fact sheet of 9 Dec 2024 says the fleet "included fewer than 2,000 ZEVs" at the start of 2021.
- FY2023 (GAO-25-106972): government-wide light-duty orders through GSA were 5,500 ZEVs and 25,252 gas vehicles, against a combined ZEV target of 9,477. That is a ZEV share of about 17.9% (share computed), and about 60% of the self-set target.

**Status.** EO 14148 s.2(rr) (20 Jan 2025) revoked EO 14057.

**Verdict: binds beyond practice (high).** The target was far above practice and was not met. The mandate was revoked in January 2025.

---

## 3. Japan

### 3.1 Green Purchasing Act (Act No. 100 of 2000, in force 1 Apr 2001): Basic Policy

**Threshold.** State bodies set annual procurement policies and targets (typically 100%) for designated items that meet the Basic Policy judgment criteria.

**Baseline (MOE, 5 Jun 2012, FY2010 results).**
- In FY2001, the year the Act took effect, "特定調達品目数に占める調達率が95%以上の品目数の割合は44.4%であった" (only 44.4% of designated items reached a 95%+ procurement rate). The rate has been at 90% or more since FY2004.
- Copy paper procurement had risen steadily since the 1995 government action plan and was already 92.6% in FY2001.
- Market share of criteria-meeting products: staplers 15.6% (FY2000), 50.0% (FY2004), 96.2% (FY2010); straight-tube 40W fluorescent lamps 37.0%, 49.9%, 79.3%.
- FY2010: 186 of 190 items (97.9%) at 95% or more.
- FY2023: 174 of 217 items (80.2%) at 95% or more, after criteria tightening (via search of MOE material).

**Verdict: partly (medium).** The criteria were binding relative to FY2000-01 practice for many items. Since then compliance has been near-saturated, and the criteria are periodically reset toward the market. Where buyers already complied, as with copy paper, the Act ratified existing practice.

### 3.2 Standards for Environmental Conservation of Government Buildings (MLIT) and the Government Action Plan

**Threshold.** New government buildings are in principle to be ZEB Oriented or better; this was written into the Standards in March 2022. The aim is an average of ZEB Ready across new buildings by FY2030 (Cabinet decision, Feb 2025).

**Baseline.** Not found. **Verdict: unknown (low).**

---

## 4. Republic of Korea: Act on Promotion of Purchase of Green Products (2005)

**Threshold.** Public institutions must buy green products (eco-label or GR mark) when they are available. Agencies set their own annual implementation targets, and PPS applies Minimum Green Standards to listed items. There is no numeric share.

**Baseline.**
- Public-institution green purchases were KRW 254.9bn in 2004, before the mandate, and KRW 4,268.4bn in 2022: "'04년 2,549억원에서 '22년 42,684억원으로 16배 이상 증가" (index.go.kr indicator 1457, MOE).
- Share of PPS product purchases meeting minimum green criteria: under 1% (2010), over 16% (2014), 16.9% (2020), 18.7% (2021), 17.5% (2022), 17.9% (2023) (Open Contracting Partnership 2024, citing the Korea Institute of Procurement).

**Verdict: partly (low).** The large increase after 2005 suggests the Act moved practice. But the growth figures are nominal, there is no fixed threshold, and the targets are self-set.

---

## 5. India: Renewable Purchase Obligations

**Threshold.**
- The Ministry of Power order of 22 Jul 2022 sets a consolidated RPO rising from 24.61% (2022-23) to 43.33% (2029-30).
- The Energy Conservation Act notification of 20 Oct 2023 makes it a consumption obligation on designated consumers.
- For 2024-25 the consolidated target is 29.91%: wind 0.67%, hydro 0.38%, distributed RE 1.50%, other 28.10% (Forum of Regulators (FOR), RPO Compliance Report FY2024-25).

**Applicability.** This is **not a public-procurement rule.** It obliges distribution licensees (mostly state-owned), captive users and open-access consumers.

**Baseline.**
- Discom compliance "has remained modest at less than 70% till FY2022" (ICRA, Aug 2022, via search).
- FY2024-25 (FOR report), utilities meeting the 29.91% target: Arunachal 75.52%, Himachal Pradesh 74.43%, Uttarakhand 59.58%, Kerala 37.77%, Haryana 35.98%, Punjab 32.95%.
- FY2024-25, utilities falling short: Chhattisgarh CSPDCL 11.19%, Bihar NBPDCL/SBPDCL 19.44%/21.03%, Rajasthan DISCOMs 20.47-22.39%, Madhya Pradesh 25.57%, Tripura 1.87%.
- Many state regulators did not submit complete data.

**Verdict: binds beyond practice (medium).** Shortfalls persist for many obligated utilities and enforcement is weak. Hydro-rich states over-comply.

---

## 6. Saudi Arabia and Indonesia

- **Saudi Arabia: government vehicle purchase/lease controls.** A Cabinet decision requires agencies to choose "the highest fuel-efficiency levels" when buying or leasing vehicles. SCEE provides a high-efficiency vehicle list and reviews the minimum fuel-economy standard annually (Okaz, via search; the article returned 403). A Feb 2025 Umm al-Qura notice (uqn.gov.sa) orders a review of the controls' technical schedules, which are not public. No numeric threshold or baseline was found. **Unknown.**
- **Indonesia: Perpres 16/2018 (amended by Perpres 12/2021).** Sustainable procurement is a stated objective (economic, social and environmental aspects), with no numeric threshold. A 2020 JTA-LAN article notes that LKPP's 2018 performance report disclosed nothing on implementation. **Unknown.**
- **Indonesia: Inpres 7/2022 (13 Sep 2022).** It instructs ministries, agencies and regional governments to accelerate battery-EV use as official vehicles through purchase, lease or conversion. There is "no numeric target" and no deadline (Setkab release). No national tally of government EVs was found. In Nov 2023 an adviser to the Energy Minister said not all agencies had adopted EVs, citing cost standards. **Unknown.** PR 55/2019's government-fleet provisions were not separately verified.

---

## 7. China

### 7.1 NEV procurement

**2014 plan (政府机关及公共机构购买新能源汽车实施方案).**
- Threshold: for 2014-2016, central state organs and government bodies in NEV pilot cities must make NEVs at least 30% of new and updated vehicles, rising thereafter. Other provinces: 10% (2014; 15% in key regions), 20% (2015), 30% (2016).
- Baseline: national NEV sales were 74,763 in 2014 against about 23.49m vehicles, or about 0.3% (CAAM; share computed).
- **Verdict: binds beyond practice (medium).** Actual government compliance in 2014-2016 was not found.

**2021 plan and 2024 MOF notice.**
- Thresholds:
  - The 14th FYP public-institution plan (Jun 2021) says "新增及更新车辆中新能源汽车比例原则上不低于30%" (NEVs in principle at least 30% of new and replacement vehicles).
  - The MOF notice of 30 Dec 2024 says "年度公务用车采购总量中新能源汽车占比原则上不低于30%" (NEVs in principle at least 30% of annual official-vehicle purchases), where NEVs meet operational needs.
  - Vehicles on fixed urban routes, such as those for confidential communications, are "原则上100%" (in principle 100%) NEV.
- Baseline: national NEV share of new-vehicle sales was 31.6% (2023), 40.9% (2024) and 47.9% (2025) (CAAM via Xinhua and JETRO). In the 13th FYP period, public institutions deployed about 261,000 NEVs (14th FYP plan, background section).
- I found no national figure for government NEV procurement share. A press headline (The Paper, Dec 2024) says NEVs exceeded 60% of new official cars in several localities.
- **Verdict: slack (medium).** By 2024-25 the 30% floor was below market share, and the "in principle" and needs-based qualifiers soften it further. It was binding at adoption in 2021 relative to the 2020 market.

### 7.2 Energy-saving product mandatory list (★ items) and environmental-label priority

**Threshold.**
- 国办发〔2007〕51号 (2007): "在积极推进政府机构优先采购节能(包括节水)产品的基础上，选择部分节能效果显著、性能比较成熟的产品，予以强制采购" (building on priority purchasing of energy- and water-saving products, selected products with marked savings and mature performance are made mandatory). One selection criterion is at least 5 suppliers.
- 财库〔2019〕9号 replaced the product lists with catalogue-item management. Only products holding valid designated-body certificates count. Starred (★) catalogue items are mandatory; other items get priority.

**Statistics.** MOF 全国政府采购简要情况 (annual national procurement summary), share of mandatory plus priority purchases in same-category purchases:

| Year | Energy/water-saving: CNY bn | Share of same category | Environmental-label share | Source |
|---|---|---|---|---|
| 2015 | 134.63 | 71.5% | 81.5% | gks.mof.gov.cn |
| 2016 | 134.4 | 76.2% | 81.5% | m.mof.gov.cn |
| 2018 | 165.38 | 90.1% | 90.2% | Yicai / China News citing MOF (via search) |
| 2020 | 56.66 | 85.7% | 85.5% | gks.mof.gov.cn |
| 2021 | 61.21 | 86.9% | n/c | MOF (via search) |
| 2022 | 52.04 | 89.7% | 87.1% | MOF / Economic Daily |
| 2023 | 35.72 | 83.9% | n/c | MOF (via search) |
| 2024 | 33.72 | 92.48% | n/c | ccgp (via search; page 403) |
| 2025 | 38.49 | 90.92% | 87.41% | gks.mof.gov.cn (28 Sep 2026) |

n/c = not collected. The absolute amounts fall sharply between 2018 and 2020. This coincides with the 2019 change to catalogue-plus-certification management (财库〔2019〕9号), so the series probably has a scope break in 2019. That is my inference; MOF does not explain it.

**Market-side baseline.** IISD (2015): "for photocopiers, refrigerators, panel TVs, washing machines and computer monitors, more than 80 per cent of all available products qualify to be on the Energy Conservation Product list ... the listing criteria are not co-related with best-in-class energy-efficiency improvements." I found no pre-2007 share of government purchases.

**Verdict: slack (medium).** The criteria admit most of the market, and the list works mainly as an eligibility screen. Cao & Zhou (2014) found the energy-efficiency weight in award decisions was 5-8%. The aggregate share mixes mandatory and priority items, so compliance on ★ items alone cannot be isolated.

### 7.3 Green building materials in government-procured works

See `china_crosscheck.md` (c).
- Threshold: covered projects "应当全部采购和使用符合相关标准的建材" (must purchase and use only compliant materials) for materials in the demand standard. The 2025 standard requires 100% for mandatory categories and at least 40% green materials in optional categories.
- Pre-pilot baseline: none found. **Verdict: unknown.**

---

## 8. Summary of verdicts

| Rule | Verdict | Conf. | Status 2025-12-31 |
|---|---|---|---|
| EU EED Art. 7/Annex IV | partly | low | in force (transposition due 11 Oct 2025) |
| EU EED Art. 6 (3% nZEB) | binds beyond practice | medium | in force |
| EU CVD buses | binds beyond practice | medium | in force |
| EU CVD LDVs | binds beyond practice | medium | in force |
| US IRA LEC (60503/60506) | partly | low | unobligated funds rescinded (P.L. 119-21) |
| US FAR 2022-006 | unknown (no number) | medium | narrowed by RFO deviations |
| US DOE Clean Energy Rule | unknown (never in compliance) | medium | stayed; repeal pending |
| US EO 14057 fleet ZEV | binds beyond practice | high | revoked 20 Jan 2025 |
| Japan Green Purchasing Act | partly | medium | in force |
| Japan gov. buildings ZEB standard | unknown | low | in force |
| Korea Green Products Act | partly | low | in force |
| India RPO | binds beyond practice (not GPP) | medium | in force |
| Saudi gov. vehicle controls | unknown | low | in force (schedules not public) |
| Indonesia PR 16/2018 | unknown (no number) | low | in force |
| Indonesia Inpres 7/2022 | unknown (no number) | low | in force |
| China NEV 2014 (30%) | binds beyond practice | medium | superseded |
| China NEV 2021/2024 (30%) | slack | medium | in force |
| China ★ energy-saving list | slack | medium | in force |
| China green building materials | unknown | low | in force (101 cities from 2025) |

Pattern:
- The rules that clearly bind beyond practice are EU (CVD, EED Art. 6) and the revoked US fleet mandate.
- China's numeric rules have become slack: they are certification lists that most of the market passes, and an NEV floor below the market share.
- Japan's and Korea's rules moved practice early on but are now near saturation (Japan) or self-targeted (Korea).
- Most US rules were stayed, narrowed, revoked or defunded during 2025.

## Sources (principal)
- PE-CONS 15/23 (EED recast text): https://data.consilium.europa.eu/doc/document/PE-15-2023-INIT/EN/pdf
- COM(2021) 558 proposal: https://data.consilium.europa.eu/doc/document/ST-10745-2021-INIT/en/pdf
- COM(2022) 641 (2020 EE targets report, Art. 5 tables): https://data.consilium.europa.eu/doc/document/ST-14914-2022-INIT/en/pdf
- Reg. 2017/1369 Art. 7: https://www.legislation.gov.uk/eur/2017/1369/article/7
- ODYSSEE-MURE policy brief on public buildings: https://www.odyssee-mure.eu/publications/policy-brief/public-buildings-new-efficiency.html
- Renovation Wave figures (BPIE analysis): https://build-up.ec.europa.eu/sites/default/files/content/bpie_renovation_wave_analysis_052021_final.pdf
- CVD Annex: https://www.legislation.gov.uk/eudr/2019/1161/annex
- ACEA 2020 fuel types: https://www.acea.auto/fuel-pc/fuel-types-of-new-cars-electric-10-5-hybrid-11-9-petrol-47-5-market-share-full-year-2020/
- ACEA 2019 buses (Sustainable Bus): https://sustainable-bus.com/news/bus-market-eu-2019-electric-bus-acea
- Chatrou e-bus 2019/2020: https://www.sustainable-bus.com/news/electric-bus-market-2020-europe/
- ICCT HDV quarterly (CVD spotlight; via search): https://theicct.org/publication/eu-hdv-market-development-quarterly-january-march-2026-jun26/
- EPA Interim Determination: https://www.epa.gov/system/files/documents/2023-01/2022.12.22%20Interim%20Determination%20on%20Low%20Carbon%20Materials%20under%20IRA%2060503%20and%2060506_508.pdf
- GSA LEC pilot blog: https://www.gsa.gov/blog/2023/12/12/gsa-pilot-spurring-market-for-clean-construction-materials
- GAO-25-107349: https://files.gao.gov/reports/GAO-25-107349/index.html
- P.L. 119-21: https://www.govinfo.gov/content/pkg/PLAW-119publ21/html/PLAW-119publ21.htm
- FAR sustainable procurement rollback: https://www.bdlaw.com/publications/trump-administration-moves-forward-with-rollback-of-sustainable-procurement-language-in-far/
- DOE CER stays: https://www.govinfo.gov/content/pkg/FR-2025-05-05/html/2025-07743.htm ; https://public-inspection.federalregister.gov/2026-07628.pdf ; DOE release https://www.energy.gov/node/4840602
- GAO-25-106972: https://gao.gov/assets/gao-25-106972.pdf ; GAO-23-105635: https://www.gao.gov/products/gao-23-105635
- White House fact sheet 9 Dec 2024: https://bidenwhitehouse.archives.gov/briefing-room/statements-releases/2024/12/09/fact-sheet-biden-%e2%81%a0harris-administration-leads-by-example-leveraging-the-federal-government-to-catalyze-clean-energy-jobs-and-cut-costs-and-pollution
- EO 14148: https://govinfo.gov/content/pkg/FR-2025-01-28/html/2025-01901.htm
- Japan MOE FY2010 results: https://www.env.go.jp/content/000074380.pdf ; https://www.env.go.jp/press/15319.html
- Japan Government Action Plan / ZEB: https://www.env.go.jp/content/900518082.pdf
- Korea index.go.kr: https://www.index.go.kr/unify/idx-info.do?idxCd=1457 ; OCP: https://www.open-contracting.org/2024/09/25/how-south-korea-enables-its-green-transition-through-green-public-procurement/
- India FOR RPO report FY2024-25: https://forumofregulators.gov.in/Data/study/RPO%20Report_FY2024-25.pdf ; ORF: https://www.orfonline.org/expert-speak/renewable-purchase-obligations-unobliging-states ; ICRA: https://www.icra.in/Rating/DownloadResearchSummaryReport?id=4557
- Saudi: https://www.uqn.gov.sa/details?p=27010
- Indonesia Inpres 7/2022: https://setkab.go.id/presiden-terbitkan-inpres-penggunaan-kendaraan-dinas-listrik/
- China 14th FYP public institutions plan: https://www.gov.cn/zhengce/zhengceku/2021-06/04/content_5615536.htm
- MOF NEV notice (The Paper): https://www.thepaper.cn/newsDetail_forward_29795244
- CAAM 2024 (Xinhua): https://www.xinhuanet.com/auto/20250113/25673737a0724eb59f0314189a643e5a/c.html ; 2025 (JETRO): https://www.jetro.go.jp/biznews/2026/01/801411bcbc15f719.html
- MOF procurement summaries: http://gks.mof.gov.cn/ztztz/zhengfucaigouguanli/201608/t20160811_2385409.htm (2015); http://m.mof.gov.cn/czxw/201708/t20170824_2683523.htm (2016); http://gks.mof.gov.cn/tongjishuju/202109/t20210903_3750619.htm (2020); http://gks.mof.gov.cn/tongjishuju/202306/t20230629_3893429.htm (2021); https://www.ccgp.gov.cn/news/202312/t20231226_21337135.htm (2022); http://m.mof.gov.cn/czsj/202409/t20240913_3943796.htm (2023); http://www.ccgp.gov.cn/news/202511/t20251113_25686333.htm (2024); http://gks.mof.gov.cn/tongjishuju/202609/t20260928_3998199.htm (2025); https://www.yicai.com/news/100322813.html (2018)
- 国办发〔2007〕51号: https://www.gov.cn/zwgk/2007-08/06/content_707549.htm
- IISD 2015 China GPP: https://www.iisd.org/sites/default/files/publications/how-gpp-contributes-sustainable-development-china.pdf
