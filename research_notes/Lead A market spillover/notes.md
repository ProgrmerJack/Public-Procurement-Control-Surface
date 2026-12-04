# Lead A: market-level spillover from binding green public procurement

Date: 2026-12-04. Scope: literature and data-access check only. No data analysis was done and no large dataset was downloaded.
Downloads (all small PDFs, all under `/home/user/zdata/leads/A/`): bach2020, chalmers_527731 (Bergek 2021), simcoe_toffel, corts, guerzoni, raiteri, li2022, chiappinelli, dnv_havbruk, fiskeridir, japan_moe, us_bus.

Source tags:
- **[read]**: full text opened and the passage checked.
- **[abstract]**: only the abstract or index-page summary was opened.
- **[snippet]**: search-result text only; the source itself was not opened.

---

## 0. Takeaways

1. **The general claim is published, mostly at local or regional scale.** Public green procurement raising private adoption of the same product has been published with quasi-causal designs:
   - Simcoe & Toffel 2014 (LEED buildings, 26 treated cities);
   - Corts 2010 (fuel infrastructure for private buyers after government flex-fuel fleet purchases).

   Effects on the supplier side are also published:
   - Krieger & Zipperer 2022 and Ghisetti 2017 (environmental innovation by firms that win contracts);
   - Chiappinelli et al. 2024 (contract winners' private sales rise rather than fall).

   Market-level spillover across countries is published for **demand-pull policy generally**, not for procurement: Peters et al. 2012, Dechezleprêtre & Glachant 2014, Gerarden 2023. These papers show that demand in one country spreads innovation and cost reductions abroad. That dilution is exactly what makes a national, one-country test weak.

2. **Norway's ferries.** The lead-market or market-formation claim is **published only qualitatively**:
   - TIS case studies built on interviews (Bach et al. 2020, 72 interviews; Bergek et al. 2021) say green public procurement was "crucial" for the ferry segment.
   - Bach et al. say battery-electric solutions "are diffusing to segments such as coastal fishing and workboats for the aquaculture industry".

   I found **no quantitative or causal estimate** of a spillover to private vessels, supplier costs or exports.

   The same papers name strong private-segment drivers that are **independent** of the ferry tenders:
   - Equinor's 2017 battery requirement in offshore supply vessel (OSV) charters;
   - shifts in who pays fuel costs;
   - Enova grants, which came later (aquaculture grants were concentrated in 2021–2023).

3. **China, "Ten Cities, Thousand Vehicles".** No study I opened estimates the effect on private EV adoption:
   - Published DiD papers use the programme for **emissions or air quality**: Hao & Liu 2025 (+0.67 Mt CO2 in treated cities); Tan et al. 2018 (NO2).
   - Separate pilot-city DiD papers address the later 88-city wave and green patents.
   - The leading structural paper (Li et al. 2022, JPAM) **assumes** that institutional (public/fleet) EV stock affects private demand *only* through charging. It uses that stock as an instrument for charging ports, so a direct demonstration channel is assumed away, not tested.

4. **Japan's Green Purchasing Act.** The Ministry of the Environment's own monitoring reports **describe** a "market-formation effect" (市場形成効果). The evidence is before/after market shares of designated items (FY2000 vs FY2020) with no control group. I found no causal study.

5. **US public fleets and zero-emission buses (ZEBs).**
   - Corts 2010 (E85 stations): positive, IV.
   - Chiappinelli et al. 2024 (federal sustainable-products programme): crowd-in of contract winners' private sales.
   - US public e-bus procurement shows **no supplier cost decline**: the median e-bus price stayed at about $1 million over 2015–2024 (Brookings 2025, a policy report).

6. **A caveat on the project's existing placebo null.** The project's methods notes quote the MarU method document: electrification enters MarU only through:
   - a manual list of battery-electric **passenger** vessels;
   - vessels whose register fuel type is "electric".

   So battery-hybrid fishing, aquaculture or cargo vessels would mostly **not** lower their modelled CO2e. The fishing/cargo null therefore says little about whether private *adoption* happened. That is an inference from the project's own notes (`Binding green procurement evidence gaps/methods.md` §4), not something I re-read here.

7. **Decidability.** Any national or global test of the Norwegian case has **one treated country**. The cleanest feasible private-adoption series is Enova's grant list, but the timing of private adoption is dominated by subsidy programme windows. The aquaculture vessels granted Enova support were 9, 29, 83, 82 and 23 in 2020–2024; the 2020 start reflects programme launch, not ferry-tender timing (DNV 2025, from Enova lists).

   Designs with many treated units exist only at city or county scale:
   - China: 25 pilot cities, 19 of them public-sector-only;
   - US cities: Simcoe–Toffel type, 26 treated cities;
   - Norway: counties, about 11–15, staggered ferry tenders.

   These measure regional market spillover, not national or global spillover.

---

## A. Literature

### A1. Direct evidence that green public procurement affects the private market for the same product

**Simcoe, T. & Toffel, M.W. (2014). "Government green procurement spillovers: Evidence from municipal building policies in California." *JEEM* 68(3):411–434.** [read: working paper of 14 May 2014, people.bu.edu; journal citation via EconPapers RePEc:eee:jeeman:v:68:y:2014:i:3:p:411-434]
- **Design:**
  - coarsened exact matching (CEM)-weighted cross-section and city fixed-effects panel;
  - instrumental-variables (IV) robustness checks;
  - neighbour-city spillover samples.
- **Data:** 735 California cities, 2001–2008. Outcomes: USGBC LEED registrations by private developers, and LEED Accredited Professionals (supply side).
- **Treated units:** about 4% of cities had adopted a policy by 2008; the matched sample has **26 adopters vs 180 controls**. A neighbour sample has 80 neighbours (371 cities in total).
- **Effects (Table 3, SEs clustered by county):**

  | Outcome | Estimate (SE) | Weighted mean | Relative effect |
  |---|---|---|---|
  | Private LEED registrations, adopter cities | **+2.11/yr of exposure (0.69)*** | 7.36 | about 30% |
  | Private LEED registrations, neighbour cities | **+0.15 (0.07)** | 1.28 | 12% |
  | LEED APs, adopter cities | **+9.17 (4.75)** | 40.81 | |
  | LEED APs, neighbour cities | **+0.71 (0.29)** | | |

- **Fixed-effects panel (Table 4):** years since adoption **1.13 (0.73)**, *not significant*, against a mean annual outcome of 0.92. Neighbour effect 0.05 (0.02). Pre-trend F p-values: 0.87 and 0.16 for registrations; 0.71 and **0.03** for LEED APs in neighbours.
- **Status:** quasi-causal (matching plus fixed effects plus IV); the panel effect for own-city registrations is imprecise.
- **Noise figures:** cross-section SE 0.69 on a mean of 7.36 (SE/mean about 0.09); panel SE 0.73 on 0.92 (SE/mean about 0.8).

**Corts, K.S. (2010). "Building out alternative fuel retail infrastructure: Government fleet spillovers in E85." *JEEM* 59(3):219–234.** [read: CSEM WP 188, July 2009; journal citation via search/EconPapers]
- **Design and data:** IV (Tobit, Poisson) on 567 Midwest counties in 6 states, about 60% of US E85 stations.
- **Finding:** "government fleet adoption of FFVs leads to an increase in retail E85 stations", and this persists under IV.
- **Marginal effects:** from 0.0006 (IV Poisson, all counties, not significant) to **0.0033 per government FFV** (IV Poisson, counties with at least one station). Unconditional mean of E85 stations: 2.5.
- **Status:** causal (IV), cross-sectional. The spillover runs to **complementary infrastructure** for private buyers, not to the product itself.

**Chiappinelli, O., Dalò, A., Giuffrida, L.M. (+Titl) (2024). "The Greener, the Better? Evidence from Government Contractors." ZEW DP 24-060.** [read]
- **Design and data:** staggered DiD on US federal affirmative procurement for sustainable products; listed firms.
- **Findings:**
  - "no evidence that the program selects greener firms, nor that green public procurement sales crowd out private sales";
  - "non-procurement revenues increase after treatment, indicating that GPP crowds in sales to private customers".
- **Status:** causal (staggered DiD), **working paper**. The outcome is firm private revenue, not market share.

### A2. Supplier innovation and demand-pull from (innovative or green) public procurement

**Krieger, B. & Zipperer, V. (2022).** "Does green public procurement trigger environmental innovations?" *Research Policy* 51(6):104516, doi:10.1016/j.respol.2022.104516. [abstract]
- **Design and data:** cross-sectional DiD on German firms.
- **Finding:** winning tenders with environmental award criteria raises the probability of greener **products** by about **20 pp**; mainly SMEs; no significant effect on processes.
- **Status:** quasi-causal; the effect is on winners, not market-level.

**Ghisetti, C. (2017).** "Demand-pull and environmental innovations: Estimating the effects of innovative public procurement." *TFSC* 125:178–187, doi:10.1016/j.techfore.2017.07.020. [read, PMC5669306]
- **Data:** Innobarometer 2015 (Flash Eurobarometer 415), EU-28 + Switzerland + USA; 3,001 manufacturing firms, of which **308 treated**.
- **Design:** propensity-score matching.
- **Effect:** ATT on adopting environmental innovations **0.111 (SE 0.033)** with 3-nearest-neighbour matching (range 0.098–0.122). Outcome mean 0.381.
- **Status:** the author states that the cross-section "does not allow the formulation of causal connections". The design assumes no spillovers (SUTVA), so market-level effects are untested.

**Guerzoni, M. & Raiteri, E. (2015).** "Demand-side vs. supply-side technology policies: Hidden treatment and new empirical evidence on the policy mix." *Research Policy* 44(3):726–747, doi:10.1016/j.respol.2014.10.009. [read, AperTO accepted manuscript]
- **Data and design:** Innobarometer 2009, 5,238 EU firms; PSM.
- **Effect:** innovative public procurement leads to **+11.2 pp** more firms raising innovation spending. "Procurement only" treatment: +22 pp. Policy interactions strongest.
- **Status:** associational/quasi; effects are on contract winners.

**Czarnitzki, D., Hünermund, P., Moshgbar, N. (2020).** "Public procurement of innovation: evidence from a German legislative reform." *IJIO* 71:102620. [abstract, via ZEW DP 18-001 on EconPapers]
- **Natural experiment:** a 2009 German legal change allowed innovation as an award criterion. Mannheim Innovation Panel.
- **Finding:** a positive effect on turnover from new products (OLS, matching, IV, DiD), mostly incremental.
- **Status:** causal; firm level.

**Raiteri, E. (2018).** "A time to nourish? Evaluating the impact of public procurement on technological generality through patent data." *Research Policy* 47(5):936–952, doi:10.1016/j.respol.2018.02.017. [read: GREThA WP 2015-05]
- **Data:** USPTO patents linked to FPDS procurement and the Government Interest field.
- **Design:** conditional DiD on patent generality.
- **Effect:** a citation by a procurement-related patent raises the generality index by about **3.6%** (working-paper figure).
- **Status:** quasi-causal; patent-level, not green.

**Slavtchev, V. & Wiederhold, S. (2016).** "Does the technological content of government demand matter for private R&D? Evidence from US States." *AEJ: Macro* 8(2):45–84, doi:10.1257/mac.20130069. [abstract]
- **Data and design:** state-level federal procurement composition; panel fixed effects plus IV.
- **Finding:** a positive private R&D effect, which they argue is causal.
- **Magnitude:** "about 21 cents more private R&D per dollar shifted to high-tech" (Richmond Fed summary; [snippet]).

**Market-level demand-pull spillovers (not procurement):**
- **Peters, M., Schneider, M., Griesshaber, T., Hoffmann, V.H. (2012).** *Research Policy* 41(8):1296–1308, doi:10.1016/j.respol.2012.02.004. [abstract] Solar PV patents, 15 OECD countries, 1978–2005. Both domestic **and foreign** demand-pull raise national innovation; domestic technology-push does not cross borders. Demand-pull creates "significant country-level innovation spillovers".
- **Dechezleprêtre, A. & Glachant, M. (2014).** *ERE* 58(3):391–413, doi:10.1007/s10640-013-9705-4. [abstract] Wind patents in OECD countries. Domestic and foreign demand-pull both raise innovation; the domestic marginal effect is **12×** the foreign one (EconPapers and LSE abstracts say 12×; a search snippet said 28×, unverified).
- **Gerarden, T. (2023).** "Demanding innovation: The impact of consumer subsidies on solar panel production costs." *Management Science* 69(12):7799–7820, doi:10.1287/mnsc.2022.4662. [abstract] Structural model. A subsidy in one country lowers prices and raises adoption elsewhere. A draft says 86% of the extra adoption from German subsidies occurred outside Germany ([snippet], draft only).
- **Implication for this project:** a single small country's procurement, such as Norway's, would push innovation largely into a global pool. A national-level test has one treated unit, and the effect spreads to the controls.

**Theory and framing (not empirical estimates):**
- **Beise, M. & Rennings, K. (2005).** "Lead markets and regulation…" *Ecological Economics* 52(1):5–17. [snippet; EconPapers record had no abstract] The ZEW precursor finds strict regulation created lead markets only when backed by a global demand or regulatory trend.
- **Marron, D.B. (1997).** "Buying green: government procurement as an instrument of environmental policy." *Public Finance Review* 25(3):285–305. [snippet] With rising marginal costs, private market responses partly **crowd out** a shift in government purchasing.

### A3. Norway: electric ferries and private or commercial battery vessels

**Bach, H., Bergek, A., Bjørgum, Ø., Hansen, T., Kenzhegaliyeva, A., Steen, M. (2020).** "Implementing maritime battery-electric and hydrogen solutions: A technological innovation systems analysis." *Transportation Research Part D* 87:102492, doi:10.1016/j.trd.2020.102492. [read, Chalmers repository]
- **Design and data:** qualitative TIS analysis; **72 semi-structured interviews** (2015–2019).
- **Claims:**
  - "public procurement has resulted in ordering of 70 BE ferries in the last five years";
  - "approximately 40% of the global maritime battery installations are onboard Norwegian ships" (from DNV AFI);
  - Corvus and Siemens invested in Norwegian battery-module factories (about 800 MWh capacity);
  - "After successful implementation of chargeable ferries, BE solutions are diffusing to segments such as coastal fishing and workboats for the aquaculture industry";
  - green public procurement "has been crucial for the car/passenger ferry segment".
- **Other drivers they name:** for offshore supply vessels (OSVs), fuel-cost contract terms; in the passenger segment, development contracts and tender requirements.
- **Status:** qualitative and associational. No counterfactual, no effect size.

**Bergek, A., Bjørgum, Ø., Hansen, T., Hanson, J., Steen, M. (2021).** "Sustainability transitions in coastal shipping: The role of regime segmentation." *Transportation Research Interdisciplinary Perspectives* 12:100497, doi:10.1016/j.trip.2021.100497. [read, Chalmers repository]
- **Content:** a comparison of ferry, OSV and coastal fishing segments. Adoption pathways differ by segment.
- **Private-segment drivers:**
  - OSV uptake followed **Equinor's June 2017 requirement** that OSVs carry batteries to compete for long-term contracts, which produced "seven new vessels with hybrid BE solutions";
  - coastal fishing: about 3,000 small vessels, "very few" with battery-electric systems at the time.
- **Status:** qualitative. Relevant as evidence of **confounders**: private procurement by a large private buyer was a separate driver.

**Sæther, S.R. & Moe, E. (2021).** "A green maritime shift: Lessons from the electrification of ferries in Norway." *Energy Research & Social Science* 81. [snippet: SINTEF/NTNU records] Qualitative. About 60 electric or hybrid ferries were expected by end-2021, and the authors argue transitions can be "politically accelerated".

**DNV for Sjøfartsdirektoratet (2025).** "Kartlegging av mulighet for elektrifisering av fartøy i havbruk", report 2025-0217 rev. 1, 25 April 2025. [read]
- **Fleet:** 1,819 unique aquaculture vessels under 24 m identified from AIS in 2023 (1,085 work vessels).
- **Register gap:** most such vessels are not in IMO registers and are not required to carry AIS.
- **Enova grants for aquaculture-vessel electrification by award year** (from Enova project lists; Table 5-6):

  | Year | 2020 | 2021 | 2022 | 2023 | 2024 | Total |
  |---|---|---|---|---|---|---|
  | All vessels | 9 | 29 | 83 | 82 | 23 | 226 |
  | Work vessels | | | | | | 195 |

  If completed, up to about 20% of work vessels would be hybrid-electric.
- **Context:** "Batteri i fartøy" launched in November 2020; aquaculture vessels were removed in 2023 (programme change, [snippet] news).

**Verdict for Norway.** The claim that the ferry requirement created a lead market for maritime batteries is **published as a qualitative assessment by credible TIS scholars**. It is not published as a quantitative estimate of spillover to private vessels, supplier cost or exports. I found **no** study estimating export or supplier-cost effects (searches in English and Norwegian, including Menon). **Strength: weak (expert judgement, interviews).**

### A4. China: "Ten Cities, Thousand Vehicles" (2009–2012)

- **Li, S., Zhu, X., Ma, Y., Zhang, F., Zhou, H. (2022).** "The Role of Government in the Market for Electric Vehicles: Evidence from China." *JPAM* 41(2):450–485, doi:10.1002/pam.22362. [read: World Bank PRWP 9359]
  - **Data:** EV sales by city × quarter × trim, 2015–2018, 150 cities (78% of national EV sales). Individual buyers are about **65%** of EV sales; the analysis covers individual buyers only.
  - **Key point for us:** they instrument charging ports with "the lagged stock … of EVs purchased by institutions (e.g., government agencies or taxi fleets)". The identifying assumption is that "the lagged institutional EV stock is unlikely to be correlated with concurrent demand shocks to individual buyers". The direct public-to-private spillover is **assumed zero apart from charging**.
  - **Summary statistics (noise):** sales per city-quarter-trim mean **37.02, SD 209.21**; institutional EV stock mean 5.86, SD 12.68 (units as printed); 27,577 observations.
  - **Programme history (from the same paper):** 5 initial pilot cities rising to 25; promoted "first in the public sector and expanded to the private sectors in 2010"; private subsidies from 31 May 2010.
- **Hao, C. & Liu, X. (2025).** "Do new energy vehicles reduce carbon emissions? A quasi-natural experiment using China's Ten Cities, Thousand Vehicles project." *Energy* 335:138061, doi:10.1016/j.energy.2025.138061. [abstract, IDEAS] Multi-period DiD, 280 cities, 2006–2019. Treated-city emissions **rose by 0.67 Mt** (p<0.01), attributed to electricity from thermal power. Outcome is emissions, not adoption.
- **Tan, R., Tang, D., Lin, B. (2018).** *Energy Policy* 118:33–40. [snippet] DiD on NO2: small effects, not significant every year; "the entire project did not attain the expected target".
- **Wang et al. (2023).** *Sustainability* 15(14):11067. [snippet; page 403] DiD on 53 cities for transport CO2.
  - The policy split: 25 cities (2009–2010) focused on the public sector, and 6 of them (2010) targeted private buyers.
  - They state "NEVs_Public has promoted and influenced NEVs_Private". I could not verify whether this is estimated or asserted.
- **Gong, H., Wang, M., Wang, H. (2013).** *Mitigation and Adaptation Strategies for Global Change* 18(2):207–228, doi:10.1007/s11027-012-9358-6. [abstract] Deployment lagged plan: only about 26–36% of goals were met by October 2011.
- **88-city pilot wave (2013–14):** green patents up about 9–10% (Research Square preprint, [snippet]); a 2023 *Ziyuan Kexue* paper finds no significant effect on green technology innovation ([snippet]).

**Verdict for China.** Private-adoption spillover from the public-sector pilot is **asserted in passing** (Wang et al. 2023, [snippet]) and **assumed away** in the leading structural paper. I found no published causal estimate. **Strength: none or weak.** Novelty for a private-adoption DiD: **medium-high**, but data are paid and the policy is a bundle (central subsidies plus local incentives plus later private subsidies in 6 cities).

### A5. Japan: Green Purchasing Act (FY2001)

**MOE (FY2020 results), 資料1「国等の機関によるグリーン購入の実績及びその環境負荷低減効果等」 (results of green purchasing by state bodies and its effect on environmental load).** [read: env.go.jp/content/000131262.pdf]
- **§4:** market share of designated items in domestic sales, FY2000 vs FY2020, rose for every surveyed item. The ministry infers a "市場形成効果" (market-formation effect) from initial state demand.
- **FY2020 shares:** fluorescent lamps 81.5%, staplers 78.9%, plastic binders 78.5%.
- **Item series run annually (FY2000–FY2020):**
  - mechanical-pencil leads 4.3% → 52.7% (peak 57.4% in FY2013; 43.4% in FY2017);
  - mechanical pencils 15.7% → 23.9%;
  - marking pens −7 pp in FY2012 alone;
  - staplers −10.4 pp in FY2020.
- **Paper:** paper shares stopped being computed after FY2006 because of recycled-pulp misreporting.
- **Status:** descriptive before/after, no control group. According to a search summary of JFS 2007 (japanfs.org news_id027830), the rises were "not only" due to government procurement but also to corporate and consumer green purchasing and manufacturer efforts [snippet].

**Verdict for Japan.** The market-share rise is **published descriptively by the government**. I found no peer-reviewed causal study. **Strength: weak.**

### A6. US public fleets and zero-emission buses (ZEBs)

- **Corts 2010** (above): positive, causal effect on private-facing infrastructure.
- **Bou Sleiman, L., Glaeser, E.L., Shephard, J., Silverberg, S. (2025).** "Paying Less for Public Transit Buses." Brookings / AEI policy report. [read]
  - **Data:** the BGS dataset, about 180,000 buses, with prices for about 100,000 bought 2000–2024.
  - **Prices:** "The median price of an electric bus hovers slightly above $1 million throughout this period". The 2024 median was $1.1M; the 25th percentile was $897k. Zero-emission bus prices "either remained stable or increased".
  - **Market:** concentrated (Gillig and New Flyer).
  - **Reading for us:** no evidence of a learning-by-doing cost spillover from US public ZEB procurement. Descriptive; not peer-reviewed.
- **Fleet-to-private adoption:** I found **no** causal study of public EV fleets and private EV adoption in the US (two searches).

---

## B. Data that could test it

| Case | Dataset (publisher) | Unit | Years | Public vs private separable? | Access (tested lightly) |
|---|---|---|---|---|---|
| Norway / global | **Maritime Battery Forum Ship Register** | vessel (type, battery type and size, supplier, integrator, shipyard, area of operation) | to present, updated monthly | by ship type/segment, partly by owner | **Members only.** The register "is shared on the member area and through DNV AFI"; access is by account request that MBF "ha[s] to approve". Excludes leisure boats <15 m. [read: mbf24.squarespace.com/ship-register] |
| Norway / global | **DNV Alternative Fuels Insight (AFI)** (battery statistics come from MBF) | vessel; aggregates by type, region | 2010s– | by segment | Free tier gives an "overview and shared baseline"; "Premium access unlocks deeper benchmarking, filtering and export" (paid). [read: dnv.com/services/alternative-fuels-insight-afi]. The EU AFEO page reuses AFI ("Data is updated 2022"; 143 EU battery ships). [read] |
| Norway, private adoption | **Enova project lists** ("Prosjektliste bedrift" 2017–2026; earlier "Prosjektliste 2012–2023"; "Tilskudd til virksomheter") | grant/project (company name, programme, year, amount) | 2012–2026 | **Yes**: grantees are firms; programmes are vessel-segment specific | Open web page (enova.no/nb/om-oss/resultater/prosjektliste); format not confirmed (page loads client-side). Enova's API portal (data.enova.no) says "Spesifikke rettigheter er nødvendig for å få tilgang til de fleste API-ene" ("specific rights are needed to access most of the APIs"). DNV 2025 built its table from these lists. [read: landing pages] |
| Norway, vessels | **Fiskeridirektoratet Merkeregisteret open data** (fishing vessels and owners, first owner tier) | vessel × year (31 Dec snapshots from 2001) | 2001– | private (fishing) | Open (NLOD). Fields include hull build year, **engine power (HK)**, engine build year, municipality. **No fuel, propulsion or battery field** in the documentation. [read: datadokumentasjon PDF] |
| Norway, vessels | **Sjøfartsdirektoratet vessel register / API** (developer.sdir.no "commonvessel") | vessel | | owner type derivable | Field list and access not shown on the landing page (Maskinporten-based system access). MarU uses a register fuel type "electric" (per the project's methods notes). [read: landing only] |
| Norway, exports | **SSB table 08801** (external trade by HS8 × country × year) | commodity × partner × year | 1988–2025 | n/a | Open API (data.ssb.no). Includes HS 85076000 (Li-ion, 2012–), 85076001–09 (2024–), 8901 (ships). [read: API metadata] Cannot isolate maritime battery systems. |
| China, private EVs | **Compulsory-insurance (交强险) registrations** via 汽车数据管理中心 (vehicle data management centre) / vendors | city × month × model; ownership split 个人/单位/未知 (individual/organisation/unknown) | about 2013– (start uncertain) | **Yes** (个人 vs 单位) | **Paid vendors.** Example (Sina, 2019): Jan–Oct 2019 NEV passenger registrations 713k, of which individual 52%, organisation 19%, unknown 29%; Beijing 84% individual, Shenzhen 49%. [read: auto.sina.cn article] |
| China, public NEV buses | MoT national e-bus shares (national only, 2016–); city-level NEV bus counts not found open | | | | Not found as an open city panel ([snippet]). ICCT city reports blocked by a 403 bot block; not bypassed. |
| China, innovation | Green patents by city (CNIPA/PATSTAT) | city × year | | n/a | Used by pilot-city DiD papers ([snippet]); not tested. |
| Japan | **MOE annual green-purchasing results** (procurement by item; market-share survey of 10–17 designated items) | item × fiscal year | FY2000–FY2020+ | public procurement quantity vs total domestic sales share | Open PDFs on env.go.jp. [read] |
| US | **Atlas EV Hub state EV registration database** | ZIP/county × snapshot, make/model, BEV/PHEV | varies; 14 states | **No owner-type field** stated | Open Database License; CSV downloads. [read: landing] |
| US | BGS bus-price dataset (Bou Sleiman et al.) | bus contract | 2000–2024 | all public buyers | Not public as far as I could tell (report only). [read] |

**Best candidate per case:**
- **Norway (private adoption):** the Enova project list. It is the only open, firm-level, dated private-adoption series, complemented by the MBF/AFI register for global comparison. Weaknesses:
  - adoption timing follows subsidy windows;
  - Enova grants are themselves a policy;
  - the register fuel field is missing in fisheries data.
- **China:** insurance registrations with individual vs organisation splits (paid) for the 25 pilot vs about 250 control cities. Pre-2013 coverage is uncertain.
- **Japan:** MOE item market-share series; only treated items are tracked.
- **US:** a Simcoe–Toffel-style city design. For EVs, owner type is missing in open registration data.

---

## C. Noise figures and number of treated units

| Source | Outcome | Noise figure |
|---|---|---|
| Simcoe & Toffel 2014, Table 3 | private LEED registrations (city, 2001–08 total) | SE **0.69** on coefficient 2.11, mean 7.36, 26 treated / 180 control cities |
| Simcoe & Toffel 2014, Table 4 | annual private LEED registrations (city-year FE) | SE **0.73** on 1.13, mean 0.92 (not significant), 209 cities, 1,672 city-years |
| Simcoe & Toffel 2014, Table 3 | neighbour-city private LEED | SE 0.07 on 0.15, mean 1.28, 371 cities |
| Ghisetti 2017 | adoption of environmental innovation (0/1) | ATT 0.111, **SE 0.033**, mean 0.381, 308 treated firms |
| Corts 2010 | E85 stations per county | mean 2.5; marginal effects 0.0006–0.0033 per government FFV; 567 counties |
| Li et al. 2022 | EV sales per city-quarter-trim | mean 37.02, **SD 209.21**; institutional EV stock mean 5.86, SD 12.68 |
| Hao & Liu 2025 | city CO2 | +0.67 Mt (p<0.01); 280 cities, 25 treated |
| MOE Japan FY2020 | item market share of compliant goods | year-to-year moves of **0.5–10.4 pp** (staplers −10.4 pp in FY2020; marking pens about −7 pp in FY2012; mechanical pencils +1.9 pp; pencil leads swing 43–57% over FY2013–FY2020) |
| DNV 2025 (Enova lists) | aquaculture vessels granted electrification support per year | 9, 29, 83, 82, 23 (2020–24): mean 45, SD about 35 (my arithmetic), driven by programme windows |
| Brookings 2025 | e-bus unit price | median about $1.0–1.1M flat 2015–2024; 25th percentile $897k |
| Bach et al. 2020 | Norway share of global maritime battery installations | about 40% (from AFI, c. 2019) |

**Treated units per design:**

| Design | Treated units |
|---|---|
| Norway national/global synthetic control (MBF/AFI country-year battery vessel counts, private segments) | **1** treated country, roughly 20–30 donor countries with battery vessels (count unverified; AFI country breakdown is premium) |
| Norway within-country, staggered county ferry tenders × Enova private grants | about 11 (2020–23) or 15 (2024–) counties; tendered connections about 130; municipalities with electrified connections fewer. This is regional, not national, spillover. |
| China Ten Cities | 25 pilot cities (19 public-only plus 6 with private subsidies from 2010) vs about 255 others; 88 cities in the 2013–14 wave |
| Japan GPA | 1 country; 10–17 surveyed items, all treated in FY2001, one pre-year (FY2000) |
| US cities (Simcoe–Toffel analogue) | 26 matched adopters |
| US states with fleet ZEV mandates × open registrations | number of states not counted here |

---

## D. Judgement

- **Is market spillover already established?**
  - In general, yes at local or regional scale for buildings and fuel infrastructure (Simcoe–Toffel; Corts), and on the supplier side (Krieger–Zipperer; Chiappinelli).
  - For Norway's ferries: claimed qualitatively, never quantified.
  - For China: assumed or asserted, not estimated.
  - For Japan: descriptive government claim only.
  - For US ZEBs: there is descriptive evidence *against* a supplier-cost spillover.
- **Decisive design?** Not at national or global level for Norway: one treated country, and cross-border spillover of demand-pull is the norm (Peters 2012; Gerarden 2023). There are also strong co-timed private drivers (Equinor 2017; Enova 2020–23). The most testable variant is regional (Norwegian counties, Chinese cities). The caller has partly closed that for Norway with emissions outcomes, but **not with adoption outcomes**, and the MarU-based placebo is probably insensitive to non-passenger battery adoption.
- **Novelty:** **medium.**
  - A quantitative test of the Norwegian ferry lead-market claim would be new.
  - A city-level Ten Cities test of private adoption would be new.
  - But the general proposition already has a well-cited causal precedent (Simcoe & Toffel 2014).
  - And a decisive national test is not available.

## Gaps and items not opened
- I did not open these, so the related claims rest on snippets: MBF/AFI country breakdowns (press 403; AFI page did not render); ICCT China city reports (403 bot block, not bypassed); Sæther & Moe full text; Tan et al. 2018; Wang et al. 2023 (MDPI 403); Beise & Rennings full text.
- The Enova project-list file format and columns are unconfirmed.
- The Sdir vessel API field list is unconfirmed.
- The Fiskeridir vessel API docs did not resolve.
