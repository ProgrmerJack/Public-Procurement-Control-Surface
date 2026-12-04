# Ex-ante compliance baselines for European and Asian green public procurement requirements (slack atlas, EU/Asia cells)

Coding rule (fixed, from the brief): slack = share of buyers/facilities/products/market already meeting the requirement in the 1–2 years BEFORE it applied (ex-ante only). Class: slack if ≥2/3 compliant; binding if ≤1/3; intermediate otherwise; "binding on a label" if compliance is met by an attribute that does not fix the environmental outcome. Tags: [read] = I opened the primary document and saw the number; [snippet] = seen only in a search-result summary; [chart-read] = read off a figure in an opened document (±2 pp).
Downloads, extracted text and one calculation script/output are in /home/user/zdata/slack/eu_asia/ (e.g. `cvd_ldv_truck_2019_2020_vs_targets.txt`, `topten_whitegoods_2015.pdf`, `jp_guideline.pdf`, `no_dfo_arsrapport2025.pdf`).
Already coded and not repeated here: France EGalim, EU CVD zero-emission buses, Norway ferries, Lithuania GPP mandate.

## Q0. Atlas summary: which new cells have a solid ex-ante number, and how do they code?

### Takeaway
I found 10 new non-US cell families with usable ex-ante numbers: 5 EED Annex III product groups, 2 CVD vehicle classes, Norway's 30% rule, Japan's Green Purchasing Act (12 items), and EPBD nZEB (a weaker cell). Every one codes as **binding** or, at most, **intermediate**. None codes as slack. Many of these rules write in a slack valve instead: an escape clause tied to "sufficient competition", supply or cost, an alternative way to comply, or a criterion set by reference to current market share. On top of that, several measure the market rather than public buyers. UK PPN 06/21 is "binding on a label" by design, but I found no ex-ante supplier-basis number. China, Korea, Italy CAM, EU Energy Star, Germany AVV Klima, the Dutch CO2 Ladder and Denmark/Sweden have no ex-ante share I could verify; the reasons are given below.

### Cited Findings
| # | Requirement (effective) | Unit | Ex-ante number | Basis | Class |
|---|---|---|---|---|---|
| 1 | EED 2012/27 Art 6 + Annex III(a): central govt buys only highest energy class "possible" – household refrigerators (top class A+++) (transposition 5 Jun 2014) | % of EU-21 unit sales | 2% (2012), 4% (2013) | market-wide (GfK) | binding |
| 2 | same – washing machines (A+++) | % unit sales | 20% (2012), 31% (2013) | market-wide | binding (borderline; 31% < 33.3%) |
| 3 | same – dishwashers (A+++) | % unit sales | 3% (2012; also Jan–Feb 2013) | market-wide | binding |
| 4 | same – tumble driers (A+++) | % unit sales | ≈0% visible (2013); 2% (2014) | market-wide | binding |
| 5 | EED Annex III(d): tyres, highest fuel-efficiency class (A) | % tyres sold/made available | ~1% (2017, the earliest primary figure I read); "<1%" for classes A and B in 2013–2015 [snippet] | market-wide | binding |
| 6 | CVD 2019/1161 Annex Table 3: clean light-duty vehicles (≤50 gCO2/km and ≤80% of RDE limits) 17.6–38.5% of procurements, from 2 Aug 2021 | countries whose market already reaches their target | 0 of 24 countries (2020 electrically chargeable van share, best: SE 6.4% vs 38.5%); EU 1.3% (2019), 2.0% (2020) | market-wide vans (proxy) | binding |
| 7 | CVD Annex Table 4: clean trucks N2/N3, 6–10% (2021–25) | same | 0 of 22 countries (2020 electrically chargeable + alternative-fuel share, best: LV 4.9% vs 8%, IT 5.3% vs 10%) | market-wide (proxy) | binding |
| 7b | CVD, public-buyer basis (Commission IA) | % of public purchases that were clean | vans 0.4%, rigid trucks 0.07%, cars 4.7%, buses 1.7% (avg 2009–2015) | public buyers (TED) | binding (older window) |
| 8 | Norway FOA §7-9: environment weighted ≥30% (main rule) or environmental requirements in specs (alternative), from 1 Jan 2024 | % of procurements (tender documents) | Q2 2023: ~7% at ≥30% weighting; ~57% via either route; ~35% with no environmental consideration | public buyers | main rule binding; either route intermediate |
| 9 | Japan Green Purchasing Act (procurement from FY2001): designated items must meet "judgment criteria" | % of national market (shipments) meeting criteria | FY2000: copy paper 11.6%; low-pollution vehicles 0.9%; 10 stationery/lighting items 2–58% (only binders ~58% and fluorescent lamps ~37% are above 1/3) | market-wide | 10 of 12 items binding, 2 intermediate |
| 10 | EPBD 2010/31 Art 9(1)(b): new public buildings nZEB after 31 Dec 2018 | % of new floor area at the national nZEB level | ≈1/3 of new floor area across 17 ZEBRA2020 countries in 2014; France ~100% (its nZEB = existing code); Italy 16% (residential); "most other" countries <10% | market-wide, all owners, 2014 (outside the 1–2 yr window) | intermediate in aggregate; slack in FR, binding elsewhere |
| 11 | UK PPN 06/21 Carbon Reduction Plan + net zero 2050 commitment (procurements advertised on/after 30 Sep 2021, >£5m p.a.) | supplier share | no supplier-basis ex-ante number; FTSE 100 proxy 66% "committed" (2021, published Oct 2021, i.e. after the date) | proxy only | binding on a label (commitment + disclosure, no outcome fixed) |

Sources for each row are given in the sections below.

### Inferences
- In this EU/Asia set the hard numbers point toward binding, not slack. That is the opposite of the US Buy Clean cells (e.g. California 62/78 facility-cells compliant, per the project's directions note). The difference matters for the atlas: it shows the atlas is not a foregone conclusion.
- Binding-on-paper does not equal binding-in-force. EED Annex III makes the top-class duty subject to "cost-effectiveness, economical feasibility, wider sustainability, technical suitability, sufficient competition". Norway allows a specification-requirement route that ~57% of tenders already met ex-ante. Japan sets criteria "considering market share at time of setting" with "multiple suppliers nationwide". EPBD lets each Member State define nZEB (France defined it equal to its current code). The atlas should record both a "headline" class and an "effective" class when an escape route exists.
- Several cells (EED, CVD, Japan, EPBD) are market-wide, not public-buyer, baselines. Where public buyers are typically greener than the market (e.g. CVD buses), market-wide numbers understate slack. Where the rule binds only central government (EED, Japan national bodies), denominators differ from market data.

### Gaps
- Public-buyer (rather than market-wide) ex-ante shares exist only for CVD (2009–2015, via the Commission IA) and Norway. None of the others has public-buyer ex-ante data I could find.
- An independent second coder is still needed for the chart-read values (Japan Fig. 1-3; Topten/GfK charts; DFØ figure).

## Q1. EU Energy Efficiency Directive 2012/27/EU Art. 6 + Annex III: top-label-class market share in 2012–2013

### Takeaway
In 2012–2013 the then-top label class held 2–4% of EU unit sales for refrigerators, ~3% for dishwashers, ~0% for tumble driers, ~1% for tyres (class A, measured 2017) and 20–31% for washing machines. All five code binding on a market-wide basis. The Directive itself qualifies the duty by competition and cost-effectiveness, which in practice turns "highest class" into "highest class with enough supply".

### Cited Findings
- **Rule text and escape clauses [read]:** Annex III(a) says purchase only products with "the highest energy efficiency class possible in the light of the need to ensure sufficient competition". Annex III(c) covers office equipment: "energy efficiency requirements not less demanding than those listed in Annex C" of Decision 2006/1005/EC. Annex III(d) covers tyres: "the highest fuel energy efficiency class", with wet-grip/noise exceptions "justified by safety or public health reasons". The whole Annex applies "insofar as this is consistent with cost-effectiveness, economical feasibility, wider sustainability, technical suitability, as well as sufficient competition". — [legislation.gov.uk, Directive 2012/27/EU Annex III](https://www.legislation.gov.uk/eudr/2012/27/annex/III)
- **Enforcement design [snippet]:** UK guidance (PPN 07/14) describes the duty as qualified: buyers need only buy to Annex III standards "where this is cost effective". It also says Article 6 sets a minimum standard, not a maximum. — [Cabinet Office PPN 07/14](https://assets.publishing.service.gov.uk/media/5a7d749d40f0b64fe6c23d1f/PPN_07-14_implementing_article_6_of_the_energy_efficiency_directive.pdf). There are no EU-level penalties for buyers; enforcement is through transposition and infringement.
- **Refrigerators [read, chart labels]:** EU-21 GfK sales by class show A+++ at 1% (2011), 2% (2012), 4% (2013) and 4% (2014); A++ was 13% (2012) and 17% (2013). GfK covers "around 90% of the white goods markets". Source: Topten/ADEME, *Energy efficiency of White Goods in Europe: monitoring the market with sales data* (June 2015), Figure 1 p.9 and Table 1 (data description). — [Topten 2015](https://storage.topten.eu/source/files/WhiteGoods_in_Europe_June15.pdf)
- **Refrigerators, corroboration [read]:** "According to GFK data in 2012, 2% of the products are sold in this highest A+++ energy class. CECED data showed that 1% of the models are offered in this label class". Jan–Feb 2013 data show "A+++ being 3% to 4% of sales of cooling and freezing appliances respectively" (VHK *Omnibus Review Study*, 12 Mar 2014, pp. ~31 and 82 of the PDF). — [VHK Omnibus 2014](https://www.energimyndigheten.se/4a9a30/globalassets/energieffektivisering_/jag-ar-saljare-eller-tillverkare/dokument/omnibus-study---final-report---12-03-2014.pdf)
- **Washing machines [read, chart labels]:** A+++ held 14% (2011), 20% (2012), 31% (2013) and 43% (2014) of EU-21 GfK sales (Topten 2015, Figure 19 p.22). Text: "already 14% of the sales were in the new top class A+++ in 2011 … In 2014, 43% of the sales across the EU were in the top class A+++". — [Topten 2015](https://storage.topten.eu/source/files/WhiteGoods_in_Europe_June15.pdf). The Commission's label IA cites the same 43%/2014 figure (footnote 34, p.19). It also says that in "January and February 2013 44% of sales were of class A+++ or A++" (footnote 61, p.25). — [SWD(2015) 139 final, parlament.gv.at copy](https://www.parlament.gv.at/dokument/XXV/EU/72989/imfname_10565708.pdf) [read]
- **Dishwashers [read]:** "According to GFK data in 2012 3% of the products are sold in this energy class. CECED data showed that 6% of the models are offered in this label class" (VHK Omnibus, PDF p.31). Feb 2013 GfK data show A+ and higher at "over 61% in January/February 2013 of which 3% are in the top class (A+++)" (PDF p.21). — [VHK Omnibus 2014](https://www.energimyndigheten.se/4a9a30/globalassets/energieffektivisering_/jag-ar-saljare-eller-tillverkare/dokument/omnibus-study---final-report---12-03-2014.pdf). **Conflict [snippet]:** a JRC 2017 follow-up study states that "around 10% of the dishwashers sold … were classified A+++ in 2013". — [JRC108584 explanatory notes](https://publications.jrc.ec.europa.eu/repository/bitstream/JRC108584/jrc108584_dish_explanatory-notes_20171120.pdf). Both figures code binding.
- **Tumble driers [read, chart]:** EU-21 GfK sales show A+++ not visibly populated in 2013 (the new label began in 2013), 2% in 2014 and 4% in 2015. Heat-pump driers (classes A–A+++) were 47% of 2015 sales. Source: Topten/ADEME *Energy efficiency of White Goods in Europe* (Dec 2016), Figure 47 p.48. — [Topten 2016](https://storage.topten.eu/source/files/Market-Monitoring-2016-EN-Topten.eu.pdf)
- **Tyres [read]:** "the top classes were already populated in 2017. This was only at the level of 1% of the tyres made available on the market for the rolling resistance, but up to 26% for the wet grip and up to 18% for noise (of C1 tyres)" (p.9). Also: "the market share of tyres with the best fuel efficiency class A is still low (less than 1% of the tyres sold)" (p.16). Source: SWD(2018) 189 final, Part 1/3. — [Publications Office cellar copy](https://publications.europa.eu/resource/cellar/bdd88462-59bb-11e8-ab41-01aa75ed71a1.0001.02/DOC_1). For 2013–2015, COM(2017) 658 says "for the best energy efficiency classes (A and B), market penetration is still very low (<1 % for all tyre types)" [snippet]. — [COM(2017) 658](https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:52017DC0658)
- **The Commission on top-class saturation [read]:** "Most products are now in the top classes of the energy label" (SWD(2015) 139, p.4). Here "top classes" means A+ to A+++ together, not the single top class that Annex III targets. — [SWD(2015) 139](https://www.parlament.gv.at/dokument/XXV/EU/72989/imfname_10565708.pdf)

### Inferences
- Coding unit: the requirement's own unit is product class, so the slack metric is the % of units sold in the top class. On 2012–2013 averages: fridges ~3%, dishwashers ~3%, driers ~0%, tyres ≤1% and washing machines ~26%. All are ≤1/3, so all are binding.
- The "highest class *possible* in the light of sufficient competition" clause makes the effective standard depend on supply. For fridges and dishwashers a procurer could plausibly defend A++ (13–17% of fridge sales) or A+ on competition and cost grounds. The effective class is therefore likely to be intermediate or slack, but I found no data on what central buyers actually bought.
- Model shares (CECED: fridges 1% A+++, dishwashers 6%) are close to sales shares. Using models or sales does not change the class.

### Gaps
- No public-buyer data on what central governments bought by label class in 2012–2014.
- No EU-level TV, oven, air-conditioner or lamp top-class shares were opened; these are candidate extra cells. The CLASP 2014 TV review is a lead.
- The 2013 drier A+++ value is ≈0 read off a chart and is not labelled numerically.

## Q2. EU Energy Star Regulation 106/2008 (central government office equipment at least as efficient as Energy Star; until 2018)

### Takeaway
I found no verifiable ex-ante (2006–2007) EU share of office equipment meeting Energy Star. What exists is the design rule (specifications are set so that ~25% of models qualify at revision) and post-period penetration (~55% of imaging models by mid-2010; 60–80% plateau [snippet]). This cell stays unresolved.

### Cited Findings
- **Design rule [read]:** In 2012 the European Commission commented on challenging levels "reflecting the 25 % qualification principle". It also reported: "The EU ENERGY STAR report for 1H 2010 (most recent report) showed that the non-sales weighted penetration rate in EU was about 55 % by mid 2010" (imaging equipment). — [EC comments on ENERGY STAR Imaging Equipment Draft 1, 5 Mar 2012](https://www.energystar.gov/sites/default/files/European_Commission_Draft_1_Comments.pdf)
- **Evaluation roadmap [read]:** it refers to "relabeling every 2-4 years (to rescale a compliance ratio swiftly growing from 25% to almost general compliance)". The EU database can be used by procurers "to verify the declarations of tenders in public procurements, as foreseen by article 6 of Regulation 106/2008 and by Annex III(c) of Directive 2012/27/EU". It also says "Periodic Energy Star market penetration reports are prepared by a contractor … The reports have never been published", and "at EU-level the obligation [to declare sales] is not enforced". — [Commission evaluation roadmap 2016](https://ec.europa.eu/smart-regulation/roadmaps/docs/2016_ener_009_energy_star_evaluation_en.pdf)
- **COM(2011) 337 [snippet]:** penetration was high for monitors and imaging equipment and levelled off after reaching 60–80% of the market. Testing of non-labelled products found 80% of monitors and 40% of printers also met the criteria. (I could not open EUR-Lex or the senato.it mirror, which returned 403.) — [COM(2011) 337 on EUR-Lex](https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=CELEX:52011DC0337)

### Inferences
- If specifications are set at ~25% qualification and drift toward "almost general compliance" within 2–4 years, the procurement rule is binding at each spec revision and becomes slack before the next one. The ex-ante class depends on spec vintage. This is a "moving-standard" cell; the 2006–2007 value cannot be coded without the unpublished contractor reports.

### Gaps
- No 2006–2007 EU penetration numbers. The 2015 "Energy Star Programme impact assessment and market penetration survey" (contract ENER/C3/2010-410) and the IDC 2010 report were not found online.

## Q3. EU Clean Vehicles Directive 2019/1161: light-duty and truck targets (Annex Tables 3–4)

### Takeaway
No Member State's 2019–2020 market reached its CVD light-duty or truck target. The best van market (Sweden, 6.4% electrically chargeable in 2020) was at 17% of its 38.5% target. The best truck markets (Latvia, Italy, Sweden, Poland) were at 50–62% of target. On the Commission's own public-buyer data (2009–2015), clean vans were 0.4% and clean rigid trucks 0.07% of public purchases. Both cells code binding.

### Cited Findings
- **Targets [read]:** clean light-duty targets for 2 Aug 2021–2030 range from 38.5% (LU, SE, FI, DE, NL, AT, BE, IT, IE, MT) through DK/FR 37.4%, ES 36.3%, CY 31.9%, PT/CZ 29.7%, EL 25.3%, EE/HU 23.1%, SI/SK/PL/LV 22% and LT 20.9%, down to HR/RO 18.7% and BG 17.6%. Truck targets for 2021–25 range from 10% (most of EU-15) to 6% (HR, RO); 2026–30 targets are 7–15%. A clean light-duty vehicle until 2025 means CO2 ≤50 g/km and RDE pollutants ≤80% of limits. — [legislation.gov.uk, Directive (EU) 2019/1161 Annex](https://www.legislation.gov.uk/eudr/2019/1161/annex)
- **Vans by fuel, by country [read]:** ACEA, *New vans by fuel type, full-year 2020*, market-share table p.4 and units table p.3. EU electrically chargeable vans were 1.3% (2019) and 2.0% (2020). Country 2020 shares included SE 6.4%, IE 3.4%, DE 3.3%, NL 2.8%, FR 2.3% and DK 2.0%; most CEE countries were below 1%. — [ACEA vans 2020 PDF](https://www.acea.auto/files/ACEA_vans_by_fuel_type_full-year_2020.pdf); [ACEA press release, 19 Mar 2021](https://www.acea.auto/fuel-cv/fuel-types-of-new-vans-diesel-92-4-electric-2-0-hybrids-0-9-market-share-in-2020/)
- **My calculation [read data; script and output in /home/user/zdata/slack/eu_asia/cvd_ldv_truck_2019_2020_vs_targets.txt]:**
  - Vans: 0 of 24 reporting EU countries had a 2020 (or 2019) electrically chargeable share at or above their target. The highest ratio to target was SE at 0.17 (2.6% in 2019 and 6.4% in 2020, against 38.5%). All 24 are at ≤1/3 of target. BG, LT and MT had no data.
  - Trucks, counting electrically chargeable plus alternative-fuel registrations (natural gas, LPG, biofuels, ethanol): 0 of 22 countries were at target. Highest 2020 ratios: LV 0.62 (4.9% vs 8%), IT 0.53 (5.3% vs 10%; 6.25% in 2019), PL 0.51 (3.6% vs 7%), SE 0.50 (5.0% vs 10%). 15 of 22 countries are at ≤1/3 of target. AT, LU, BG, LT and MT had no data.
- **Trucks by fuel [read]:** in 2020 the EU share was 0.4% electrically chargeable and 2.9% alternative fuels ("99% of which run on natural gas"); alternative fuels were 2.1% in 2019. — [ACEA trucks 2020 PDF](https://www.acea.auto/files/ACEA_trucks_by_fuel_type_full-year-2020.pdf)
- **Public-buyer basis [read]:** "For the time period of 2009-2015, an approximate average of 4.7% … of all new public passenger vehicles purchases, of 0.4% (or 0,02k vehicles) of all new vans purchases, of 0.07% (or 0,006k vehicles) of all rigid trucks purchases and of 1.7% … of all new buses represented battery-electric, fuel-cell electric, plug-in hybrid or natural gas vehicles". Source: SWD(2017) 366 Part 1/4, Table 2.1 p.10, based on Ricardo (2017) and TED. The Commission calls this "a conservative estimate", and Table 2.4 p.17 shows how much of public vehicle purchasing falls in CVD scope. — [Publications Office copy of SWD(2017) 366](https://publications.europa.eu/resource/cellar/fd4de3bc-c55d-11e7-9b01-01aa75ed71a1.0001.02/DOC_2)
- **Survey [read]:** among 156 contracting authorities, "87% … procured conventionally fuelled vehicles … Only 4% noted to have bought battery-electric, hybrid or natural gas vehicles" (same IA, p.10).
- **Enforcement design [read]:** targets are Member-State aggregates over each reference period ("at Member State level", Annex table titles). Buses must meet half the target with zero-emission vehicles. — [legislation.gov.uk Annex](https://www.legislation.gov.uk/eudr/2019/1161/annex)

### Inferences
- Coding: unit = share of procured vehicles. Ex-ante slack metric = share of Member States whose pre-2021 share was already ≥ target. That is 0/24 for light-duty and 0/22 for trucks, so both are binding. This matches the already-coded bus ZE cell (1/27).
- Caveat for trucks: under the CVD, trucks running exclusively on liquid biofuels/HVO or synthetic fuels count as clean, but registrations record them as diesel. Market-wide truck shares understate compliance in countries with high HVO use, such as Sweden and Finland. A bound: even crediting all natural-gas trucks, no country reaches target.
- Caveat for light-duty: Table 3 covers M1 cars as well as N1 vans. Car electrically chargeable shares in leading markets were much higher than van shares in 2020. I did not open a per-country car table, so the light-duty cell is coded on vans plus the public-buyer IA figures.

### Gaps
- Per-country 2019–2020 electrically chargeable car shares (ACEA/EAFO) were not opened. Public-sector-only registrations by country are not published.
- The recital explaining how targets were set (GDP per capita and population) was not opened; legislation.gov.uk serves the Annex only.

## Q4. EPBD 2010/31/EU Art. 9 (new public buildings nZEB after 31 Dec 2018)

### Takeaway
No public-building-specific ex-ante share exists. The closest is ZEBRA2020's 2014 market tracker: nZEB was about one-third of newly built floor area across 17 countries, driven by France, where nZEB was defined equal to the existing code. Most other countries were below 10%. The cell is intermediate in aggregate and polarised by country: slack where nZEB is defined as the current code (FR), binding elsewhere. The year is 2014, outside the 1–2 year window.

### Cited Findings
- **Rule [read]:** Art 9(1)(b): "after 31 December 2018, new buildings occupied and owned by public authorities are nearly zero-energy buildings". Art 9(3)(a): each Member State sets "the Member State's detailed application in practice of the definition of nearly zero-energy buildings … including a numerical indicator of primary energy use expressed in kWh/m2 per year". Art 9(6) waiver: Member States may decide not to apply (a) and (b) "in specific and justifiable cases where the cost-benefit analysis over the economic lifecycle of the building in question is negative". — [legislation.gov.uk, Directive 2010/31/EU Art 9](https://www.legislation.gov.uk/eudr/2010/31/article/9)
- **Market data [read]:** "nZEB had a share of 1/3 on the reported new constructed ZEBRA floor area in 2014. The result is very much affected by the figures for France. In France, nZEB became standard in 2013. France makes up for about 28 % of the ZEBRA floor area reported for 2014. The nZEB share in most of the other ZEBRA countries is below 10 %" (p.21). Also: "In France, the nZEB definition matches the actual thermal regulation i.e. the primary energy performance of residential buildings must be below 50kWh/m2/year. As a consequence, all new buildings are already nZEB (since 2013) … in Italy, the share of nZEB corresponds to 16% of the total residential construction in 2014" (p.10). ZEBRA2020 covers AT, BE, CZ, DK, ES, FR, DE, IT, LT, LU, NL, NO, PL, RO, SK, SE and UK. — [BPIE/ZEBRA2020, *Nearly Zero-Energy Building Strategy 2020*, Dec 2016](https://bpie.eu/wp-content/uploads/2016/12/ZEBRA2020_Strategies-for-nZEB_07_LQ-double-pages.pdf)

### Inferences
- Because each Member State sets its own nZEB level (Art 9(3)(a)), the rule's stringency is relative to national practice by construction. France's choice made the requirement slack on day one. This is a clean example of a "standard set relative to existing practice", and it should be coded per country, not EU-wide.

### Gaps
- No 2017–2018 share of new *public* buildings at nZEB level by country. National EPC databases and later ZEBRA2020 tracker years (2015–2016) were not reached.

## Q5. Italy CAM (Criteri Ambientali Minimi; mandatory since 2016)

### Takeaway
I found no product group with a verifiable pre-2016 share of buyers or market meeting the CAM. The Osservatorio Appalti Verdi was set up only in 2018, so its CAM-adoption surveys are all ex-post. The cell stays open.

### Cited Findings
- **Monitoring is ex-post [snippet]:** the Osservatorio Appalti Verdi (Legambiente/Fondazione Ecosistemi) was "istituito nel 2018". Its municipal surveys report CAM adoption, e.g. 24.4% of 1,048 comuni for paper (year unclear) and 57% of 531 comuni applying GPP. — [Rapporto 2019](https://www.forumcompraverde.it/wp-content/uploads/2021/01/Rapporto-I-numeri-del-GPP-in-Italia-2019.pdf); [Rapporto 2021](https://www.legambiente.it/wp-content/uploads/2021/10/Osservatorio-Appalti-Verdi_dossier2021.pdf)
- **Canteens [snippet]:** Biobank counted 1,249 canteens serving organic food daily in 2014 (up from 872 in 2010). There is no denominator and no test against the CAM's ≥40% organic threshold. — [mark-up.it](http://www.mark-up.it/biologico-in-ascesa-nelle-mense-scolastiche-italiane/)
- **Pre-mandate policy target [snippet]:** a 2008 decree (PAN GPP) set a goal of at least 50% green procurement by 2014. — [PAN GPP](https://www.borsarifiuti.com/documenti/GPP/PAN_GPP_definitivo.pdf)

### Inferences
- The most promising route to an Italy CAM ex-ante cell is the project's own Italian tender data (pre-2016 tenders flagged as CAM-compliant by category), rather than published reports.

### Gaps
- Organic share in school canteens (≥40% threshold) in 2014–2015; recycled/certified paper share in PA purchases; LED share in public-lighting tenders. None was found.

## Q6. Norway 30% environmental weighting (2024), Germany AVV Klima (2022), Netherlands CO2 Performance Ladder, Denmark/Sweden

### Takeaway
Norway has a solid public-buyer ex-ante number from DFØ's AI text analysis of tender documents. In Q2 2023, ~7% of procurements weighted the environment at ≥30%, so the main rule is binding. About 57% already satisfied the main rule or the specification-requirement alternative, so the rule is intermediate once the alternative route is counted. Germany, the Netherlands and Denmark/Sweden have no ex-ante compliance statistics that I could find.

### Cited Findings
- **Norway [read]:** "Andelen anskaffelser hvor klima og miljø vektes med 30 prosent eller mer, som er hovedregelen i forskriften, har økt markant i perioden fra 2023 til 2025. Mens dette tidligere utgjorde en liten andel av anskaffelsene, følger nå litt under 40 prosent". ("The share of procurements weighting climate and environment at 30 percent or more, which is the main rule in the regulation, rose markedly from 2023 to 2025. While this used to be a small share of procurements, just under 40 percent now follow it.") Use of environmental requirements in specifications was "fra rundt 56 prosent av anskaffelsene i 2023 til rundt 77 prosent i 2025" ("from around 56 percent of procurements in 2023 to around 77 percent in 2025"). Procurements with no environmental consideration fell "fra i underkant av 35 prosent i 2023 til rundt 20 prosent" ("from just under 35 percent in 2023 to around 20 percent"). The method is AI-based text analysis of konkurransegrunnlag (tender documents). Source: DFØ *Årsrapport 2025*, section 3.2.2, pp.12–13. The figure on p.13 (PDF p.14) shows quarterly lines [chart-read]: Q2 2023 "30% miljøvekting §7-9(2)" ≈7%, "Miljøkrav §7-9(4)" ≈56%, "30% miljøvekting eller -krav" ≈57%, "Uten miljøhensyn" ≈34%; Q1 2024 ≈36%, 69%, 75% and 17%. — [DFØ årsrapport 2025](https://www.dfo.no/sites/default/files/2026-04/dfos-arsrapport-2025-uu.pdf)
- **Norway, corroboration [snippet]:** an FOA article (Apr 2026) cites DFØ data showing the share weighted ≥30% went from about 6% in 2023 to about 30% in 2024. The rule took effect 1 Jan 2024, with exceptions in §7-9 fourth and fifth paragraphs. — [FOA 2026](https://foa.no/innsikt/2026-04-19-ambisiose-miljokrav-til-hvilken-pris/); [DFØ veileder §3](https://www.anskaffelser.no/maler-veiledere-eksempler-og-andre-verktoy/veiledere/veileder-til-regler-om-klima-og-miljohensyn-i-offentlige-anskaffelser/3-anskaffelsesforskriften-reglene-som-gjelder)
- **Germany AVV Klima [snippet]:** in force 1 Jan 2022 and replaced the AVV EnEff; a review of its contribution to a climate-neutral federal administration by 2030 is planned. I found no pre-2022 compliance statistic. — [vergabeblog 2022](https://vergabeblog.de/2022-01-27/bund-forciert-klimafreundliche-beschaffung-avv-klima-in-kraft/)
- **Netherlands CO2 Ladder [snippet]:** it is an award advantage, not a pass/fail rule. Under v4.0, Rijkswaterstaat gives a notional bid discount of 2/4/6% for levels 1/2/3 from 1 Jul 2026. I found no 2009–2010 share of certified bidders. — [infrasite 2026](https://www.infrasite.nl/duurzaamheid/2026/03/18/rijkswaterstaat-scherpt-co2-prestatieladder-aan-zelfde-spel-hogere-lat/)
- **Denmark [snippet]:** the Oct 2020 strategy makes eco-labels mandatory for some product groups and sets mandatory standards for state canteens. I found no baseline share. — [OES strategy](https://oes.dk/indkoeb/strategy-for-green-public-procurement/)

### Inferences
- Norway is a strong atlas cell because the denominator is public tenders and the window is right (2023 vs a 2024 rule). It also shows how an alternative compliance route turns a binding headline (7%) into an intermediate effective constraint (57%). After the rule, the "no environmental consideration" share halved while the ≥30% weighting share rose ~30 pp, so the rule moved practice.
- A ladder-style award bonus has no compliance threshold, so "share compliant" is undefined. Code the Dutch CO2 Ladder as not codable under this rule, or define compliance as "bidder holds level ≥3".

### Gaps
- Exact DFØ series values (the chart was read by eye); the DFØ effect study on the 30% rule may hold the tables.
- Germany, the Netherlands, Denmark and Sweden: no ex-ante shares; Swedish-language searches were not run.

## Q7. UK Government Buying Standards and PPN 06/21 Carbon Reduction Plans

### Takeaway
PPN 06/21 is a pass/fail selection criterion that is met by publishing a self-prepared, director-approved Carbon Reduction Plan with a net-zero-by-2050 commitment. It codes as **binding on a label**: compliance does not fix an environmental outcome. I found no ex-ante share of central-government suppliers holding a CRP or net zero commitment before Sept 2021; the only proxy is FTSE 100 data, and that is post-dated.

### Cited Findings
- **Rule [read]:** it applies to "all Central Government Departments, their Executive Agencies and Non Departmental Public Bodies", for contracts "above £5 million per annum … save where it would not be related and proportionate to the contract". It applies "to relevant procurements advertised on or after 30 September 2021". It is "a selection criterion, a requirement for bidding suppliers to provide a Carbon Reduction Plan … confirming the supplier's commitment to achieving Net Zero by 2050", including Scope 1 and 2 and "a defined subset of Scope 3 emissions". A parent-company CRP is allowed temporarily. The CRP is to be "approved by a director (or equivalent senior leadership)". — [PPN 06/21 (Jan 2022 version)](https://assets.publishing.service.gov.uk/media/62066d5ae90e077f7dec749e/PPN-0621-Taking-account-of-Carbon-Reduction-Plans-Jan22__1_.pdf); [GOV.UK landing page](https://www.gov.uk/government/publications/procurement-policy-note-0621-taking-account-of-carbon-reduction-plans-in-the-procurement-of-major-government-contracts)
- **Proxy, FTSE 100 [read]:** EcoAct (25 Oct 2021) reports the FTSE 100 as "66% committed" to net zero. It gives no 2020 FTSE value on the page; a search snippet claims 45% in 2020, which is unverified. — [EcoAct 2021](https://eco-act.com/blog/climate-reporting-and-performance-research-released/)
- **Other proxies [snippet]:** Arabesque (Oct 2021): 45 FTSE 100 firms had no net zero target (≈55% had one). WWF (Oct 2021): three quarters of the FTSE 100 had committed to net zero. — [WWF scorecard](https://www.wwf.org.uk/sites/default/files/2021-10/Net_zero_scorecard_report_0.pdf)

### Inferences
- Under the fixed rule the class is "binding on a label" whatever the share. A supplier can comply by writing a commitment and a footprint, and anyone can draft a CRP at near-zero cost. If a number is wanted, the FTSE 100 proxy (~55–66% in late 2021, ~45% in 2020 [unverified]) puts the label-compliance share at intermediate.

### Gaps
- There is no Cabinet Office count of in-scope suppliers with CRPs before Sept 2021. A FOI request or a sample of the Strategic Suppliers list (via archived websites dated before Sept 2021) could produce one.
- GBS: no ex-ante product-penetration data were searched in depth.

## Q8. Japan Green Purchasing Act (2000 law; procurement from FY2001)

### Takeaway
Before the law (FY2000), products meeting the designated-item criteria held 0.9% to ~58% of national shipments across the 12 items with published data. Ten of 12 items were ≤1/3 (binding) and two were intermediate. Japan also states its design rule explicitly: criteria require multiple suppliers nationwide and are set "considering the market share of compliant products at the time of setting". This is a supply-availability rule that keeps the standard near, not far above, the market.

### Cited Findings
- **Market shares before and after [read, chart-read ±2 pp]:** MOE Fig. 1-3 ("グリーン購入法施行前後の特定調達品目の市場占有率", "market share of designated procurement items before and after the Green Purchasing Act") plots FY2000 (平成12年度) against FY2017 (平成29年度) market share:
  - staplers ≈16% → 88%
  - plastic binders ≈58% → 81%
  - fluorescent lamps ≈37% → 72%
  - Hf fluorescent fixtures ≈22% → 58%
  - plastic files ≈29% → 51%
  - mechanical-pencil leads ≈5% → 43%
  - ballpoint pens ≈13% → 26%
  - mechanical pencils ≈16% → 24%
  - marking pens ≈16% → 23%
  - rulers ≈2% → 18%

  Source: MOE, *グリーン購入法の更なる推進に向けたガイドライン* (Guidelines for further promotion of the Green Purchasing Act), v1.4, Mar 2019, p.5. — [env.go.jp guideline](https://www.env.go.jp/policy/hozen/green/g-law/archive/pre/guideline.pdf)
- **Copy paper and vehicles [read; secondary, citing MOE surveys]:** "In 2000, 11.6 percent of shipments of copy paper in Japan consisted of designated procurement goods. In 2001, the percentage increased to 23.6 percent" (JFS Newsletter 8, Apr 2003). Copy paper reached 33.5% in FY2004. Low-pollution vehicles rose "from 0.9 to 67.6" percent of new registrations between 2H FY2000 and 2H FY2004. Ballpoint pens went 13 → 43.4% and Hf fixtures 22.4 → 54.2%; the years for these two are unstated (JFS, Jun 2007). — [JFS 2003](https://www.japanfs.org/sp/en/news/archives/news_id027760.html); [JFS 2007](https://www.japanfs.org/en/news/archives/news_id027830.html)
- **Design rule tied to supply [read]:** the guideline (p.~6) says "原則として国等の機関による特定調達物品等の調達量が確保できること、及び全国において複数の供給可能な事業者が存在することが判断の基準の設定に当たって考慮されるべき要件の一つとなる" ("in principle, being able to secure the procurement volume for state bodies, and the existence of multiple suppliers nationwide, are requirements to be considered in setting the criteria"). It continues: "判断の基準の設定時点においては、当該基準を満たす物品等の市場占有状況等を勘案して相応のレベルに設定する" ("at the time criteria are set, they are set at a commensurate level considering the market share of compliant goods") and the criteria are "必ずしも…市場を牽引する基準とはいえない場合もある" ("may not always be … market-leading standards"). — [MOE guideline 2019](https://www.env.go.jp/policy/hozen/green/g-law/archive/pre/guideline.pdf)
- **Reference values 1/2 [read]:** 基準値1 (Reference Value 1) is "より高い環境性能の基準値を指し、可能な限り調達を推進していく基準" ("the higher-performance value, to be procured as far as possible"). 基準値2 (Reference Value 2) is "各機関において調達を行う最低限の基準" ("the minimum standard for each body's procurement"). A transitional measure (経過措置) applies where "市場における特定調達物品等の供給が十分でない場合" ("supply of compliant goods on the market is insufficient"). — [MOE procurer's guide, Feb 2022](https://www.env.go.jp/policy/hozen/green/g-law/tebiki/r4_tyoutatusya.pdf). Agency targets count Reference Value 1 and 2 units together. As ex-post context, FY2020 orders at Reference Value 1 were 79.1% for fridges, 65.7% for freezers, 86.5% for commercial air conditioners and 80.0% for LED fixtures. — [MOE FY2021 Basic Policy briefing, slide 12–13](https://www.env.go.jp/policy/hozen/green/g-law/r3g-law_mat00.pdf)
- **Enforcement design [read]:** national bodies must adopt procurement policies and annual targets; achievement is surveyed and published, and there is no penalty. "In 2007 … collectively, 95 percent of the purchased products in the designated categories were green products". — [World Bank 2012, *Public Procurement of Energy Efficient Products*, ch.5](https://documents1.worldbank.org/curated/en/207441468340252396/pdf/735070ESM0P12700EEProducts0TR003012.pdf)

### Inferences
- On the market-wide basis, Japan's initial criteria were binding for 10 of 12 items; the exceptions are binders and fluorescent lamps. The design rule keeps criteria within reach of several suppliers. The 2-tier Reference Value 2 lets buyers fall back to a lower level when supply is short, which is a built-in slack valve.
- Agency compliance near 95% right after the law would be consistent with national bodies already buying greener than the market. No ex-ante public-buyer share exists to test that.

### Gaps
- No FY2000 public-buyer share. No primary MOE table with exact FY2000 values; the Fig. 1-3 values are read off a chart.
- The "≥3 suppliers" threshold appears in the Green Contract Act (electricity), per the project's directions note. The Purchasing Act guideline says "複数" ("multiple"), not "three or more".

## Q9. South Korea mandatory green product purchasing (Act enacted Dec 2004; in force July 2005)

### Takeaway
No ex-ante share exists. The only pre-Act figure is the 2004 public green purchase amount (KRW 254.9 billion), with no published denominator. The Korea Eco-label is designed to certify roughly the top 30% of products by environmental performance. That makes the mandate binding by design at each criteria revision (an inference, not a measured ex-ante share).

### Cited Findings
- **2004 amount and start date [read]:** "공공기관 녹색제품 의무구매제도의 체계적 시행('05.7) 이후, 공공기관 녹색제품 구매액은 '04년 2,549억원에서 '22년 42,684억원으로 16배 이상 증가" ("since the systematic implementation of the public-institution mandatory green purchasing system (July 2005), public institutions' green product purchases rose more than sixteenfold, from KRW 254.9bn in 2004 to KRW 4,268.4bn in 2022"). The purchase ratio is defined against "구매율산정대상품목(165개 품목)의 총구매액" ("total purchases of the 165 items used to compute the ratio"). — [e-나라지표 (e-National Indicators) 친환경상품구매실적 (green product purchase results)](https://www.index.go.kr/unity/potal/main/EachDtlPageDetail.do?idx_cd=1457)
- **History [read]:** a priority purchasing system existed from 1994, but "공공기관의 참여가 미흡한 실정이었다" ("public institution participation was insufficient"). The 2004 Act made purchase mandatory. — [National Archives of Korea topic page](https://www.archives.go.kr/next/newsearch/listSubjectDescription.do?id=009316&pageFlag=&sitePage=)
- **Conflicting figure [read]:** the World Bank (2012) says purchasing rose "from about KRW 40 billion (US$ 39 million) in 2005 to about KRW 1,120 billion … in 2009". This is inconsistent with KRW 254.9bn in 2004, probably because of a different scope. — [World Bank 2012](https://documents1.worldbank.org/curated/en/207441468340252396/pdf/735070ESM0P12700EEProducts0TR003012.pdf)
- **Eco-label design [read]:** "환경표지 제도는 환경성능이 동일용도 제품 대비 상위 30% 수준인 제품에 부여하는 제도" ("the eco-label is awarded to products in the top 30% of environmental performance among same-use products"). The article adds that the 30% ratio has no clear legal basis. — [Yi (2024), Korean J. Life Cycle Assessment 25(1):11–20](https://www.e-lca.org/archive/view_article?pid=kjlca-25-1-11). A KEITI handbook gives "top 20–30%" [snippet]. — [SCP Policy Handbook Korea](https://www.oneplanetnetwork.org/sites/default/files/policy_handbook_for_sustainable_consumption_and_production_of_korea.pdf)

### Inferences
- A top-30% certification design means that, at each criteria revision, ≤30% of the market qualifies. That is binding by construction, but it erodes toward slack as criteria age, like Energy Star.

### Gaps
- The 2004–2005 purchase ratio (green ÷ total for the 165 items) is not published online. KEITI annual reports for 2005–2006 might have it; the 2006 HWP file on index.go.kr was not opened. oneplanetnetwork.org and greenpolicyplatform.org served Cloudflare challenges and were not bypassed.

## Q10. China government green procurement lists (energy-saving list 2004, mandatory 2007; environmental labelling list 2006)

### Takeaway
No ex-ante certified share was found. What exists is ex-post: list products were 64% (2008) and 70% (2009) of government procurement value in tracked categories. The design is to certify roughly the top 20–25% of products [snippet], which implies binding at listing.

### Cited Findings
- **Timeline [read]:** 17 Dec 2004, MOF/NDRC "Opinions on the Implementation of Government Procurement of Energy Conservation Products" (Cai Ku [2004] No.185). 30 Jul 2007, State Council notice establishing compulsory procurement. 5 Dec 2007, the 4th batch made nine categories compulsory. The list is drawn from products certified by state-recognised bodies. — [CQC](https://www.cqc.com.cn/www/en/col1426/595705.html)
- **Ex-post shares and conflicting dates [read]:** list products were "RMB 13.19 billion … accounting for 64 percent of the products in the categories that were tracked" in 2008, and "RMB 15.72 billion … or 70 percent" in 2009. The World Bank says the policy "was made mandatory in 2006", which conflicts with CQC's 2007. Products are selected "according to a product's energy-saving performance, technology, and market maturity". — [World Bank 2012, Box 4.4 and ch.5](https://documents1.worldbank.org/curated/en/207441468340252396/pdf/735070ESM0P12700EEProducts0TR003012.pdf)
- **Design [snippet]:** energy conservation certification "normally aims at products with energy efficiency ranking at top 20%"; an IEA summary describes a top-25% endorsement label. — [IEA](https://www.iea.org/policies/634-china-energy-label-law). The CVC source host is blocked in this session's network.

### Inferences
- "Market maturity" as a listing criterion is another supply-availability valve. With certification aimed at the top 20–25%, the ex-ante market share of compliant products at listing would be ≤25%, i.e. binding. This is inference from design, not a measured share.

### Gaps
- No pre-2007 share of central-government purchases of list products, and no market share of certified products for the nine mandatory categories in 2005–2006. MOF/ccgp.gov.cn statistics were not reached. eng.cvc.org.cn is not in the allowed network domains for this session.
