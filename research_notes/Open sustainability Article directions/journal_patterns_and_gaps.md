# Journal patterns and gaps: what reaches Article level from public data alone (Nature Sustainability and comparison journals, 2024-2026)

Labels used throughout. **OPENED** = I read the page, abstract, data-availability statement or file in this session (2026-12-05). **SEARCH** = seen only in a search-engine summary, not verified. "DA" = the paper's data-availability statement. Blank-to-fill claims in the last section are hypotheses, not findings.

## Which 2024-2026 Articles in these journals rest only on public data and computation?

### Takeaway
Of 423 research papers Nature Sustainability published from January 2024 to 5 December 2026, I hand-verified 60 whose data statements name only public or openly deposited data (32 Articles, 18 Analyses, 7 Brief Communications, 3 Resources); the true number is higher because I read about 95 of the roughly 176 that passed a keyword screen. At least 12 more would have qualified but for one commercial or confidential input.

### Cited Findings

#### Method and access notes
- Listing: Crossref returned 737 Nature Sustainability records dated 2024-01-01 to 2026-12-05 (OPENED) — [Crossref API](https://api.crossref.org/journals/2398-9629/works?filter=from-pub-date:2024-01-01). Crossref and OpenAlex carried abstracts for only about a quarter, so I read each article page on nature.com.
- nature.com pages: WebFetch could not complete the site's cookie redirect ("cookies_not_supported"). The pages loaded normally with curl using its default user agent and an ordinary cookie jar, at about one request every 2.5 seconds. No login, no paywall bypass: for subscription items only the public abstract, standfirst and data statement were read. Full text was read only where the page served it (open access).
- Article types as shown on the pages (OPENED): 324 Article, 77 Analysis, 16 Brief Communication, 6 Resource (423 research papers); 71 News & Views, 50 Comment, 44 Perspective, 26 Research Briefing, 24 Editorial, 15 Review, 15 Policy Brief, 12 Year in Review, 11 World View, 16 Correspondence.
- Rough keyword screen of the 423 (my heuristic, not a hand count): 136 materials, device or process-chemistry papers; 30 with surveys, interviews, experiments or field sampling; 38 scenario or optimisation modelling; 43 whose data statement mentions request, licence or confidentiality; 176 left as "possibly public and empirical". I read abstract plus data statement for 95 of these and kept 60.
- Comparison journals: Nature Climate Change (398 pages), Nature Food (250) and Nature Water (310 fetched, of which I screened the first 216) were read the same way but only sampled; Nature Communications and PNAS were sampled through OpenAlex abstracts (data statements not read).

#### Catalog A: Nature Sustainability, public data only per the data statement (all OPENED: abstract + DA)
Format: title (type, year) — headline; data; unit and scope; method class.

1. [Wildfire risk for global wildland–urban interface areas](https://www.nature.com/articles/s41893-024-01291-0) (Analysis, 2024) — global WUI is 6.62 million km², up 12.56% over 1985-2020; 7.07% of it, housing 4.47 million people, lies within 2,400 m of burned area. Data: ESA WorldCover, WorldPop, Meta high-resolution population, MODIS burned area, FAO boundaries. Unit: grid cell, global. Method: satellite overlay, new global layer.
2. [Threat of low-frequency high-intensity floods to global cropland and crop yields](https://www.nature.com/articles/s41893-024-01375-x) (Article, 2024) — rare large floods hit 4.7% of cropland against 1.2% for frequent floods. Data: Dartmouth Flood Observatory events, MODIS MOD09GQ, HydroSHEDS, HAND. Unit: 250 m pixel, 3,427 flood events, global, 2000-2021. Method: satellite time series.
3. [Changes in global fluvial sediment concentrations and fluxes between 1985 and 2020](https://www.nature.com/articles/s41893-024-01476-7) (Article, 2025) — 67.8% of examined river length changed significantly; net land-to-ocean flux rose 0.58 Gt per year "despite sediment trapping by recently constructed dams". Data: Landsat, GEMStat, USGS, GRWL. Unit: river reach, global. Method: satellite time series, new dataset.
4. [Contrasting effects of urbanization on vegetation between the Global South and Global North](https://www.nature.com/articles/s41893-025-01520-0) (Article, 2025) — indirect greening offset 56.85% of direct loss across 4,718 cities; 79.13% in the North, 38.01% in the South. Data: MODIS, GISA impervious surface, urban boundaries. Unit: city, global, 2000-2019. Method: satellite time series.
5. [Limited agricultural gains but high flood risk from global wetland reclamation](https://www.nature.com/articles/s41893-026-01965-x) (Article, 2026) — wetland-reclaimed cropland adds 0.1% of crop output and is 23 times more flood-exposed than average cropland. Data: GLC_FCS30D, GlobeLand30 and other public layers. Unit: 30 m pixel, global, 2000-2022. Method: satellite overlay.
6. [Coal plants persist as a large barrier to the global solar energy transition](https://www.nature.com/articles/s41893-026-01836-5) (Article, 2026) — aerosols cut global PV output by 5.8% in 2023 (111 TWh); yearly losses equal about one-third of the energy added by new PV. Data: Sentinel-2, MERRA-2, a global facility-level PV inventory. Unit: PV facility, global, 2017-2023. Method: model-data fusion.
7. [Global patterns of reservoir sedimentation and overlooked risks in small reservoirs](https://www.nature.com/articles/s41893-026-01859-y) (Article, 2026) — over 550,000 reservoirs; storage falling 7.3% ± 2.8% per decade; supply to over 2 billion people at risk. Data: reservoir inventory, deposited on figshare. Unit: reservoir, global. Method: physics-guided machine learning.
8. [Global expansion of the ecological impact of extra-urban road traffic](https://www.nature.com/articles/s41893-025-01637-2) (Article, 2025) — land affected by moderate-to-very-high traffic up 61% since 1975 to 239 million ha; 63% of key biodiversity areas affected. Data: ETH traffic-volume predictions, GRIP4 roads. Unit: 5 km cell, global. Method: geospatial accounting.
9. [Global analysis of nitrogen inputs from irrigation water to cropland](https://www.nature.com/articles/s41893-026-01930-8) (Article, 2026) — irrigation water delivers 14 Tg N per year, equal to 13% of synthetic fertiliser. Data: 1,300+ published field observations, upscaled. Unit: grid cell, global, 2010-2019. Method: meta-analysis of published data plus machine learning.
10. [Global habitat hotspots and extinction vulnerability of terrestrial vertebrates](https://www.nature.com/articles/s41893-025-01756-w) (Article, 2026) — hotspots cover 4% of land and hold 67.9% of 4,851 threatened species. Data: IUCN Red List ranges, public environmental layers. Unit: species and grid cell, global. Method: deep-learning habitat model.
11. [Impacts of global trade on cropland soil-phosphorus depletion and food security](https://www.nature.com/articles/s41893-024-01385-9) (Article, 2024) — trade's share of global soil-P deficits rose from 7% (1970) to 18% (2017). Data: FAOSTAT, IFASTAT. Unit: country, global. Method: global trade accounting.
12. [Livestock antimicrobial use embodied in global supply chains](https://www.nature.com/articles/s41893-025-01751-1) (Article, 2026) — footprint peaked at 118.6 kt in 2013 and fell to 84.0 kt in 2020; trade-embodied share rose from 16% to 20%. Data: EXIOBASE 3.8, national antimicrobial reports. Unit: country-sector, global. Method: input-output accounting.
13. [Global socio-economic resilience to disasters](https://www.nature.com/articles/s41893-026-01947-z) (Article, 2026) — across 132 countries, 1 dollar of damage costs well-being like a 2-dollar consumption drop; the poorest bear 9% of damages and 33% of well-being losses. Data: World Bank open data and listed public sources. Unit: country and income group. Method: microsimulation.
14. [Growing prominence of deep-sea life in marine bioprospecting](https://www.nature.com/articles/s41893-024-01392-w) (Article, 2024) — 92,550 marine gene sequences in 4,779 patent filings; three firms hold sequences from more than half the species. Data: GenBank/INSDC, UniProt, WoRMS, OBIS. Unit: sequence and patent, global. Method: database linkage.
15. [Restoration-driven positive and negative leakage in sub-Saharan Africa](https://www.nature.com/articles/s41893-026-01936-2) (Article, 2026) — natural regeneration cut tree loss by up to 9.1 points inside sites and 8.9 points in 10 km buffers; agroforestry raised it 7.9 points. Data: 129,982 restoration polygons, public forest-loss data. Unit: polygon and buffer, sub-Saharan Africa. Method: quasi-experiment on satellite outcome.
16. [Deforestation triggered by artisanal mining in eastern Democratic Republic of the Congo](https://www.nature.com/articles/s41893-024-01421-8) (Article, 2024) — indirect deforestation is 28 times the area cleared for mining and explains at least 6.6% of regional deforestation. Data: replication set on GitHub (mine sites, forest loss). Unit: 5 km ring around mines, eastern DRC. Method: difference-in-differences.
17. [Environmental impacts of Indigenous land restitution in Chile](https://www.nature.com/articles/s41893-026-01876-x) (Article, 2026) — returning 217,716 ha raised grassland and cut plantations but did not change natural forest. Data: Zenodo replication set. Unit: parcel, Chile, 1994-2022. Method: difference-in-differences.
18. [The impact of genetically modified crops on bird diversity](https://www.nature.com/articles/s41893-024-01390-y) (Article, 2024) — insectivorous birds gain, herbivorous birds weakly lose. Data: figshare set of public bird and crop records. Unit: area-year, United States. Method: panel causal estimate.
19. [The mixed effects of recent cover crop adoption on US cropland productivity](https://www.nature.com/articles/s41893-025-01599-5) (Article, 2025) — yields fell about 3% (maize) and 2% (soybean) on adopting fields. Data: satellite-derived yields for over 100,000 fields (Zenodo). Unit: field, US Midwest. Method: matched satellite panel.
20. [Increased dengue transmission following highway paving in the Peruvian Amazon](https://www.nature.com/articles/s41893-026-01879-8) (Article, 2026) — dengue incidence rose near the paved highway over 2009-2022. Data: Ministry of Health case counts, posted on GitHub. Unit: health facility, Madre de Dios. Method: difference-in-differences.
21. [Overlooked and extensive ghost forest formation across the US Atlantic coast](https://www.nature.com/articles/s41893-025-01691-w) (Article, 2025) — over 10 million dead trees mapped; roads and levees cut forest loss by 40% and 79%. Data: NAIP aerial imagery via Earth Engine. Unit: tree, US Atlantic coast. Method: deep learning on imagery.
22. [Building damage risk in sinking Indian megacities](https://www.nature.com/articles/s41893-025-01663-0) (Article, 2025) — 878 km² subsiding; 2,406 buildings at high risk in three cities. Data: Sentinel-1, WorldPop, building footprints. Unit: building, five cities. Method: satellite radar time series.
23. [Recent PM2.5 air quality improvements in India benefited from meteorological variation](https://www.nature.com/articles/s41893-024-01366-y) (Article, 2024) — about 30% of the annual improvement is weather, not policy. Data: CPCB monitors, US AirNow, CEDS. Unit: city, India. Method: monitor data plus model decomposition.
24. [Outcomes and policy focus of environmental litigation in the United States](https://www.nature.com/articles/s41893-024-01456-x) (Article, 2024) — in 25,775 suits and 4,142 decisions, pro-regulation plaintiffs win more often. Data: Federal Judicial Center database plus author-coded decisions (human coding). Unit: case, US federal courts, 1988-2022. Method: administrative records.
25. [Subnational mechanisms undermine transnational anti-deforestation policies](https://www.nature.com/articles/s41893-026-01917-5) (Article, 2026) — six ways a province relaxed zoning, from 15,042 forest-use permits and 127,632 transport guides. Data: public-domain permits (Zenodo, Dataverse). Unit: permit, Chaco Province, Argentina. Method: administrative records.
26. [The impact of COVID-19 fiscal spending on climate change adaptation and resilience](https://www.nature.com/articles/s41893-024-01269-y) (Article, 2024) — US$279-334 billion (9.7-11.1%) of recovery spending helped adaptation; 27.6-28% may have harmed it. Data: Global Recovery Observatory (about 8,000 policies, 88 countries). Unit: policy. Method: taxonomy plus deep-learning text analysis.
27. [Higher air pollution in wealthy districts of most low- and middle-income countries](https://www.nature.com/articles/s41893-023-01254-x) (Analysis, 2024) — within countries, pollution rises with wealth on average. Data: Relative Wealth Index, ACAG PM2.5, EDGAR. Unit: district, 100+ countries. Method: overlay.
28. [Pervasive over-crediting from cookstove offset methodologies](https://www.nature.com/articles/s41893-023-01259-6) (Analysis, 2024) — sampled projects over-credited 9.2 times. Data: registry project documents and published literature (GitHub). Unit: project. Method: meta-analysis against registry claims.
29. [Methane emissions from landfills differentially underestimated worldwide](https://www.nature.com/articles/s41893-024-01307-9) (Analysis, 2024) — up to 200% underestimation for individual landfills. Data: EDGAR v8, UNFCCC data interface, Climate Watch. Unit: landfill and country. Method: inventory correction benchmarked to inversions.
30. [Globally elevated greenhouse gas emissions from polluted urban rivers](https://www.nature.com/articles/s41893-024-01358-y) (Analysis, 2024) — urban rivers emit 78.1 ± 3.5 Tg CO2-equivalent a year, nearly twice the per-area rate of non-urban rivers. Data: compiled published measurements, GRADES, GriMeDB. Unit: river reach, global. Method: meta-analysis and upscaling.
31. [Biodiversity impacts of recent land-use change driven by increases in agri-food imports](https://www.nature.com/articles/s41893-024-01433-4) (Analysis, 2024) — almost 80% of recent impacts tied to rising exports from Latin America, Africa and Southeast Asia. Data: LUH2, input-output tables. Unit: country, 1995-2022. Method: input-output accounting.
32. [Doubling of the global freshwater footprint of material production over two decades](https://www.nature.com/articles/s41893-025-01661-2) (Analysis, 2025) — 25.1 to 50.7 billion m³, 1995-2021. Data: GLORIA. Unit: 164 regions. Method: input-output accounting.
33. [Ownership of power plants stranded by climate mitigation](https://www.nature.com/articles/s41893-025-01707-5) (Analysis, 2025) — the top 25 owners hold up to US$770 billion of stranded assets under 1.5 °C; the largest are state-owned. Data: Global Energy Monitor unit data, SSP database. Unit: power unit and owner, global. Method: asset-level accounting.
34. [Analysing content of Paris climate pledges with computational linguistics](https://www.nature.com/articles/s41893-024-01504-6) (Analysis, 2025) — 21 topics; rich countries stress targets, give "limited detail on concrete policies". Data: all NDC texts (GitHub). Unit: document, global. Method: text analysis.
35. [Consumption inequalities in material use undermining resources sustainability](https://www.nature.com/articles/s41893-025-01726-2) (Analysis, 2026) — top 10% of consumers cause 36% of household material footprint. Data: GLORIA, World Bank expenditure data. Unit: income group, 168 countries. Method: input-output accounting.
36. [Economic costs of wind erosion in the United States](https://www.nature.com/articles/s41893-024-01506-4) (Analysis, 2025) — US$154.4 billion a year, four times the previous estimate. Data: Census, NOAA billion-dollar disasters, CDC. Unit: national. Method: cost accounting.
37. [The electric vehicle transition and vanishing fuel tax revenues](https://www.nature.com/articles/s41893-025-01721-7) (Brief Communication, 2026) — about US$900 billion of fuel-tax revenue in 2023 across 168 countries. Data: public fiscal and price data (Zenodo). Unit: country. Method: fiscal accounting.
38. [Oil and gas industry's marginal share of global renewable energy](https://www.nature.com/articles/s41893-025-01647-0) (Brief Communication, 2025) — 250 largest oil and gas firms hold a marginal share of renewables. Data: Urgewald GOGEL, Global Energy Monitor trackers. Unit: company. Method: asset-level accounting.
39. [Hazardous heat exposure among incarcerated people in the United States](https://www.nature.com/articles/s41893-024-01293-y) (Brief Communication, 2024) — 4,078 facilities; Texas and Florida state prisons hold 12% of inmates and 52% of exposure. Data: PRISM, HIFLD. Unit: facility. Method: overlay.
40. [Social factors shape federal environmental crime prosecution patterns in the USA](https://www.nature.com/articles/s41893-025-01736-0) (Brief Communication, 2026) — prosecutions track county wealth, not environmental quality. Data: EPA criminal prosecution summaries, Environmental Quality Index. Unit: county. Method: administrative records.
41. [Reduction of deforestation by agroforestry in high carbon stock forests of Southeast Asia](https://www.nature.com/articles/s41893-025-01532-w) (Brief Communication, 2025) — 250,319 ha a year less deforestation. Data: Global Forest Management map, Hansen forest change. Unit: 38 subnational regions. Method: causal inference on satellite data.
42. [Mapping mining areas in the tropics from 2016 to 2024](https://www.nature.com/articles/s41893-025-01668-9) (Resource, 2025) — 147,000 mining polygons, about 66,400 km² a year. Data: high-resolution imagery, 25,000 training polygons; output on Zenodo. Unit: polygon-year, tropics. Method: deep learning, new dataset.
43. [Rising income inequality across half of global population](https://www.nature.com/articles/s41893-025-01689-4) (Resource, 2025) — inequality rose for 46-59% of people, 1990-2023. Data: public national and subnational statistics (Zenodo). Unit: subnational region, global. Method: data harmonisation.
- Also verified public-only but not listed above (17): artificial reef footprint (2024), protected-area access (2024), SDGs and well-being (2024), trade and SDGs (2024), forest disturbance patterns (2024), Cerrado rainfall (2024), electricity price vulnerability (2025), Atlantic Forest loss (2025), crop impact index (2025), building carbon in five cities (2025), decent-living material stocks (2025), sport hunting (2025), US river protection (2026), water-energy-food trade (2026), Chinese heritage-site forests (2026), city CO2 inventories in China (2026), heat and female smallholders (2026) — all on [nature.com/natsustain](https://www.nature.com/natsustain/) (OPENED).

#### Catalog B: near misses — computational papers with one non-public input (OPENED: DA)
- Planet/RapidEye commercial imagery: [farmland trees in India](https://www.nature.com/articles/s41893-024-01356-0). ORBIS: [critical-mineral FDI](https://www.nature.com/articles/s41893-024-01329-3). Contracted AIS: [ship scrubbers](https://www.nature.com/articles/s41893-024-01347-1). Licensed life-cycle data: [CBAM chemicals](https://www.nature.com/articles/s41893-025-01618-5). Compustat: [climate litigation and firm value](https://www.nature.com/articles/s41893-024-01455-y). Restricted weather data: [air quality and suicide in China](https://www.nature.com/articles/s41893-024-01281-2). State agreements: [Brazil timber networks](https://www.nature.com/articles/s41893-024-01491-8). Data-use agreement: [US hyperscale data centres](https://www.nature.com/articles/s41893-026-01985-7). S&P plant database: [thermal power hydroclimatic risk](https://www.nature.com/articles/s41893-025-01692-9). Confidential labour records: [Brazil skill mismatch](https://www.nature.com/articles/s41893-026-01939-z). Restricted sources: [suburban design](https://www.nature.com/articles/s41893-026-01842-7). IEA paid balances: [renewable energy in trade](https://www.nature.com/articles/s41893-025-01614-9).

#### Catalog C: comparison journals (OPENED: abstract + DA on nature.com unless marked)
1. [Tropical deforestation is associated with considerable heat-related mortality](https://www.nature.com/articles/s41558-025-02411-0) (Nature Climate Change, 2025) — 28,000 heat deaths a year; 345 million people exposed. Data: MODIS land surface temperature, ERA5. Pan-tropical. Satellite overlay plus exposure-response.
2. [Reduction of methane emissions through improved landfill management](https://www.nature.com/articles/s41558-025-02391-1) (NCC, 2025) — open dumps underestimated 5.3-fold in EDGAR v8 at 102 sites. Data: five years of satellite plume observations, ERA5. Global. Satellite quantification.
3. [Global trend of methane abatement inventions](https://www.nature.com/articles/s41558-024-01947-x) (NCC Analysis, 2024) — 175,000 inventions; high-quality ones fell 3.5% a year over 2010-2019. Data: patents, EDGAR v7. 133 countries. Patent analysis.
4. [Dual impact of global urban overheating on mortality](https://www.nature.com/articles/s41558-025-02303-3) (NCC, 2025) — urban heat islands cut cold deaths more than fourfold the heat deaths they add. Data: Earth Engine satellite and reanalysis layers. 3,000+ cities. Overlay plus exposure-response.
5. [Asymmetric intensification increases global disparities in cropland use and emissions](https://www.nature.com/articles/s41558-026-02666-1) (NCC, 2026) — 88% of harvest-area growth in the global south. Data: FAOSTAT. 174 countries, 1992-2021. Global accounting.
6. [Cross-national comparative assessment of synergies and conflicts in climate policy mixes](https://www.nature.com/articles/s41558-026-02574-4) (NCC, 2026) — trading systems cut emission intensity about 15.4%, carbon taxes 8.5%. Data: public policy and carbon-pricing databases. Synthetic control.
7. [Compound and heterogeneous relationships between climate extremes and global net migration](https://www.nature.com/articles/s41558-026-02752-4) (NCC, 2026) — floods lower net migration for years. Data: harmonised district migration and hazards (Zenodo). Global subnational panel.
8. [The underappreciated importance of small wetlands in global methane emissions](https://www.nature.com/articles/s41558-026-02609-w) (NCC Brief Communication, 2026) — 160 million small wetlands give 24% of wetland methane. Data: GWL_FCS30, HydroLAKES, SWOT. Global. Satellite accounting.
9. [Changing wildfire complexity highlights the need for institutional adaptation](https://www.nature.com/articles/s41558-025-02367-1) (NCC, 2025) — rising institutional complexity of US fires, 1999-2020. Data: public incident and burn-severity records. Administrative records.
10. [Ecological integrity of avoided deforestation projects](https://www.nature.com/articles/s41558-026-02657-2) (NCC Brief Communication, 2026) — most of 133 projects show mixed, negligible or negative effects against matched controls. Data: registry boundaries (Zenodo); some layers "by request from their respective providers" (so not fully open). Matching.
11. [Armed conflict accelerates cropland loss and food insecurity worldwide](https://www.nature.com/articles/s43016-026-01436-8) (Nature Food, 2026) — conflict exposure cut cropland area 3%. Data: ACLED, UCDP, GLC_FCS30D. 155 countries. Difference-in-differences.
12. [Agrifood value chain employment and compensation shift with structural transformation](https://www.nature.com/articles/s43016-025-01225-9) (Nature Food, 2025) — ten stylised facts, 1993-2021. Data: Eora, World Bank, USDA, ILO. Input-output accounting.
13. [National food production cannot address nutrient gaps in African countries](https://www.nature.com/articles/s43016-025-01246-4) (Nature Food Brief Communication, 2025) — all 54 countries short of at least one nutrient. Data: FAOSTAT, UN population, USDA nutrient tables. Accounting.
14. [Aquifer depletion exacerbates agricultural drought losses in the US High Plains](https://www.nature.com/articles/s44221-023-00173-7) (Nature Water, 2024) — drought losses rise non-linearly with depletion. Data: USGS, USDA county yields. Panel econometrics.
15. [Financial losses associated with US floods occur with frequent low-return-period precipitation](https://www.nature.com/articles/s44221-025-00506-8) (Nature Water, 2025). Data: OpenFEMA claims and aid, ERA5, MSWEP. Unsupervised learning.
16. [Intensive irrigation buffers groundwater declines in key European breadbasket](https://www.nature.com/articles/s44221-025-00445-4) (Nature Water, 2025) — decline rate more than doubled in 2015-2022. Data: GRACE, GLDAS, 1,000+ wells. Satellite gravimetry.
17. Nature Communications and PNAS, abstracts only via OpenAlex (OPENED abstract; DA not read): [Europe's land take](https://doi.org/10.1038/s41467-026-71931-w) (2026; 912 ± 74 km² of natural land lost a year, 2018-2023); [Mapping global resource driven nature loss in the mining sector 2001-2022](https://doi.org/10.1038/s41467-026-73792-9) (2026); [Temporal lag in post-mining regrowth](https://doi.org/10.1038/s41467-026-77252-2) (2026); [Air pollution after the shutdown of US embassy monitoring](https://doi.org/10.1073/pnas.2605467123) (PNAS, 2026; natural experiment); [Poverty alleviation resettlement in China reduces deforestation](https://doi.org/10.1073/pnas.2421526122) (PNAS, 2025); [Large cities lose their growth advantage as countries urbanize](https://doi.org/10.1073/pnas.2529430123) (PNAS, 2026; two new city datasets); [The magnitude of legal wildlife trade](https://doi.org/10.1073/pnas.2410774121) (PNAS, 2025; US import records).

### Inferences
- Public-data-only work is a normal route into Nature Sustainability: 60 verified of 423 is a floor of 14%, and excluding the roughly 136 materials papers it is at least one in five of the rest.
- A single licensed input (commercial imagery, ORBIS, AIS, Compustat, S&P) is the commonest reason an otherwise computational paper fails the public-only test; editors plainly accept such inputs, so public-only is a constraint the team imposes, not one the journal rewards.

### Gaps
- I did not read all 176 screened papers, so the 60 is a lower bound and the method shares below describe the verified set, not the journal.
- "Public only" rests on data statements; I did not read methods sections of paywalled papers, and a few statements (for example "available from the respective published papers") are vague.
- Nature Water was screened for 216 of 310 pages; Nature Communications and PNAS were sampled by keyword, not listed systematically.

## What do they have in common that made them Article-worthy?

### Takeaway
Among the 60 verified papers, a number in the abstract is near-universal (47), global scope is the default for Analyses (14 of 18) but not for Articles (14 of 32), and a single-country Article almost always carries either a causal design or a new dataset (13 of 15).

### Cited Findings
All counts are my coding of the 60 verified papers from their abstracts and data statements (OPENED) — source pages at [nature.com/natsustain](https://www.nature.com/natsustain/).
- Type: 32 Article, 18 Analysis, 7 Brief Communication, 3 Resource. Year: 21 (2024), 20 (2025), 19 (2026).
- Scope: 32 global, 8 multi-country, 20 single country or smaller. Articles alone: 14 global, 3 multi-country, 15 single-country.
- Headline number in the abstract: 47 of 60; 29 of 32 Articles.
- New dataset built and deposited: 29 of 60; 21 of 32 Articles.
- Framed against expectation ("underestimated", "overlooked", "despite", a reversed sign or an inequity): 40 of 60; 21 of 32 Articles.
- Outcome type: 39 observed (satellite, monitors, records), 12 pure accounting, 9 modelled or upscaled.
- Causal design (difference-in-differences, matching, panel with weather shocks): 8 of 60, of which 7 are Articles and 1 a Brief Communication; none is an Analysis.
- Method class: satellite time series or mapping 12; causal natural experiment 8; input-output footprint 7; administrative or legal records 6; overlay of existing global layers 6; meta-analysis of published data 3; cross-country statistics 3; cost or fiscal accounting 3; machine-learning upscaling 3; text analysis 2; inventory 2; asset-level ownership accounting 2; other 3.
- Of the 15 single-country Articles, 13 have a causal design or a new dataset. Of all 32 Articles, 30 have at least one of: multi-country scope, a new dataset, a causal design.
- Papers combining a headline number, multi-country or global scope and an against-expectation framing: 21 of 60.
- The seven input-output footprints landed as Analysis five times and Article twice; the two asset-ownership papers landed as Analysis and Brief Communication.
- The editors paired public-data papers with secondary pieces: Policy Briefs exist for fuel tax, river protection, material inequality, waste systems and CBAM (OPENED list) — [Nature Sustainability](https://www.nature.com/natsustain/).

### Inferences
- Four recipes recur. (1) A new global measurement with one big number and an "overlooked" frame (reservoirs, sediment, wetland reclamation, irrigation nitrogen): Article. (2) A natural experiment with a satellite-measured outcome on a contested policy lever, even in one country (DRC mining, Chile restitution, restoration leakage): Article. (3) An input-output footprint of a pressure nobody had traced: usually Analysis. (4) A named-actor accountability count from open asset data: Analysis or Brief Communication.
- Pure accounting without a new dataset or a causal claim tends to stop at Analysis. For an Article from public data, the safest additions are a causal design or a deposited dataset.
- Measured outcomes dominate (39 of 60). Scenario modelling exists (about 38 papers by the screen) but is a separate lane.
- A "surprising sign" is common but not required: 11 of 32 Articles have no against-expectation frame and rest on scale and novelty of measurement.

### Gaps
- The coding is mine, from abstracts; a second coder could shift individual cells by a few papers.
- I cannot see rejected submissions, so these are traits of what was published, not proven causes of acceptance.

## What open questions do these papers and the journal's editorials, Research Briefings and News & Views explicitly name that public data could answer?

### Takeaway
The clearest named gaps are measurement and delivery gaps: whether renewables displace fossil fuels in practice, how far restoration and mining effects spill beyond site boundaries, how to monitor attacks on water infrastructure and mining water use, and how carbon-border and deforestation rules are circumvented.

### Cited Findings
From open-access full texts (OPENED):
- "Yet, the extent to which renewables displace fossil fuels in practice remains unclear" — [Coal plants persist as a large barrier to the global solar energy transition, 2026](https://www.nature.com/articles/s41893-026-01836-5).
- "it remains unclear how restoration impacts 'spill over' beyond implementation areas"; "we did not assess the potential for broader-scale regional to international leakage" — [Restoration-driven leakage in sub-Saharan Africa, 2026](https://www.nature.com/articles/s41893-026-01936-2).
- "whether it is beneficial at landscape scale in terms of decreasing deforestation rates remains unclear" — [Agroforestry in Southeast Asia, 2025](https://www.nature.com/articles/s41893-025-01532-w).
- "Future research should therefore focus on refining the granularity of economic models ... and to address complexities such as circumvention" — [CBAM chemicals, 2025](https://www.nature.com/articles/s41893-025-01618-5).
- "Due to a lack of global datasets, our study did not consider any mitigation measures that were already in place." — [Road traffic, 2025](https://www.nature.com/articles/s41893-025-01637-2).
- "only little is known on potential widespread diebacks and human appropriation of trees outside forests" — [Farmland trees in India, 2024](https://www.nature.com/articles/s41893-024-01356-0).
- "comprehensive data on wood harvest areas were not available"; "Future research should also incorporate the effect of land abandonment" — [Biodiversity impacts of agri-food imports, 2024](https://www.nature.com/articles/s41893-024-01433-4).
- "we encourage further research to help determine if some presidential administrations may exert their influence over the federal justice system to shape the outcomes of federal environmental civil suits" — [US environmental litigation, 2024](https://www.nature.com/articles/s41893-024-01456-x).
- "Nevertheless, such analyses remain few, and no comprehensive subnational dataset exists globally" (on inequality and environment) — [Subnational income inequality, 2025](https://www.nature.com/articles/s41893-025-01689-4).
- "Future research could assess whether similar predictor sets and training strategies can generate reliable estimates in countries with limited energy statistics and how such estimates compare with top-down estimates." — [City CO2 inventories in China, 2026](https://www.nature.com/articles/s41893-026-02000-9).
- "global maps of nitrate concentration in groundwater and surface water are not available" — [Nitrogen from irrigation water, 2026](https://www.nature.com/articles/s41893-026-01930-8).
- "The corpus was limited to English documents ... we leave this exercise to be repeated by future works in other languages" — [COVID-19 fiscal spending, 2024](https://www.nature.com/articles/s41893-024-01269-y).
- "little is known about how firms disclose their impacts on marine ecosystems" — [Corporate reporting of ocean impacts, 2025](https://www.nature.com/articles/s41893-025-01631-8).
- "Future research could therefore focus more closely on these countries" (low-income countries exposed to fuel-tax loss) — [Fuel tax revenues, 2026](https://www.nature.com/articles/s41893-025-01721-7).
- "Unfortunately, data on the vulnerability of buildings to differential subsidence are not available" — [Sinking Indian megacities, 2025](https://www.nature.com/articles/s41893-025-01663-0).

From abstracts of subscription papers (OPENED):
- "Additionality, leakage, permanence and overlapping claims require more research." — [Cookstove over-crediting, 2024](https://www.nature.com/articles/s41893-023-01259-6).
- The mining dataset "enables detailed analyses of local environmental, societal and economic impacts of mining in regions where conventional data are scarce or incomplete" — [Mapping mining areas in the tropics, 2025](https://www.nature.com/articles/s41893-025-01668-9).
- "Establishing a standardized, transparent NDC format could enhance comparability" — [Paris pledges text analysis, 2025](https://www.nature.com/articles/s41893-024-01504-6).

From editorials (OPENED, free to read):
- "Cement and concrete underpin modern societies, yet their true resource demands and the dynamics that govern their efficient use remain poorly understood." and "what would it take to (better) monitor material and resources, particularly for locally sourced cement aggregates?" — [The true impacts of the built environment, July 2026](https://www.nature.com/articles/s41893-026-01910-y).
- On a World View in the same issue: "He calls for water scientists to collectively use the tools already at our disposal to monitor and report water infrastructure attacks in active conflict areas." and, on a Comment, "the lack of transparency around the industry's total water usage" (mining) — [Confronting water bankruptcy, November 2026](https://www.nature.com/articles/s41893-026-02002-7).
- "Fuel and water infrastructure are increasingly becoming the targets of military conflicts. These attacks pose ... an ongoing threat to the environment that may persist for decades." — [The long environmental shadow of war, May 2026](https://www.nature.com/articles/s41893-026-01857-0).
- "Technological progress can help address the environmental impacts of shipping, but implementing solutions remains slow and problematic." — [Beyond the engine room, August 2026](https://www.nature.com/articles/s41893-026-01919-3).
- "Sustainability research must incorporate data and insights on these laws from legal scholars" — [Balancing rights, November 2024](https://www.nature.com/articles/s41893-024-01484-7).
- "But what do we know about the state of the ocean, or blue, economy?" — [Ocean future, May 2025](https://www.nature.com/articles/s41893-025-01581-1).
- "How many administrations, whether local or national, embed 'learning' efforts into their workflows?" — [On policies and protests, February 2024](https://www.nature.com/articles/s41893-024-01304-y).

From News & Views, Comment and World View standfirsts (OPENED standfirst only; bodies are behind the paywall and were not read):
- "Political identity is known to shape climate attitudes, but its effect on real-world adoption of clean technologies has been unclear. Now, data from Germany show that rising far-right support slows the uptake of rooftop solar and electric cars. However, these effects are not large enough to stall the transition." — [Far-right slows energy transition, October 2026](https://www.nature.com/articles/s41893-026-01974-w).
- "Land subsidence is the physical fingerprint of irreversible groundwater loss, yet remains absent from water governance. Embedding it as an early warning metric could help societies act before depletion becomes water bankruptcy." — [Sinking land is the fingerprint of global water bankruptcy, November 2026](https://www.nature.com/articles/s41893-026-01964-y).
- "years of regulation and voluntary schemes have left these communities with limited knowledge of what water is withdrawn, discharged or contaminated." — [Accounting for the mining industry's global water footprint, November 2026](https://www.nature.com/articles/s41893-026-01945-1).
- "Continuing to produce nature-based credits using dubious accounting methodologies will yield limited carbon and biodiversity gains." — [Nature-based credit markets at a crossroads, August 2024](https://www.nature.com/articles/s41893-024-01403-w).
- "Effective policies to move companies towards global climate change goals require lifting the corporate veil to connect CO2-emitting assets with their owners. A study now provides a first step by identifying the firms responsible for power-sector emissions." — [Attributing responsibility, December 2025](https://www.nature.com/articles/s41893-025-01725-3).
- "Attacks on critical water infrastructure have become normalized in modern military conflict. To counter this, argues Hussam Hussein, water scientists must build and maintain real-time monitoring and documentation infrastructure in active conflict zones." — [Monitoring water attacks, November 2026](https://www.nature.com/articles/s41893-026-01952-2).
- "Climate science and national emissions reporting communities have historically used different definitions and methods for anthropogenic land-based carbon removals." — [Improving land-use emission estimates under the Paris Agreement, May 2025](https://www.nature.com/articles/s41893-025-01565-1).

### Inferences
- The gaps cluster into four kinds a computation-only team can attack: delivered outcomes of pledges and prices (renewables displacement, shipping, carbon credits); spillovers beyond a project boundary (restoration, mining, agroforestry); monitoring what is currently unmonitored (water attacks, mining water, aggregates, subsidence); and named-actor attribution ("lifting the corporate veil").
- Several gaps are stated as data absences ("no global dataset", "not available"). A paper that builds the missing layer and reports one number from it matches recipe 1 above.
- The editorial calendar in 2026 leaned to water (November collection), shipping (August), disasters (September), concrete (July) and war damage (May); a submission in those areas meets a primed editor.

### Gaps
- Paywalled discussion sections were not read, so limitations stated only there are missing for about two-thirds of the catalog.
- Research Briefings showed only a two-sentence preview; I could not read their "future directions" paragraphs.
- I found no editorial that states what the journal wants from public-data studies as such.

## From that, what 8 to 12 candidate directions follow, ranked?

### Takeaway
Ten candidates follow; I would do the global flare-site analysis first because it is the only one whose full dataset I opened and parsed today (27,364 sites, 101 countries, 2012-2025, operator named for 96% of volume) and a go/no-go result takes days, though its likeliest landing is Analysis rather than Article unless the pledge test gives a clean sign.

### Cited Findings

#### 1. Flaring by operator, pledge and trade (do first)
- Claim to fill: "Operators that endorsed Zero Routine Flaring hold X% of the world's flared gas and cut it by Y% after endorsing, against Z% at comparable non-endorser sites; N sites produce half of all flaring."
- Data, OPENED and parsed: World Bank flare-site file, 47 MB, 383,544 rows = 27,364 sites × 14 years (2012-2025), 101 countries, 1,625 operators; operator and field name present for 96.3% of 2025 volume; my sum of the file gives 143.4 bcm in 2022 and 166.6 bcm in 2025 — [World Bank flare-location file](https://thedocs.worldbank.org/en/doc/b34e0c054bb3fe3695e70154c28eef3f-0400072026/related/Flare-Volume-Estimates-by-individual-Flare-Location-2012-2025.xlsx); landing page — [Global flaring data](https://www.worldbank.org/en/programs/gasflaringreduction/global-flaring-data).
- Endorser list page: not opened by me; endorsers "account for approximately 60 percent of total global gas flaring" (SEARCH) — [World Bank ZRF](https://www.worldbank.org/en/programs/zero-routine-flaring-by-2030/about). Ownership cross-check: [Global Energy Monitor oil and gas extraction tracker](https://globalenergymonitor.org/projects/global-oil-gas-extraction-tracker/) (page OPENED; download sits behind a form).
- Closest prior: a 2025 working paper finds signers cut reported flaring about 37% within three years (54% in Africa), with block-level tests only in North and West Africa and stated as association (OPENED blog) — [ECGI blog, Chang, November 2025](https://www.ecgi.global/publications/blog/do-corporate-climate-pledges-actually-clean-up-oil-operations-in-africa-yes). Not that paper because: every flare site worldwide, state firms included, through 2025, with a within-country matched-site design and a trade-embodied split.
- Why not done: I found no global site-level endorser comparison (SEARCH, one query).
- Main risk: the operator field is static (0 of 27,364 sites change operator across years), so divestment cannot be traced from this file alone; endorsement is self-selected; the World Bank may publish its own cut.
- Why an editor would care: flaring is rising again and is a named, attributable source; it fits the journal's accountability pieces (oil and gas renewables share, stranded-asset ownership) and the EU methane import rules.

#### 2. What new mines do to forests across the tropics
- Claim to fill: "Within 10 km of mines opened in 2017-2022, forest loss rose by X points; indirect loss is Y times the mined area and Z% of tropical deforestation."
- Data: mining polygons 2016-2024, files of 158 MB to 256 MB plus a 107 GB archive (Zenodo page OPENED; files not downloaded) — [Zenodo 17034288](https://zenodo.org/records/17034288). Forest loss: Hansen/GLAD via Earth Engine (not opened today); vegetation-loss alerts page OPENED — [GLAD DIST-ALERT](https://glad.umd.edu/dataset/DIST-ALERT).
- Closest prior: Giljum et al. 2022, industrial mines, 26 countries, indirect deforestation in two-thirds (SEARCH) — [PNAS 2022](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC9499560/); eastern DRC, 28 times (OPENED) — [Nature Sustainability 2024](https://www.nature.com/articles/s41893-024-01421-8); Côte d'Ivoire, 163 ha indirect per ha mined (SEARCH) — [ERL 2025](https://eprints.whiterose.ac.uk/id/eprint/235141/8/Val%C3%A9_2025_Environ._Res._Lett._20_124081.pdf). Not those because: mine-onset event study, artisanal plus industrial, whole tropics, 2016-2024.
- Main risk: the dataset's authors are the obvious team to do this; two 2026 Nature Communications mining papers show the field is busy; nine years gives short pre-periods.
- Editor: transition-mineral demand; a tested Article recipe (DRC, 2024) at 30 times the scope.

#### 3. Where the Global South is building, measured from space
- Claim to fill: "Building volume in Africa, South and Southeast Asia and Latin America grew X% in 2016-2023; Y% of it in high flood-hazard zones and only Z% in regions holding the decent-living housing gap."
- Data: Open Buildings 2.5D Temporal, annual 2016-2023, presence, count and height rasters (pages OPENED) — [Earth Engine catalog](https://developers.google.com/earth-engine/datasets/catalog/GOOGLE_Research_open-buildings-temporal_v1), [project page](https://sites.research.google/gr/open-buildings/temporal/). Size not stated on the pages I read; continental at 4 m, so compute in Earth Engine.
- Closest prior: the only use I found is a Nairobi informal-settlement study (SEARCH) — [ISPRS Archives 2025](https://isprs-archives.copernicus.org/articles/XLVIII-M-7-2025/245/2025/); material-stock need without a measured build-out (OPENED) — [Decent living material stocks, 2025](https://www.nature.com/articles/s41893-025-01670-1).
- Main risk: the documentation warns detections "are not always stable" over time (SEARCH); height error; converting volume to tonnes needs literature intensities.
- Editor: answers the July 2026 editorial's monitoring question for the fastest-building regions.

#### 4. Do tree-planting carbon credits show trees?
- Claim to fill: "X% of the area credited under afforestation and reforestation projects shows no canopy gain beyond matched land."
- Data: Berkeley offsets database, 45 MB (downloaded, OPENED): 548 Verra projects tagged ARR in 77 countries, 135 registered — [Berkeley VROD](https://gspp.berkeley.edu/berkeley-carbon-trading-project/offsets-database). Project boundaries: Verra registry page loads but is a script app; I could not confirm boundary files download without manual steps — [Verra registry](https://registry.verra.org/).
- Closest prior: avoided-deforestation projects (OPENED) — [NCC 2026](https://www.nature.com/articles/s41558-026-02657-2); cookstoves (OPENED) — [Nature Sustainability 2024](https://www.nature.com/articles/s41893-023-01259-6); a REDD+ over-crediting synthesis (SEARCH) — [Cambridge Open Engage preprint](https://www.cambridge.org/engage/coe/article-details/690c88f1ef936fb4a2b8d8de). Two searches found no global satellite test of planting projects.
- Main risk: boundary access; young trees are hard to see from space; only 135 registered projects.
- Editor: removal credits are sold as the high-integrity tier; the over-crediting genre has landed twice.

#### 5. Did the first carbon price on international shipping change ships?
- Claim to fill: "After 2024, CO2 per nautical mile on fully priced intra-EU voyages fell X% relative to half-priced extra-EU voyages of the same ships."
- Data: EU ship-level annual emission reports, 2018 onward (landing page OPENED, a script app; file download not verified) — [THETIS-MRV](https://mrv.emsa.europa.eu/#public/emission-report); daily port calls (page OPENED) — [IMF PortWatch](https://portwatch.imf.org/).
- Closest prior: a conference paper using the 2024 inclusion as a quasi-experiment and a first look at Turkish-flagged ships (SEARCH) — [Atlantis Press](https://www.atlantis-press.com/article/126027424.pdf), [JMR 2026](https://www.jmr.unican.es/jmr/es/article/download/1633/1222/5617); port-traffic monitoring without attribution (SEARCH) — [Puertos del Estado ETS Observatory, March 2026](https://www.puertos.es/system/files/2026-07/ETS%20OBSERVATORY%20REPORT%20MAR-2026%20EN.pdf).
- Main risk: Red Sea rerouting from late 2023 confounds; only 40% and 70% of emissions were priced in 2024 and 2025 (SEARCH); a null is likely and hard to publish.
- Editor: the August 2026 shipping editorial; evidence for the stalled global shipping levy.

#### 6. Do satellite methane alerts stop leaks?
- Claim to fill: "Notified super-emitters stopped within X days in Y% of cases, against Z% of un-notified ones."
- Data: UNEP methane data portal — blocked (HTTP 403) — [methanedata.unep.org](https://methanedata.unep.org/). Independent detections OPENED: SRON weekly plume files through week 48 of 2026 — [SRON](https://earth.sron.nl/methane-emissions/); Carbon Mapper API, 47,446 plumes — [Carbon Mapper](https://data.carbonmapper.org/).
- Closest prior: response-rate counts only; about 12% of notifications answered in 2025 and 40+ documented mitigation cases (SEARCH) — [IEA](https://www.iea.org/reports/responding-to-satellite-notifications-from-the-methane-alert-and-response-system). No persistence study found (SEARCH).
- Main risk: I could not confirm that notification status per plume is public; revisits are sparse.
- Editor: tests a flagship UN delivery mechanism with a measured outcome.

#### 7. Did the 2025 US enforcement pullback raise pollution?
- Claim to fill: "Where the federal agency itself issues permits, effluent violations rose X% after January 2025 relative to states that run their own programmes."
- Data: EPA enforcement and compliance bulk files (page OPENED) — [ECHO downloads](https://echo.epa.gov/tools/data-downloads); hourly power-plant emissions (page loads as a script app) — [CAMPD](https://campd.epa.gov/data/bulk-data-files).
- Closest prior: advocacy counts of enforcement, no outcome study found (SEARCH) — [EDGI 2026](https://envirodatagov.org/publication/making-america-polluted-again-the-trump-epas-2025-enforcement-record/); the agency disputes the decline (SEARCH) — [EPA FY2025 report](https://www.epa.gov/system/files/documents/2026-03/fy25-annual-report-enforcement-and-compliance.pdf).
- Main risk: United States only, so more likely a Brief Communication; self-reported discharge data; few federally run states.
- Editor: the June 2025 editorial on dismantling agencies and the litigation paper's stated question about administrations.

#### 8. Do countries' first Paris transparency reports match independent estimates?
- Claim to fill: "Emissions reported in the first transparency reports sum to X Gt less than independent estimates; Y of N countries are on track by their own indicators."
- Data: UNFCCC pages — blocked for me (bot check). 137 reports covering about 85% of 2020 emissions as of 30 September 2026; progress could not be assessed for 23 Parties (SEARCH) — [UNFCCC 2026 synthesis](https://unfccc.int/node/659982). Independent side OPENED: EDGAR 2025 files, 1970-2024 — [EDGAR](https://edgar.jrc.ec.europa.eu/dataset_ghg2025).
- Closest prior: a non-peer-reviewed first look (SEARCH) — [Öko-Institut 2025](https://www.oeko.de//fileadmin/oekodoc/WP-First-look-at-BTRs.pdf). No reported-versus-independent paper found (SEARCH, one query).
- Main risk: automated access to the source; land-use definitions drive most of any gap.
- Editor: the November 2025 "delivery agenda" editorial; first time developing countries report on a common format.

#### 9. How much fossil power does a unit of wind and solar actually displace?
- Claim to fill: "Each extra TWh of wind and solar displaced X TWh of fossil generation across N countries, falling to Y where demand grew fastest."
- Data OPENED: Ember monthly generation file, 30 MB — [Ember CSV](https://files.ember-energy.org/public-downloads/generation/outputs/release_generation_monthly_global.csv).
- Closest prior: annual panels with mixed answers, from near one-for-one to partial (SEARCH) — [Liddle 2024](https://www.mdpi.com/2071-1050/16/13/5319), [Karlilar Pata and Balcilar 2024](https://link.springer.com/article/10.1007/s11356-024-33324-8).
- Main risk: crowded; weather-driven monthly variation identifies only short-run displacement, which is close to mechanical.
- Editor: the 2026 PV paper names this as unclear.

#### 10. Attacks on water and energy infrastructure, measured from space
- Claim to fill: "Of N recorded attacks on dams, plants and depots in 2015-2025, X% left a detectable loss of water surface or night light lasting more than Y months, affecting Z million people."
- Data: conflict events OPENED (download links for version 26.1) — [UCDP](https://ucdp.uu.se/downloads/); water-conflict chronology — blocked (HTTP 406) — [Pacific Institute](https://www.worldwater.org/water-conflict/). Night-light and surface-water products not opened today.
- Closest prior: conflict and cropland (OPENED) — [Nature Food 2026](https://www.nature.com/articles/s43016-026-01436-8). I ran no prior-work search for this one.
- Main risk: most water infrastructure is too small to see; event text needs machine coding with no human check; highest risk on the list.
- Editor: two 2026 editorials and a World View ask for exactly this monitoring.

#### Ranking and first choice
- Rank: 1 flaring; 2 mine onset; 3 building volume; 4 tree-planting credits; 5 shipping price; 6 methane alerts; 7 US enforcement; 8 transparency reports; 9 renewables displacement; 10 infrastructure attacks. Basis: whether I opened the data today, breadth, and how close the nearest prior paper is (my judgement).
- First: flaring. All inputs are in hand, the test can be written down before running it, and a descriptive result (concentration, operator table, trend since 2022) is certain even if the pledge comparison is ambiguous.

### Inferences
- Candidates 2 and 4 have the higher Article ceiling (causal design, measured satellite outcome, contested instrument) but carry scoop risk and a data-access risk respectively; candidate 1 has the lowest execution risk and the lowest ceiling.
- Candidates 6 and 8 are blocked at the data door for an automated client; they need a person to check the portals in a browser before any work.
- Combining candidate 1 with crude and gas trade flows would move it from an actor count toward the trade-embodied genre that produced 7 of the 60 verified papers.

### Gaps
- No candidate has had a full prior-art search; each rests on one or two queries. Candidate 10 had none.
- I did not verify file downloads for THETIS-MRV, Verra boundaries, Open Buildings rasters, the Zenodo mining files or the Zero Routine Flaring endorser list.
- Blocked for me today: methanedata.unep.org and unep.org (403), unfccc.int (bot check), oecd.org (403), iucnredlist.org (403), gem.wiki (403), globalrenewableswatch.org (403), worldwater.org (406), eea.europa.eu data hub (timeout), transitionzero.org and Eurostat (429).
- The flare file's publication date and whether earlier editions carried operator names were not checked; the conversion of 166.6 bcm to tonnes of CO2 was not computed or sourced.
