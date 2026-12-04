# R45 - Pre-rule baselines for numeric GPP thresholds (batch 2)

Purpose: a second batch of the test in `baselines.md`. For each rule, does its quantified threshold **bind beyond practice** (it requires more than buyers did before the rule), **partly**, or is it **slack** (it ratifies existing practice)? Status reference date: **2025-12-31**. Machine-readable version: `baselines2.csv` (same rows). Research date: 2026-12-04.

Verdict scale (as in batch 1): *binds* / *partly* / *slack* / *unknown* (no numeric threshold, never entered compliance, or no baseline found).

Source caveats:
- These pages returned 403, 503, a refused connection, a login/SPA shell or an error, and were **not** bypassed: OECD "Harnessing public procurement for the green transition" (Italy and France chapters), DAJ/OECP recensement pages and the 2023 figures PDF, ASU SPRI Italy report (522), CEPS-CoE 2012 GPP uptake report (redirects to a CIRCABC app), TBS standard text on tbs-sct.canada.ca ("Request Rejected"), verwaltungsvorschriften-im-internet.de (503), SEMARNAT compendium tables (port 8443 refused), thefoodtech.com (403).
- Figures marked "via search" come from search-result summaries or secondary reports and were not read in the primary document. Re-check them before citation.
- "Share computed" means I did the arithmetic from the cited counts.
- Where only a market share was found, it is labelled a **market proxy** for public purchasing.

---

## 1. Italy: mandatory CAM (L. 221/2015 art. 18 -> D.Lgs. 50/2016 art. 34 -> D.Lgs. 36/2023 art. 57(2))

**Threshold.**
- D.Lgs. 36/2023 art. 57(2): contracting authorities must insert "almeno delle specifiche tecniche e delle clausole contrattuali contenute nei criteri ambientali minimi" (at least the technical specifications and contract clauses of the CAM) in design and tender documents for the covered categories. Source: Brocardi text of art. 57. Comma 2 was amended by DL 73/2025 (conv. L. 105/2025); the amended wording was not re-read. Administrative courts treat omission of the applicable CAM as making the call for tenders unlawful (case law via search).
- History:
  - L. 221/2015 made CAM mandatory from Feb 2016.
  - D.Lgs. 50/2016 art. 34 required CAM for at least 50% of tender value in non-energy categories, with energy-related categories at 100%. The energy-category detail is recalled, not re-verified.
  - D.Lgs. 56/2017 raised all categories to "il 100% dei bandi", above and below EU thresholds, including direct awards (commentary by Leonardi, via search).
- So the threshold is effectively **100% of covered tenders**.

**Baseline (pre-mandate, ISTAT "Ambiente urbano" survey of provincial capitals, 2014-2015).** Source: ISTAT, Ambiente urbano, data year 2015, published Nov 2016. Only "26 città" (of 116 capitals, about 22%, share computed) applied "almeno un criterio ambientale minimo per tutte le forniture di beni o servizi" (at least one CAM to all supplies of goods or services).

By category (capitals that bought the category):

| Category | 2015: applied >=1 CAM | 2015: applied all CAM | 2014 |
|---|---|---|---|
| Copy/stationery paper | 80/111 (72%) | 45/111 (41%) | 78/115 (68%) >=1 CAM |
| Energy services (street/building lighting, HVAC) | 46/81 (57%) | 43/81 (53%) | 45/77 (58%), of which 31 all |
| Catering (canteens, food supply) | 63/85 (74%) | 50/85 (59%) | 56/76 (74%), of which 43 all |
| Transport vehicles | 27/34 (79%) | 19/34 (56%) | 21/31 (68%), of which 15 all |

Percentages are share computed. Paper by volume: CAM-compliant A4 copy paper was 61.9% of reams in 2015 and 54.1% in 2014. Vehicle fleet stock: 4.1% electric or hybrid, 8.2% methane and 5.0% LPG, against 82.8% petrol or diesel (2015). No pre-mandate baseline exists for construction/buildings: the first building CAM is DM 24 Dec 2015, adopted at the same time as the mandate.

**After the mandate (same ISTAT survey; the unit is the capital x category purchase case).**
- 2017-2019 average: CAM applied in 67.7% of cases (4.4 of 6.5 categories). 2019: 68.8% overall; North 76.9%, Centre 74.1%, South 46.3%.
- 2023: CAM applied, "almeno in parte" (at least in part), in 77.5% of cases, +9.5 points on 2021. That implies about 68.0% in 2021 (share computed). 97 of 104 capitals applied CAM at least partly (89 in 2021).
- Civic survey by Osservatorio Appalti Verdi (Legambiente and Fondazione Ecosistemi, VII Report 2024, bandi 2023; self-reported):
  - Average performance index: 62% across the sample, 79% in metropolitan comuni, 76% for regional central purchasing bodies, 56% for park authorities, 63% for ASL (local health authorities).
  - Metropolitan comuni: Edilizia (building) CAM, toner, street furniture and catering CAM each applied at 83%; paper and interior furnishings at 86%.
  - Regional central purchasing bodies: catering 90%, cleaning 86%.
  - Main obstacle reported: difficulty drafting tenders (53%).

**Verdict: binds (medium), for vehicles, energy/buildings_ops, food and other (paper/office supplies).**
- Before the mandate, only 41-59% of buying capitals applied the full CAM set in any category, and 22% applied a CAM to all supplies.
- The 100% requirement therefore went well beyond practice. Practice was still below 100% in 2023 (77.5% at least partial application), so the rule binds and compliance is incomplete.
- For construction there is no pre-rule baseline. That row is **unknown**, although post-rule application in metropolitan comuni is 83% (self-reported).
- Caveat: the ISTAT unit is "applied at least one / at least partly", which is looser than the legal test. True compliance with all mandatory specifications is lower than the post-rule figures.

## 2. Italy: D.Lgs. 102/2014 art. 6 + Annex 1 (central administrations)

**Threshold.** Art. 6(1): "Le pubbliche amministrazioni centrali si attengono al rispetto dei requisiti minimi di efficienza energetica di cui all'allegato 1" (central administrations must meet the minimum energy-efficiency requirements of Annex 1). This applies to purchases or new leases of buildings (any value) and to products and services at or above EU thresholds. Annex 1 requirements:
- energy-labelled products: "Classe di efficienza energetica più elevata possibile in considerazione dell'esigenza" (the highest efficiency class possible, given the need for sufficient competition);
- office equipment: Energy Star-equivalent;
- tyres: highest fuel-efficiency class (Reg. 1222/2009);
- buildings: the national minimum energy-performance requirements (D.Lgs. 192/2005 implementing decrees); D.Lgs. 141/2016 added verification through the energy performance certificate (APE).

Art. 6(4) allows derogation where the requirement is not consistent "con le valutazioni di costo-efficacia, fattibilità economica e idoneità tecnica" (with cost-effectiveness, economic feasibility and technical suitability) or would severely restrict competition. Source: consolidated text at bosettiegatti.eu.

**Baseline.**
- No measurement of central administrations' energy-class purchasing before 2014 was found. Central bodies buy largely through Consip conventions, which already embedded the office-IT CAM, so the product requirement was partly pre-existing practice (inference).
- Buildings, stock proxy: 74.1% of residential APEs on SIAPE were in classes E-G at end-2019. Non-residential APEs in F-G fell from 40.9% to 30.9% between the 2023 and 2024 reports (ENEA/CTI, via search).
- No compliance data found.

**Verdict: partly (low), for energy, equipment, buildings_ops and vehicles (tyres).**
- The product rule is self-calibrating: the "highest class possible" given competition.
- The building rule (new-build minimum standards for buildings bought or leased) is far above the existing stock, but cost-effectiveness derogations apply.
- Superseded in part by the EED recast (see batch 1, row 1.1). Transposition into Italian law was not checked.

## 3. Germany: KSG s.13 + AVV Klima (in force 1 Jan 2022)

**Threshold.** Source: AVV Klima, BAnz AT 22.10.2021 B1.
- s.2(3): GHG emissions are monetised with "ein CO2-Preis, mindestens der nach § 10 Absatz 2 des Brennstoffemissionshandelsgesetzes (BEHG) gültige Fest- oder Mindestpreis" (a CO2 price of at least the BEHG fixed or minimum price). The BEHG path is EUR 30/t in 2022-23, 45 in 2024 and 55 in 2025. These values were not re-checked in this pass.
- s.3 + Anlage 1: negative list of items "dürfen von den Dienststellen des Bundes nicht beschafft werden" (that federal offices may not procure) unless urgently required in the public interest. Items with numbers:
  - multisplit/VRF air conditioners over 10 kW;
  - chillers over 10 kW with refrigerant GWP >= 150;
  - non-road mobile machinery below EU Stage V;
  - products whose cardboard transport packaging is below 85% recycled material.
- Items without numbers: single-use beverage packaging, disposable tableware, patio heaters, capsule coffee machines, SF6 switchgear, HFC-containing building materials.
- Evaluation is due five years after entry into force (about 2027).

**Baseline.**
- Federal pre-rule practice (Vergabestatistik, BReg answer BT-Drs. 20/13506, 21 Oct 2024): contracts with sustainability criteria were "Bund 3,97 Prozent" (2021) and "9,58 Prozent" (2022), measured relative to total contract volume. All levels: 27.03% (2021) and 23.89% (2022). The metric covers sustainability criteria generally, not climate specifically.
- A DIW survey (2017-2019, all government levels) found a CO2 shadow price used in fewer than 30% of environmentally oriented procedures. The Bundesrechnungshof (2022 audit of sustainable federal procurement) found many contracting authorities chose not to apply a shadow price in construction. Both are cited in FÖS/Bertelsmann (Aug 2025).
- Bertelsmann FocusPaper 28 (2025): shadow prices are "in der Praxis noch nicht in der Breite angewandt" (not yet widely applied in practice).
- Item proxies:
  - Stage V has been mandatory EU-wide for new NRMM engines since 2019-2020, so that item ratifies existing law.
  - Chillers with GWP >= 150 were common before 2022 (inference; no market statistic found).
- Analogue from Baden-Württemberg (state rule, EUR 300/t): the shadow price is about 2-4% of total construction cost on three projects. It changed the ranking of heating options in one worked example (FM BW evaluation, Mar 2025).

**Verdict: partly (low), for construction, buildings_ops, equipment, food and other.**
- The CO2-price floor binds relative to a pre-2022 practice of no shadow price, but it is low (BEHG level) and applied "where possible".
- The negative list mixes slack items (Stage V) with binding ones (low-GWP chillers, 85% recycled packaging).
- No federal compliance evaluation exists. The federal sustainability-criteria share rose from 3.97% to 9.58% in the first AVV Klima year.
- A successor "AVV Sozial und umweltbezogen nachhaltige Beschaffung" was in draft (Lobbyregister, 2025). I assume AVV Klima was in force on 2025-12-31 but did not verify it.

## 4. France: Loi Climat et Résilience art. 35 (CCP L.2152-7, L.2112-2) + Loi 2023-973 (Industrie verte) art. 29

**Threshold.**
- From consultations launched on or after **22 Aug 2026**: the date in Banque des Territoires and Seban; service-public.fr says 21 Aug, so the exact day differs by source.
- Every contract must include **at least one environmental award criterion** (CCP L.2152-7; concessions L.3124-5) and **at least one environmental execution condition** (L.2112-2, L.3114-2).
- The DAJ recommends weighting the environmental criterion at about 10-15%.
- Loi 2023-973 (23 Oct 2023) art. 29:
  - amends L.2152-7;
  - creates a discretionary exclusion for firms that have not filed their GHG balance (BEGES) (L.2141-7-2 / L.3123-7-2) (CMS, via search).
  - No numeric threshold. The text of the L.2152-7 change was not verified.

**Baseline (OECP recensement).**
- Contracts with an "environmental consideration": 18.7% (2021) and 29.2% (2022) of contracts over EUR 90k. 2022 by buyer type: network operators and public companies 50.4%, State and hospitals 27.9%, local authorities 18.1%. Source: OECP 2022 census via Acteurs Publics, 5 Jan 2024.
- 2024: "25 % des considérations environnementales" (25% included environmental considerations; OECP, Les chiffres des marchés publics 2024, Mar 2026, via Seban & Associés).
- PNAD 2022-2025 target: 100% of contracts with at least one environmental consideration by 2025.

**Verdict: binds (medium), for all groups.** The rule requires 100% (with exceptions for some small or emergency contracts) against roughly 19-29% practice. It was **not yet applicable on 2025-12-31**.

## 5. UK: Government Buying Standards (mandatory for central government)

**Threshold.**
- GBS paper (revised Quick Wins, IA 20 Jan 2010; GBS spec): copying and graphic paper "must have 100% recycled content". For printed publications, at least 50% of annual purchases by weight must have at least 75% recycled content, and the rest at least 25%.
- Other GBS (ICT, vehicles, food and catering, furniture, construction) set product-specific minimum specifications. They have no single share.
- GBS was introduced as "Quick Wins" in 2003, rebranded in 2008, and became GBS in 2011 (NAO EAC briefing, 2013).

**Baseline.**
- Paper: the 2010 Defra impact assessment estimated total public-sector paper procurement at about 500,000 t a year, "of which it is estimated that only 50,000 tonnes of this is recycled". That is about **10%** (share computed; whole public sector; central government about 200,000 t). The Quick Wins 100% recycled rule for copier paper already applied, so practice lagged the standard.
- Compliance evidence:
  - NAO 2013: "limited monitoring", "not all departments were complying with mandatory sustainable procurement standards", and "very few" disclosed GBS compliance.
  - GGC 2013-14 report: "90-100% compliance for office paper by CO, DCLG, DECC, DfE, DfiD, DWP, MOD and MOJ"; "full compliance" on office ICT for 9 departments (self-reported, incomplete).
  - GGC 2017-18 and 2019-20: most departments report GBS "embedded". Some (DIT, FSA, HMT, LOD, ONS) simply assume Crown Commercial Service (CCS) frameworks are compliant.
  - GGC 2021-24: no GBS compliance metric; paper purchases were 66% below the 2017-18 baseline (1.45m reams in year 3 against 4.30m).

**Verdict:**
- **Paper (other): binds (medium).** Practice was about 10% recycled against a 75-100% requirement. Reported compliance later reached 90-100% among reporting departments.
- **Other GBS categories (equipment, vehicles, food, construction): unknown (low).** There is no pre-GBS baseline and only qualitative, self-reported compliance.

## 6. Canada: TBS Standard on Embodied Carbon in Construction (effective 31 Dec 2022; amended 20 Mar 2025)

**Threshold.**
- Major construction projects (CAD 5m or more and at least 100 m3 of ready-mix concrete; one notice says CAD 10m) must disclose the concrete's embodied carbon and show "a reduction of at least 10% compared to the regional industry average" EPD baseline (TBS progress page; standard text via search).
- The 2025 amendment, effective 1 Sep 2025 (via search), adds structural and reinforcement steel and whole-building LCA. TBS describes it as "either a 30% reduction in the embodied carbon compared to the baseline or the maximum reduction achievable within a 2% premium on net construction cost" (via search; Contracting Policy Notice 2025-6 confirms the scope but not the figures).

**Baseline.**
- By construction the baseline is the regional industry-average mix: a relative, market-indexed threshold.
- No measure of pre-2022 federal concrete practice was found.
- Outcome: in 2024-25 only one qualifying project had completed. It reduced concrete embodied carbon by 21% against its project baseline (31 tCO2e against the regional average) (TBS, Progress on greening procurement).
- OAG/CESD 2024 Report 2: PSPC "has not finished incorporating" the standard into its infrastructure procurement; the standard covered only ready-mix concrete.

**Verdict: partly (low), for construction.**
- A 10% cut below the average mix binds for an average buyer.
- It is achievable with common SCM or Portland-limestone cement mixes; the one reporting project beat it two-fold.
- The 2025 steel and whole-building additions had no results by the reference date.

## 7. Denmark

### 7.1 BEK 1726/2021: minimum targets for public procurement of cleaner vehicles (CVD)

**Threshold.** The order transposes CVD Annexes, with Danish targets:

| Vehicle class | 2 Aug 2021-2025 | 2026-2030 |
|---|---|---|
| Light-duty vehicles | 37.4% | 37.4% |
| Trucks N2/N3 | 10% | 15% |
| Buses M3 (only class I and A city buses) | 45% | 65% |

Half of each bus target must be zero-emission. Source: retsinformation.dk BEK nr 1726 af 26/08/2021, Bilag 3-4, s.2(2).

**Baseline (market proxies; no public-fleet baseline found).**
- Cars: BEV share of new cars was 7.1% in 2020. Electric plus plug-in hybrid was 35% in 2021 (Danmarks Statistik).
- After the rule: BEV share 36% (2023), 51.4% (2024) and 68.2% (2025) (Danmarks Statistik).
- Buses: "78%" of urban buses registered in 2019 were zero-emission (T&E using Chatrou CME data).

**Verdicts:**
- **LDV: partly (medium).** 37.4% was above the 2020 market (about 16% plug-in) but matched 2021 and was below the market from 2023. The 2026-30 target is unchanged.
- **Buses: slack (medium).** The ZE sub-target of 22.5% sits far below the 78% ZE market share of 2019.
- **Trucks: unknown.** No baseline found.

### 7.2 BEK 1193/2025: energy efficiency in the public sector (EED recast transposition, in force 11 Oct 2025)

**Threshold.**
- s.16: for contracts at or above EU thresholds, buy "kun ... produkter fra de to mest energieffektive energiklasser" (only products in the two most energy-efficient label classes), applying only "hvis der sikres tilstrækkelig konkurrence" (if sufficient competition is ensured).
- Ecodesign products must meet benchmark values; tyres must be in the highest fuel-efficiency class.
- Exemptions: defence, public safety, health crises, technical infeasibility, and tenders published before 11 Oct 2025.
- s.5: public bodies renovate 3% of building stock below label B to NZEB each year.

**Baseline.** No Danish public-purchasing baseline was found. Danish state institutions already operated under the state energy-efficiency circular with product-purchase guidance (Energistyrelsen), so the change is mainly the extension to municipalities and regions (inference).

**Verdict: partly (low), for energy, equipment, buildings_ops and vehicles (tyres).** The reasoning matches EED row 1.1 in batch 1. The rule was in force for less than three months by the reference date.

## 8. Colombia

### 8.1 Law 1964/2019 art. 8: 30% EVs in public vehicle purchases

**Threshold.**
- Within six years of entry into force (Jul 2019, so about Jul 2025), the national government, Special and Category 1 municipalities, and public transport providers must meet a "cuota mínima del treinta (30) por ciento de vehículos eléctricos" (a minimum 30% quota of electric vehicles) of "los vehículos que anualmente sean comprados o contratados para su uso" (the vehicles bought or contracted for their use each year).
- The quota applies only to segments with a commercial EV offer in Colombia (par. 1). The Contraloría monitors (par. 2).
- Mass-transit cities: from 2025, 10% of fleet additions are electric or ZE, rising to 100% by 2035 (par. 3).
- Source: Ley 1964 de 2019 art. 8 (leyonline.co).

**Baseline (market proxy).** 2019: 923 BEVs registered (Andemos via Autocosmos; Valora Analitik). Total new-vehicle sales were about 263,700 (ANDI-Fenalco, via search), so BEVs were **about 0.35%** (share computed). 2025: EVs were 7.8% of the market and 19,724 units (Fenalco-ANDI via Forbes Colombia). No public-fleet EV share was found, and no compliance report.

**Verdict: binds (medium), for vehicles.** The 30% quota is roughly 4x the 2025 market share and roughly 85x the 2019 share. There is no evidence on public-fleet compliance, and the "commercial offer" clause softens it.

### 8.2 Law 1715/2014 art. 30 as amended by Law 2294/2023 art. 237: at least 15% energy saving in public buildings

**Threshold.** Each entity carries out energy audits and then, in the year after the audit, implements strategies "que permitan un ahorro en el consumo de energía de mínimo 15% respecto del consumo del año anterior" (to save at least 15% of energy consumption relative to the previous year), with audit-defined targets thereafter, to be met by 2026 at the latest. Sources: art. 237 quoted in the UPME Res. 016/2024 annex; MinEnergía Res. 40412/2024 (audits).

**Baseline.** None found. UPME opened the first reporting cycle on 1 Oct-15 Dec 2025 (Circular 089/2025), and UPME's technical evaluation was ongoing in Feb 2026.

**Verdict: unknown (low), for buildings_ops and energy.** A 15% year-on-year cut is very likely above prior practice, but no baseline or compliance data exist.

## 9. Mexico: LAASSP (2025 law) art. 18 / 2007 decree: office paper with at least 50% recycled fibre

**Threshold.** Office paper "deberán contener un mínimo de cincuenta por ciento de fibras de material reciclado" (must contain at least 50% recycled fibre). Per the 2007 text, the alternatives are non-wood natural fibre or raw material from certified, sustainably managed forests. The requirement dates from the LAASSP amendment and decree of 5 Sep 2007, the Circular of 31 Oct 2007 and an agency deadline of 1 Mar 2008. Sources: mley.mx art. 18 (the version was not confirmed against DOF 16-04-2025); SIDOF; vLex.

**Baseline.**
- No pre-2007 federal purchasing data was found.
- Market proxy (via search, ambiguous): about 88% of Mexican paper raw material is "residuo de papel, madera y otras fibras" (paper waste, wood and other fibres). SEMARNAT tables (CANAPEL data) show virgin fibre at only about 700-750 kt/yr in 2003-2008. The by-grade split (printing and writing) was not obtained because the SEMARNAT server refused the connection.

**Verdict: unknown (low), leaning slack, for other (paper).** The alternative of certified sustainably-managed virgin fibre makes the recycled share non-binding in law, and Mexican paper production is dominated by secondary fibre. No grade-level or public-purchase baseline was found.

## 10. US: FAR subpart 23.1 (formerly 23.2) + NECPA s.553 (42 USC 8259b): ENERGY STAR / FEMP-designated products

**Threshold.**
- Agencies must procure ENERGY STAR-qualified or FEMP-designated products.
- FEMP designation covers "products in the upper 25% of their class in energy efficiency" (FEMP).
- Exceptions: life-cycle cost-ineffectiveness, or a written finding that no qualifying product meets functional needs.
- The 2025 Revolutionary FAR Overhaul (RFO) deviations kept ENERGY STAR/FEMP among the four statutory programs (see batch 1, row 2.2).

**Baseline.**
- By design about 25% of products qualify (FEMP top quartile; ENERGY STAR is similar at the time a spec is set).
- Compliance, measured by FBO solicitations over USD 25k: Alliance to Save Energy estimated 12% (2008) and 46% (2010).
- LBNL (Scodel & DeMates, Nov 2015, LBNL-1003934), 765 reviewable solicitations: "Legal Compliance Rate 49%", "Effective Compliance Rate (Direct) 39%", "(Indirect) 17%". The authors conclude "Federal compliance with EEPP is below 50%".

**Verdict: binds (medium), for equipment and energy.** The threshold sits at the market top quartile, and solicitation-level compliance stayed below 50% a decade after the statute. No later government-wide compliance metric was found.

## 11. India: GFR 2017 Rule 173(xvii) + MoF OM No. 26/6/12-PPD (2013): BEE star thresholds

**Threshold.**
- GFR 173(xvii): ministries and departments buying notified electrical appliances "shall ensure that they carry the notified threshold or higher Star Rating of Bureau of Energy Efficiency (BEE)" (GFR 2017, NITI copy).
- OM 2013 thresholds:
  - split AC: 5-star (3-star where use is under 1,000 h a year);
  - frost-free refrigerator: 4-star;
  - ceiling fan: 5-star;
  - electric water heater: 5-star.
- Source: Prayas (Energy Group) 2021.

**Baseline.**
- Market proxy: no pre-2013 star distribution was found. Later market data show 3-star ACs at 62% of 2017 sales (NRDC via Statista, via search), and only about 14% of households bought 4-star or above ACs in 2018 (CEEW via Statista, via search).
- Five-star fans "have not taken off" (Prayas 2012, via search).
- Public purchasing on GeM, 1 Jan 2018-30 Nov 2020 (RTI data, Prayas):
  - below threshold: ceiling fans about 49%, refrigerators about 75%, water heaters about 36%;
  - ACs: about 48% 5-star and 43% 3-star, the latter allowed only for limited use.

**Verdict: binds (medium), for equipment and energy.** The thresholds sit at the top of the label scale, where market shares are small. Government purchases still fell substantially short 5-7 years later.

## 12. Japan: Standards for Environmental Conservation of Government Buildings (MLIT, rev. Mar 2022; rev. Mar 2025)

**Threshold.**
- From 1 Apr 2022, new government buildings must be at least ZEB Oriented-equivalent: BEI <= 0.6 for offices, schools and factories, and <= 0.7 otherwise, excluding renewables. The previous standard was BEI <= 0.9 for buildings of 300 m2 or more (MLIT press note, 28 Mar 2022).
- CASBEE: BEE >= 1.5 for "特定事務庁舎" (specified office buildings: office-only, 2,000 m2 or more); BEE >= 1.0 for other government buildings (MLIT 官庁営繕環境報告書 (environmental report) 2025).
- Aim: average ZEB Ready across new buildings by FY2030.

**Baseline.**
- Pre-2022 government rule: BEI <= 0.9.
- Market proxy: NILIM analysis of 55,445 non-residential compliance submissions (FY2018-2021): mean BEI 0.73; "BEI 0.6 適合率は 16.2%" (16.2% met BEI <= 0.6); offices and other non-factory uses "約20%未満" (under about 20%).
- Post-rule MLIT examples (2024): BEI 0.52-0.60, and CASBEE BEE 1.4-2.3. One building rated B+ (BEE 1.4) sits below the 1.5 target, but it may fall outside the specified-office category.
- No pre-rule CASBEE distribution for government buildings was found.

**Verdict:**
- **Energy design (BEI <= 0.6): binds (medium), for buildings_ops and construction.** Under 20% of comparable new buildings met it, and the government's own prior rule was 0.9.
- **CASBEE BEE >= 1.5: unknown.**

---

## Summary of verdicts

| Rule | Groups | Verdict | Conf. | Status 2025-12-31 |
|---|---|---|---|---|
| IT CAM mandate (all covered categories) | vehicles, energy, buildings_ops, food, equipment, other | binds | medium | in force |
| IT CAM: energy services | energy, buildings_ops | binds | medium | in force |
| IT CAM: catering | food | binds | medium | in force |
| IT CAM: vehicles | vehicles | binds | medium | in force |
| IT CAM: paper/office supplies | other, equipment | binds | medium | in force |
| IT CAM: construction (CAM Edilizia) | construction | unknown | low | in force |
| IT D.Lgs. 102/2014 art. 6 | energy, equipment, buildings_ops, vehicles | partly | low | in force (EED recast overlay) |
| DE AVV Klima (CO2 price + negative list) | construction, buildings_ops, equipment, food, other | partly | low | in force (successor in draft) |
| FR Climat & Résilience art. 35 (+ Loi 2023-973 art. 29) | all | binds | medium | not yet applicable (from Aug 2026) |
| UK GBS paper | other | binds | medium | in force |
| UK GBS other categories | equipment, vehicles, food, construction | unknown | low | in force |
| CA Embodied Carbon Standard | construction | partly | low | in force (amended 2025) |
| DK CVD LDV (37.4%) | vehicles | partly | medium | in force |
| DK CVD buses (45%/65%) | vehicles | slack | medium | in force |
| DK CVD trucks (10%/15%) | vehicles | unknown | low | in force |
| DK BEK 1193/2025 | energy, equipment, buildings_ops, vehicles | partly | low | in force from 11 Oct 2025 |
| CO Law 1964/2019 art. 8 (30% EV) | vehicles | binds | medium | deadline about Jul 2025; no compliance data |
| CO Law 2294/2023 art. 237 (15% saving) | buildings_ops, energy | unknown | low | first reporting cycle late 2025 |
| MX LAASSP art. 18 (50% recycled paper) | other | unknown (lean slack) | low | in force |
| US FAR 23.1 / NECPA 8259b (ENERGY STAR/FEMP) | equipment, energy | binds | medium | in force (retained under RFO) |
| IN GFR 173(xvii) star thresholds | equipment, energy | binds | medium | in force |
| JP gov. buildings BEI <= 0.6 | buildings_ops, construction | binds | medium | in force |
| JP gov. buildings CASBEE BEE >= 1.5 | buildings_ops, construction | unknown | low | in force |

Pattern:
- Most rules in this batch **bind**: Italy CAM, France, UK paper, US, India, Colombia EVs and Japan BEI. They are set at or near the market top (top-quartile or top-label specifications) or at 100% coverage. Where compliance was measured, it stayed well below 100% years later: Italy 68-78% (at least partial), US under 50%, India GeM purchases 36-75% below threshold depending on product.
- The **slack** case is the one where the market had already moved past a fixed share: Danish buses. Danish cars became slack after 2022.
- Germany and Canada are **partly**: market-indexed or low-priced instruments (a BEHG-floor shadow price; 10% below the regional average).

## Sources (principal)
- Italy: ISTAT Ambiente urbano 2015 (pub. 2016) https://www.istat.it/it/files//2016/11/Ambiente-Urbano.pdf ; press release https://www.istat.it/comunicato-stampa/ambiente-urbano-gestione-eco-sostenibile-e-smarteness-anno-2015/ ; ISTAT 2019 report https://www.istat.it/it/files/2021/06/REPORT_AMBIENTE-URBANO_2019.pdf ; ISTAT 2023 report https://www.istat.it/wp-content/uploads/2025/07/Ambiente-urbano_Anno-2023.pdf ; Osservatorio Appalti Verdi VII Report 2024 https://lentepubblica.it/wp-content/uploads/2024/05/VII-Report-Osservatorio-Appalti-Verdi-2024_I-Numeri-del-GPP-in-Italia.pdf ; art. 57 D.Lgs. 36/2023 https://brocardi.it/nuovo-codice-appalti/dell-appalto/degli-istituti-e-delle-clausole-comuni/art57.html ; correttivo commentary https://iris.unibs.it/retrieve/handle/11379/508375/87362/Correttivo%20appalti%20Leonardi.docx ; D.Lgs. 102/2014 text https://www.bosettiegatti.eu/info/norme/statali/2014_0102.htm ; ENEA APE figures via https://www.lavoripubblici.it/news/siape-ape-dati-enea-patrimonio-edilizio-classi-energetiche-38108
- Germany: AVV Klima https://www.bundesanzeiger.de/pub/publication/ZFwnfVFYcTIZPay7BJG/content/ZFwnfVFYcTIZPay7BJG/BAnz%20AT%2022.10.2021%20B1.pdf?inline ; BT-Drs. 20/13506 https://dserver.bundestag.de/btd/20/135/2013506.pdf ; FÖS/Bertelsmann 2025 https://foes.de/publikationen/2025/2025-08_FOES_BS_CO2-Schattenpreise_in_der_oeffentlichen_Beschaffung.pdf ; Bertelsmann FocusPaper 28 https://www.bertelsmann-stiftung.de/fileadmin/files/user_upload/W_FocusPaper28_CO2_Schattenpreise.pdf ; BW evaluation https://fm.baden-wuerttemberg.de/fileadmin/redaktion/m-fm/intern/Dateien_Downloads/Haushalt_Finanzen/250623_Evaluation_CO2-Schattenpreis.pdf ; successor AVV draft https://www.lobbyregister.bundestag.de/inhalte-der-interessenvertretung/regelungsvorhabensuche/RV0016911
- France: Acteurs Publics (OECP 2022) https://acteurspublics.fr/articles/la-part-de-clauses-environnementales-dans-les-achats-progresse-differemment-selon-les-acteurs-publics ; Seban (OECP 2024) https://www.seban-associes.avocat.fr/panorama-de-la-commande-publique-les-chiffres-de-2024/ ; Banque des Territoires https://www.banquedesterritoires.fr/criteres-environnementaux-des-marches-publics-quelles-sont-les-nouvelles-obligations ; Industrie verte (CMS) https://cms.law/fr/fra/news-information/loi-industrie-verte-et-commande-publique-1-3-les-cas-d-exclusion-introduits-amenages-ou-a-venir ; DAJ https://www.economie.gouv.fr/daj/la-loi-ndeg-2023-973-du-23-octobre-2023-relative-lindustrie-verte-renforce-la-commande-publique
- UK: GBS paper IA (2010) https://assets.publishing.service.gov.uk/media/5a7db5c1ed915d2acb6edaf0/GBS_Paper_impact_assessment.pdf ; GBS paper spec https://assets.publishing.service.gov.uk/media/5a7d8b23e5274a676d532afe/GBS_spec-paper.pdf ; NAO EAC briefing 2013 https://www.nao.org.uk/wp-content/uploads/2013/03/EAC_briefing_sustainable_procurement_government.pdf ; GGC 2013-14 https://assets.publishing.service.gov.uk/media/5a801343ed915d74e622c51b/defra-greening-gov-commitment-annual-report-2013-14.pdf ; GGC 2017-18 https://assets.publishing.service.gov.uk/government/uploads/system/uploads/attachment_data/file/802388/ggc-annual-report-2017-2018.pdf ; GGC 2019-20 https://assets.publishing.service.gov.uk/government/uploads/system/uploads/attachment_data/file/1029548/Greening_Government_Commitments_Annual_Report_2019_to_2020.pdf ; GGC 2021-24 https://www.gov.uk/government/publications/greening-government-commitments-april-2021-to-march-2024-report/greening-government-commitments-april-2021-to-march-2024-report
- Canada: TBS progress page https://www.canada.ca/en/treasury-board-secretariat/services/innovation/greening-government/government-canada-progress-greening-procurement/other-procurement.html ; CPN 2025-6 https://www.canada.ca/en/treasury-board-secretariat/services/policy-notice/2025-6.html ; OAG 2024 Report 2 https://www.canada.ca/en/auditor-general/our-work/audit-reports/parl-cesd-202404-02-e.html
- Denmark: BEK 1726/2021 https://www.retsinformation.dk/eli/lta/2021/1726/pdf ; BEK 1193/2025 https://www.retsinformation.dk/eli/lta/2025/1193/pdf ; DST car releases https://www.dst.dk/nyt/31068 , https://www.dst.dk/nyt/33098 , https://www.dst.dk/nyt/51749 ; T&E 2019 e-bus https://www.transportenvironment.org/articles/denmark-luxembourg-netherlands-lead-way-emissions-free-buses
- Colombia: Ley 1964 art. 8 https://leyonline.co/laws/ley-1964-de-2019/articulo-8o-iniciativa-publica-de ; 2019 EV sales https://noticias.autocosmos.com.co/2020/01/13/colombia-lider-de-vehiculos-electricos-en-la-region ; 2025 market https://forbes.co/empresas/casi-uno-de-cada-dos-carros-nuevos-es-electrico-o-hibrido-su-participacion-llego-al-463 ; https://www.fenalco.com.co/blog/gremial-4/informe-vehiculos-electricos-e-hibridos-diciembre-2025-8593 ; UPME Res. 016/2024 annex https://docs.upme.gov.co/Normatividad/Anexo_Res016_2024.pdf ; UPME Circular 089/2025 https://docs.upme.gov.co/Normatividad/Circular_089_2025.pdf
- Mexico: LAASSP art. 18 https://mley.mx/LAASSP/articulo/18/ ; SIDOF 2009 draft standard https://sidof.segob.gob.mx/notas/5123909 ; vLex https://vlex.com.mx/vid/reciclable-fotocopiadoras-adquirido-381776894
- US: LBNL-1003934 https://www.osti.gov/servlets/purl/1378568 ; FEMP requirements https://www.energy.gov/femp/understanding-federal-purchasing-requirements-energy-using-products
- India: GFR 2017 https://www.niti.gov.in/sites/default/files/2021-08/GFR2017_06082021.pdf ; Prayas 2021 https://energy.prayaspune.org/power-perspectives/public-procurement-of-energy-efficient-appliances-can-be-improved ; NRDC/Statista AC star shares https://statista.com/statistics/1018482/india-sales-share-of-acs-by-star-rating (via search)
- Japan: MLIT press note 2022 https://www.mlit.go.jp/gobuild/content/001472448.pdf ; MLIT environmental report 2025 https://www.mlit.go.jp/gobuild/content/001899017.pdf ; NILIM BEI analysis https://www.nilim.go.jp/lab/bcg/siryou/tnn/tnn1254pdf/ks1254_08.pdf
