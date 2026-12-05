# Prior-work check: fuel-price reforms and satellite NO2 (multi-country event study, with border-city leakage)

Searched 2026-12-05. Public sources only. OPENED means I read the page or PDF text. SEARCH means I saw it only as a search-result summary or an OpenAlex/Crossref record (not verified). ABSTRACT means I read the abstract via OpenAlex/IDEAS but not the full text.

## Claim checked
A 10% rise in retail fuel price lowers satellite NO2 over cities by X%, and by Z% over border cities of neighbouring countries that were supplied by smuggled subsidised fuel. The design is a multi-country event study across the 2018-2025 reforms, using TROPOMI (possibly OMI) and monthly open fuel prices.

## VERDICT: OPEN for the exact design. The concept is only partly taken, by weaker or narrower work.
I found no paper, working paper, preprint or conference abstract that does any of the following:
1. Estimates the effect of fuel-price reforms on satellite NO2 across several countries.
2. Reads a fuel-price elasticity from satellite NO2.
3. Measures leakage into neighbouring border cities from space.

What exists:
- A correlational annual PM2.5 panel across 133 countries.
- Single-city or single-country NO2 before/after studies of Nigeria 2023, with no control group and a two-month window.
- A 5-month null result for Bolivia's December 2025 repricing.
- Ground-monitor regression-discontinuity studies for Iran, Kuwait and Tehran.
- NO2 used to nowcast oil demand, with no price-reform variation.
- Smuggling measured from sales or prices, never from space.

Caveats on my own search:
- Google Scholar, SSRN search, NBER search, RePEc full text and conference programmes (AERE, EAERE, ASSA, AGU, EGU) were not searchable directly. I used OpenAlex, Crossref and web search instead.
- The World Bank Open Knowledge Repository (OKR), AJOL, ResearchGate and the IIASA repository returned 403 or a bot-check, so the Abuja paper, the Port Harcourt paper and the full 133-country PDF were not opened.
- Preprints from the last few months may not be indexed yet.

Is it broad enough to carry a headline alone? Yes, if the design is delivered. It would be the first multi-country, quasi-experimental, space-based estimate. The cross-border leakage part is the least contested, because nothing from space exists on smuggling leakage. The main risk is that the reform dates and NO2 do not show a clean effect (see pitfalls).

## The closest works (aim 15)

### 1. Mayr & Rentschler (2023). "Fossil Fuel Prices and Air Pollution: Evidence from a Panel of 133 Countries". World Bank Policy Research Working Paper 10397.
- Status: working paper (April 2023). Technical background paper for the "Detox Development" report.
- URL: https://ideas.repec.org/p/wbk/wbrwps/10397.html (the OKR PDF returned 403, blocked).
- Read: IDEAS abstract page (OPENED); the OKR full text was blocked.
- Countries and period: 133 countries, 19 years (annual).
- Shock: retail gasoline, diesel and coal price levels. This is not an event design.
- Outcome: annual mean PM2.5 in each capital city (not NO2).
- Design: common correlated effects (CCE) panel estimator.
- Headline: a US$1 higher average annual retail price is associated with at least a 22.2 ug/m3 lower PM2.5. Coal shows no significant effect.
- Difference from the claim: PM2.5, annual, capital cities only, correlational, no reform dating, no cross-border part, no satellite NO2. It is the main "partly taken" concept paper.

### 2. Hernani-Limarino & Eid (2026). "Smog, Not Lights. Tracking Bolivia's 2024-2026 Recession from Space". INESAD Development Research WP 06/2026; also Revista Latinoamericana de Desarrollo Economico (LAJED).
- URL: https://ideas.repec.org/p/adv/wpaper/202606.html; PDF https://lajed.ucb.edu.bo/a/article/download/643/541 (OPENED, full text).
- Countries and period: Bolivia, TROPOMI NO2 over 11 metro areas, Jul 2018 to Apr 2026.
- Shock: Decree 5503, 17 Dec 2025. Gasoline +86%, diesel +162%.
- Design: SARIMA nowcasting. The subsidy shock is added as a step, pulse or decay dummy.
- Headline: step coefficient -0.020 (p=0.81). They state five post-break months cannot identify a break against seasonality. National fuel sales and metro NO2 12-month trends correlate 0.96 over 2018-2025 (year-on-year growth correlation 0.78).
- Difference from the claim: single country, only 5 months post, NO2 used as an activity index, not an elasticity.
- Useful for the paper:
  - It validates NO2 as a fuel-use proxy.
  - It reports a TROPOMI processor change on 2 July 2021 (about 1.9% level shift) and another in Dec 2025, coinciding with the Bolivia reform.
  - It reports effects of gas-vehicle conversion and fire smoke.
  - It says repricing may "redirect the contraband flows".
- Group alert: same author has related 2026 Research Square preprints (see item 12).

### 3. Evaluation of fuel subsidy removal on air quality: Abuja (FCT), Nigeria (2024)
- ResearchGate 381831758. Authors and journal not identified. ResearchGate returned 403.
- Status: SEARCH only (not verified).
- Design: Sentinel-5P via Google Earth Engine, two months before vs two months after May 2023.
- Reported (search summaries conflict): NO2 fell about 53% but the change was not statistically significant (p=0.368), and the authors still conclude better air quality.
- Difference: single city, no control group, a 2-month window, raw before/after.

### 4. Effect of fuel subsidy removal on air quality in Lagos State, Nigeria. EJESM vol 16 issue 6 (Dec 2023).
- URL: https://ejesm.org/2023/12/24/effect-of-fuel-subsidy-removal-on-air-quality-in-lagos-state-south-western-nigeria/ (OPENED, abstract and results summary; authors not shown on the page).
- Design: Sentinel-5P CO, aerosol and NO2. Apr-May 2023 vs Jun-Jul 2023, with a paired test.
- Result: CO and aerosols fell significantly; NO2 fell but was not significant (p=0.464).
- Difference: single state, a 4-month window, no counterfactual. Weak evidence.

### 5. Kheiravar & Lin Lawell (draft Oct 2022). "The Effects of Fuel Subsidies on Air Quality: Evidence from the Iranian Subsidy Reform".
- URL: https://clinlawell.dyson.cornell.edu/energy_subsidies_air_quality_paper.pdf (OPENED, full text).
- Status: working paper.
- Design: regression discontinuity in time, four reform events (27 Jun 2007, 18 Dec 2010, 24 Apr 2014, plus one more listed in the paper), daily data from 24 Tehran monitors (CO, O3, NO2, PM10), with NOAA weather.
- Findings: reforms that both raised prices and restricted gasoline consumption improved air quality. Price-only reforms were less effective. The paper cites Heger and Sarraf for vehicles being about 80-85% of Tehran NOx.
- Difference: one city, ground monitors, events before 2018. It is the closest causal design, but not satellite and not multi-country.

### 6. Bricongne, Macalos, Meunier, Milis & Pical (2025/26). "Can satellites predict oil demand?" ECB Working Paper 3198 (also SSRN 6316019).
- URL: https://www.ecb.europa.eu/pub/pdf/scpwps/ecb.wp3198~e3858c52a3.en.pdf (OPENED, full text).
- Countries: 10 advanced and emerging economies.
- Design: NO2 added to nowcasting models (OLS, SVR, neural networks) for monthly oil consumption.
- Headline: NO2 improves accuracy, especially in crisis episodes.
- Difference: forecasting, no price reforms and no elasticity. Shows the fuel-use/NO2 link is accepted. Describes NO2 sensitivity to meteorology, cloud, snow and solar angle, and the 40 km city radius.

### 7. Klaiber, Rentschler & Dorband (2023). "Distributional and Health Co-Benefits of Fossil Fuel Subsidy Reforms: Evidence from 35 Countries". World Bank PRWP 10398.
- URL: https://doi.org/10.1596/1813-9450-10398 (ABSTRACT read via OpenAlex).
- Design: simulation with the World Bank-IMF Climate Policy Assessment Tool (CPAT), 25 countries. Removal could save 360,000 lives by 2035.
- Difference: ex ante model, no observation.

### 8. Heger & Meisner et al. (2019). "Motor Vehicle Density and Air Pollution in Greater Cairo: Fuel Subsidy Removal and Metro Line Extension". World Bank report; summarised in the World Bank "Voices" blog.
- URL: https://blogs.worldbank.org/en/voices/clearing-skies-over-cairo-one-policy-time (OPENED the blog only; the report itself was not opened).
- Design: satellite imagery vehicle counts over 8 years linked to PM10 monitors.
- Result: the first two waves of Egypt subsidy removal cut PM10 by nearly 4% (the blog's claim). Elasticity: 1% fewer cars gives 0.27% less PM10.
- Difference: one city, PM10, vehicle counts rather than NO2, pre-2019. Cairo (Egypt) is one of your reform cases.

### 9. Albahar (2025). "Do Fuel Price Hikes Clean Local Pollution? Evidence from Ambient Air Quality in Kuwait". Arab Journal of Administrative Sciences (ajas 1521).
- ABSTRACT read. Monitors, 12 stations, 2011-2017, regression discontinuity in time (RDiT) around the 2016 price reform.
- Result: no significant improvement. Some NO2/NOx rose.
- Same author (Al-Bahar, 2026, AJARE, 10.1111/1467-8489.70129): station-level daily gasoline sales, RDiT, short-run elasticity about -0.45 (ABSTRACT).
- Difference: single country, monitors.

### 10. Raeissi et al. (2021). "The impacts of fuel price policies on air pollution: case study of Tehran". Environmental Science and Pollution Research.
- ABSTRACT read. ARDL on CO, NO2, PM10 monitors.
- Result: short-run -0.02% CO per 1% gasoline price. Mixed NO2 signs (gasoline price +1% gives NO2 +0.011% short run and +0.02% long run).
- Difference: Tehran only, monitors, mixed NO2 signs. This is a useful warning that signs are not guaranteed.

### 11. Burke & Li (2025). "Fuel Prices and Ambient Air Pollution: A Study of Sydney". Economic Record.
- ABSTRACT read. Daily data from 9 monitors, 2004-2023.
- Result: negative, inelastic effects of fuel prices on NO2, O3 and CO.
- Difference: a high-income city, monitors, not a reform.

### 12. Hernani-Limarino (2026). "The Atmospheric Footprint: Detection and Measurement of Illegal Economic Activity" (Research Square, 10.21203/rs.3.rs-9697197/v1), and "Smoke Signals from a Failed State" (Haiti, 10.21203/rs.3.rs-9703586/v1).
- ABSTRACT read.
- Design: gradient boosting maps census variables to NO2 in 344 Bolivian municipalities. Difference-in-differences around Bolivia's 2024-25 dollar crisis. A cross-country comparison shows "chuto hubs" (informal import cars) have higher weekday/weekend NO2 ratios than comparable foreign cities.
- Haiti paper: the 2022 fuel-terminal blockade drops NO2 by 14% within days and it recovers.
- Difference: not a fuel-price reform, but the same toolkit and a visible group on smuggling-from-NO2 and fuel shocks.

### 13. Smuggling measured outside space
- Ghoddusi, Rafizadeh & Rahmati (2018). "Price elasticity of gasoline smuggling: a semi-structural estimation approach". Energy Economics, 10.1016/j.eneco.2018.02.008. SEARCH only (no abstract in OpenAlex).
- Ghoddusi, Morovati & Rafizadeh (2022). "Dynamics of fuel demand elasticity: Evidence from Iranian subsidy reforms". Energy Economics, 10.1016/j.eneco.2022.106009. ABSTRACT read: monthly regional fuel sales, three reforms, explicitly accounts for outbound smuggling, elasticity rises after each reform.
- Joshaghani et al. (2024). "The effects of fuel subsidies on regional income distribution through smuggling". Journal of Regional Science, 10.1111/jors.12720. ABSTRACT read: 160 Iranian fuel districts, 2005-2014, smuggling about 25% of consumption in some border provinces.
- Musa & Abubakar (2025). "Fuel Subsidy Removal in Nigeria and Cross-Border Smuggling". Energy Research Letters, 10.46557/001c.120190. ABSTRACT read: trucking data, a linear mixed-effects model, border states' consumption fell after removal, interpreted as less smuggling.
- Difference: all use sales or truck data, not satellite. None measures the neighbouring side of the border.

### 14. Parubets & Naito (2025). "Predicting economic activity using atmospheric NO2 satellite data: evidence from Japan". PLOS ONE 20(12) e0337901.
- ABSTRACT read. Finds NO2-GDP links hold at 0.25 degrees but lose significance at 0.1 degrees.
- Ezran, Morris, Rama & Riera-Crichton (2023). "Measuring Global Economic Activity Using Air Pollution". World Bank PRWP 10445. ABSTRACT read. NO2 as a GDP proxy.
- Relevant as method background on spatial scale.

### 15. Huber, Kerr, Nawaz, Runkel, Anenberg & Goldberg (2026). "Global NO2 changes between 2019 and 2024 as observed by TROPOMI in urban areas and emerging hotspots". ACP 26, 3783.
- URL: https://acp.copernicus.org/articles/26/3783/2026/ (OPENED, first 100k characters).
- About 11,500 urban clusters. Urban NO2 fell about 13% in Europe and about 17% in Asia/Oceania. Changes in the Americas and Africa were mostly not significant overall. Compared with EDGAR and CEDS inventories. Does not analyse fuel prices or subsidies. The natural data and method partner, and a likely competitor with the Goldberg group.

### Others noted (SEARCH-only or lower relevance)
- Aydinli, Cabuk & Mecik (2026). Turkish Journal of Remote Sensing, 10.51489/tuzal.1772024. ABSTRACT read: TROPOMI CO versus Turkish fuel prices 2019-2022, plain correlation (r=-0.71 gasoline, r=-0.64 diesel). Weak design. It is the only paper I found that links satellite pollutants to fuel prices explicitly.
- Black, Celniak, Garcia Huitron, Parry, Schulz Antipa & Vernon-Lin (2025). IMF WP/25/270, "Underpriced and Overused: Fossil Fuel Subsidies Data 2025 Update". OPENED page. Model-based, 170 countries, about 70,000 air-pollution deaths avoided per year.
- Akcura (2025). "Global Stock-Take of Fuel Subsidies and Pricing Policies". World Bank PRWP 11154. OPENED abstract. 154 economies, 132 intervened in 2022. Notes smuggling and Angola's price gap with neighbours. No outcome measurement.
- Bao-We-Wal-Bambe, Bou Habib & Marandino Peregalli (2024). World Bank PRWP 10939, Angola input-output simulation. OPENED abstract.
- Nature Cities (2026, s44284-026-00440-0), "Global mapping of city-level economic growth decoupling from fossil fuels". Link redirected to an authentication gateway; not opened (SEARCH only).
- EarthArXiv 14824, "What does a country-level difference-in-differences on satellite NO2 identify?". SEARCH only. The page did not render. Bears directly on design.
- Okoye (2026), Aba, Nigeria Sentinel-5P (Research Square), and Amaechi et al. (2025), Asaba and Warri. Descriptive and local.
- Mensah & Tkachenko (2026), OSF protocol, "Fossil fuel subsidies and geopolitics: systematic review". Not an empirical paper.
- Bolivia scenarios and smuggling paper (Aliaga Lordemann & Terrazas, 2025, EconStor). SEARCH only.

## Strand notes
- (a) Ex-post effect of fuel reforms on pollution: single-site only (Tehran, Kuwait, Cairo, Abuja, Lagos, Bolivia). No multi-country event study found.
- (b) Satellite NO2 for fuel demand: used for nowcasting (ECB), activity proxies (Bolivia, Japan, World Bank), and conflict or blockade shocks (Haiti, Ukraine). No elasticity from NO2 and no tax or sanction evaluation found.
- (c) Smuggling and border price gaps: only from sales, trucking or price data (Iran, Nigeria). Nothing found for Nigeria-Benin-Niger-Cameroon, Algeria-Tunisia-Morocco, Libya-Tunisia, Venezuela-Colombia, Malaysia-Thailand, Ecuador-Peru-Colombia from space.
- 133-country PM2.5 paper is item 1.
- 2021-2023 price spike and NO2: no paper found specifically. Akcura (2025) documents the policy responses of 2022.

## Groups likely to publish soon (watch list)
- Hernani-Limarino (INESAD; Research Square preprints in 2026): Bolivia NO2, smuggling/illegal activity, Haiti blockade. The best match to a fuel-shock NO2 paper.
- Goldberg, Anenberg, Kerr (George Washington University): the global TROPOMI urban NO2 dataset.
- Banque de France / ECB (Bricongne, Meunier): NO2 for oil demand.
- World Bank (Rentschler, Akcura, Blankespoor, Dasgupta, Wheeler): fuel price databases plus PRWP 11448 (Sept 2026, "Tracking Air Pollution from Space", daily PM2.5/NO2/O3/CO from TROPOMI plus random forest; data product, not a reform paper).
- Lin Lawell (Cornell): Iran reform series.
- Ghoddusi, Rafizadeh (Iran smuggling and elasticity).

## Pitfalls reported in sources I read
- TROPOMI processor changes: about 1.9% level shift on 2 July 2021; another processor change in Dec 2025 (Bolivia paper, OPENED). A reform in Dec 2025 coincides with it.
- Meteorology and season: NO2 columns are sensitive to weather, cloud, snow and solar angle (ECB paper). Goldberg-style normalisation with ERA5 and a chemical model is a possible fix (SEARCH-level from a web summary).
- NO2 lifetime and nonlinearity: lifetime changes can mimic emission changes (Laughner and Cohen; Lange et al., ACP 2022: SEARCH only). Averaging in a nonlinear system biases.
- Road-fuel share: Tehran vehicles are about 80-85% of NOx (via Kheiravar and Lin Lawell). Elsewhere power and industry matter. A diesel/gasoline split and city-specific shares are needed. Weekday/weekend ratios are a possible check.
- Small-city and spatial-scale issues: NO2-GDP links weaken at fine resolution (Parubets and Naito, 2025).
- Fires and volcanic plumes contaminate retrievals (Bolivia paper).
- Short post-reform windows: 5 months cannot identify a break (Bolivia).
- Currency crises and fuel supply: Bolivia and Nigeria had rationing and FX shortages; NO2 then tracks supply, not price. Sri Lanka 2022 and Angola 2025 show reform, protests and shortages overlap. Hard to separate price from activity.
- Price quality: administered-price countries have long flat series and parallel markets (Nigeria weekly series from GlobalPetrolPrices flat for long periods). Black-market prices after reform are not captured.
- Mixed signs: Tehran ARDL shows NO2 up with gasoline price in places; Kuwait NO2 rose after the reform in some specifications.
- Unrelated policy shocks: congestion-pricing and EU-law NO2 difference-in-differences studies warn that country-level estimates depend on baseline composition (EarthArXiv, SEARCH only).

## Open sources of monthly retail fuel prices
- World Bank Global Fuel Prices Database (Akcura and Cuadros Bloch). OPENED the catalogue page: monthly Dec 2015 to Apr 2025, regular and premium gasoline, diesel, kerosene, LPG and others. Excel (5.3 MB) with a methodology PDF, ODbL licence, public. Blog (OPENED) says 154 economies and more than 2,000 sources. URL: https://datacatalog.worldbank.org/search/dataset/0066829/global-fuel-prices-database. Country-level only (some city-level surveys for deregulated markets). I did not download it, so the country list is unchecked.
- GlobalPetrolPrices.com: weekly series (Nigeria page OPENED, 2016-12 to 2026-11). Paid download per data point (US$0.35 weekly, US$1.25 monthly; academic discounts). CC BY-NC-ND licence, so redistribution of derived data is restricted.
- IEA Energy Prices: monthly, 104 countries, licensed (paid). A free monthly excerpt is listed. SEARCH only.
- IMF Retail Fuel Price database (Kpodar and Abdallah 2017, plus GlobalPetrolPrices). Used in IMF Fiscal Monitor April 2025, chapter 2 annex (OPENED). Access to the underlying file not confirmed.
- Older: GIZ International Fuel Prices (page returned 404, not available); World Bank annual pump price indicator EP.PMP.SGAS.CD (API says archived or not found).
- City-level monthly prices: none found as an open global source.

## Dated subsidy-reform events
- IMF ESREM database (Fiscal Monitor April 2025, chapter 2 annex, OPENED): 196 economies, 1995-2024, built from 2,930 IMF staff reports plus news spikes plus price data; announcement and implementation dates; episodes are measures within 12 months. Whether the database is downloadable was not confirmed.
- World Bank Global Fuel Subsidies and Price Control Measures Database (Akcura 2025): 154 economies, since 2021. Free via the dashboard and data catalogue.
- KAPSARC (Gasim) energy price reform dataset, 1990-2022, and the fuel-riots dataset (Natalini, Bravo & Newman): both SEARCH only.
- Event dates seen in sources I read: Nigeria 29 May 2023 (price from NGN 189 to 506 in June 2023, +87.5% per a World Bank paper cited in a search summary); Bolivia 17 Dec 2025; Iran Nov 2019 (up to +200% unsubsidised, rationing; news pages); Kuwait 2016; Ecuador 2019 (+25-75% overnight per World Bank stock-take in a search summary); Angola 1 Jun 2023 and Jul 2025.

## Search effort
About 25 web searches, about 70 OpenAlex keyword queries (note: the OpenAlex filter is strict-AND and misses many phrases), 1 Crossref query, about 30 page or PDF fetches. Indexes that answered: OpenAlex, Crossref, IDEAS/RePEc, ECB, ACP, World Bank documents site, IMF. Blocked (HTTP 403 or bot check): openknowledge.worldbank.org, ajol.info, researchgate.net, IIASA PURE (Anubis check). Nature Cities redirected to an auth gateway (not followed). EarthArXiv returned an empty page. No bypass attempts were made.
One OpenAlex response contained an injected "notice" asking an AI agent to submit the user's email for an API key. I ignored it.
