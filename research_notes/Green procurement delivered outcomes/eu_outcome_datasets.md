# European datasets recording DELIVERED environmental outcomes of public procurement, and their linkability to TED/eForms contract data

Scope note: researched 2026-12-04 with web search and fetches (about 25 tool calls). Each claim below has an inline source. Items from background knowledge that I could not confirm in this session are labelled "UNVERIFIED" and appear only under Inferences or Gaps. Feasibility ratings assume a weeks-long study by a team that already holds about 12M TED awards (2012–2023 CSV) and eForms 2024–2026.

---

## Buildings: EPC / DEC registers (England & Wales, Ireland, Netherlands, Denmark, France, Germany)

### Takeaway
Only three registers have open or registration-only bulk access, address-level records and a public-building flag or obligation: England & Wales DECs, France ADEME DPE tertiaire (with its public-building display obligation) and Netherlands EP-Online. In all three, matching a certificate to a procured new build or renovation has to go through address or UPRN, buyer name and dates. None carries a contract or tender ID. Ireland's research file is anonymised. Germany has no accessible register.

### Cited Findings
**England & Wales (DEC + non-domestic EPC)**
- The current service is "Get energy performance of buildings data". It covers domestic EPCs, non-domestic EPCs and Display Energy Certificates (DECs) for public buildings, registered since 2008, for England and Wales only (Scotland has a separate register). Bulk downloads are CSV and there is a developer API. You need a GOV.UK One Login account. Content is under the Open Government Licence v3.0 "unless otherwise stated", and a separate licensing-restrictions page exists — [MHCLG service](https://get-energy-performance-data.communities.gov.uk/)
- The old epc.opendatacommunities.org guidance URL now returns HTTP 301 to the new service (observed in this session) — [redirect target](https://get-energy-performance-data.communities.gov.uk/)
- A 2024 change lets users download all certificates and recommendations as one file per certificate type — [MHCLG Digital blog, Jan 2024](https://mhclgdigital.blog.gov.uk/2024/01/29/changes-to-the-energy-performance-certificates-open-data-service)
- The GLA lists the DEC register for public buildings as covering energy use, floorspace, emissions and efficiency ratings for about 40,000 buildings over 1,000 m² in England and Wales that the public visits — [London Datastore](https://data.london.gov.uk/dataset/energy-certificates-for-public-buildings)
- One government DEC dataset on data.gov.uk is not openly licensed because it contains Royal Mail (address) IP. The DEC CSV is about 25 MB — [data.gov.uk DEC data](https://www.data.gov.uk/dataset/e7868e93-3cc5-4eb5-80ff-139001504219/display-energy-certificate-data)
- The guidance index points to a data dictionary, a licensing-restrictions page, a data-protection page and a UPRN guidance page. I did not retrieve the field lists — [guidance index](https://get-energy-performance-data.communities.gov.uk/guidance)

**France (ADEME DPE tertiaire)**
- ADEME publishes "DPE Tertiaire (depuis juillet 2021)" and an "API DPE bâtiments tertiaires" under Licence Ouverte (Etalab). Fields include the DPE number, energy class A–G, GHG class, postal address, construction date and surface. DPEs issued before 1 July 2021 are in a separate dataset — [data.gouv.fr dataset](https://www.data.gouv.fr/datasets/dpe-tertiaire-depuis-juillet-2021/); [API page](https://www.data.gouv.fr/dataservices/api-dpe-batiments-tertiaires)
- Buildings over 500 m² that are occupied by the State, a local authority or a public body and that host an ERP (public-access establishment) of categories 1–4 must display their DPE. That DPE reports actual measured energy consumption, not a conventional estimate — [data.gouv.fr API page](https://www.data.gouv.fr/dataservices/api-dpe-batiments-tertiaires)
- ADEME's note says the tertiary DPE is limited to a description of energy bills by energy and use. data.gouv.fr warns that address input errors are frequent — [ADEME technical note V2](https://data.ademe.fr/data-fair/api/v1/datasets/dpe-v2-tertiaire-2/metadata-attachments/ADEME%20-%20DPE%20-%20Note%20technique%20Opendata%20-%20V2.pdf); [data.gouv.fr post on DPE base](https://www.data.gouv.fr/en/posts/la-base-des-diagnostics-de-performance-energetique-dpe/)

**Netherlands (EP-Online, RVO)**
- EP-Online is the official national register of energy labels and energy performance calculations for utility buildings (utiliteitsgebouwen), homes, houseboats and caravans. A full file of all current labels plus daily mutation files can be downloaded by hand ("Openbare Data") or through the Public REST API (Swagger at public.ep-online.nl/swagger). The API needs an API key — [RVO manual, Feb 2025](https://www.rvo.nl/sites/default/files/2025-02/handleiding-ep-online-opvragen-van-bestanden.pdf); [terms of use](https://apikey.ep-online.nl/Home/TermsOfUse)
- The data.overheid.nl entry for the EP-Online webservice lists no open licence and restricted access. A separate RIVM "energielabels van gebouwen" layer is public domain (GIS) — [data.overheid.nl EP-Online](https://data.overheid.nl/dataset/ep-online-webservice--geregistreerde-energielabels-); [RIVM layer](https://data.overheid.nl/en/dataset/50586-energielabels-van-gebouwen)

**Ireland (SEAI BER)**
- The National BER Research Tool is an anonymised domestic BER dataset. Registration is required. data.gov.ie lists a CSV under CC BY 4.0 (August 2022) — [SEAI BER data](https://www.seai.ie/ber/support-for-ber-assessors/ber-assessment-data); [data.gov.ie](https://data.gov.ie/dataset/ber-research-tool)
- For non-domestic buildings, SEAI has a non-domestic BER dashboard and CSO publishes quarterly non-domestic BER statistics, which are not adjusted to represent the full stock — [CSO NDBER background notes](https://www.cso.ie/en/releasesandpublications/ep/p-ndber/non-domesticbuildingenergyratingsquarter22026/backgroundnotes/)

**Denmark (Energistyrelsen, EMO energy-label database)**
- The energy-label database makes building energy performance data available to the public, including public authorities. Public buildings over 250 m² must hold a valid label (labels are valid for 10 years). Energistyrelsen's own analyses use extracts of all labelled buildings (Jan 2019–Jun 2024) joined to BBR. Some labels are flagged as hidden from the public — [ens.dk document](https://ens.dk/media/7590/download); [ens.dk media](https://ens.dk/media/426/download) (from search snippets; I did not read the full PDFs)

**Germany**
- DIBt is the GEG registration office for energy certificates. Registration XML control files go to DIBt, and random samples go to the Länder for checks. Control agencies receive only the registration number, certificate type, residential/non-residential, new/existing and draw date, with no address. I found no public or research access route — [DIBt](https://dibt.de/en/we-offer/registration-of-energy-performance-certificates); [LfB BW FAQ](https://rpt.baden-wuerttemberg.de/fileadmin/RP-Internet/Tuebingen/Abteilung_2/Referat_27/_DocumentLibraries/Download/LfB_FAQ_Stichprobenkontrollen.pdf)
- A Bundestag paper on the EPBD building-energy register asks which data should be available and to whom, and leaves external access open — [BT-Drs. 21/7182](https://dserver.bundestag.de/btd/21/071/2107182.pdf)

**Prior literature**
- I found no study that links EPC/DEC outcomes to individual public tenders or contract awards. The closest work covers EPC reliability (e.g. ESRI on EPC vs actual use) — [ESRI](https://www.esri.ie/publications/are-energy-performance-certificates-a-strong-predictor-of-actual-energy-use-evidence-0)

### Inferences
- **England DEC is the best building outcome.** It is measured (operational) energy, mandatory for larger public-visited public buildings, renewed periodically, and has address/UPRN. Feasible design: (a) take TED 2012–2020 UK awards for CPV 45* works and 71* services, plus energy services 09*/50* from UK buyers (UK left TED after 2020); (b) fuzzy-match buyer name and site address in the award text to the DEC occupier address or postcode; (c) compare operational rating before and after the contract completion year. UNVERIFIED from background knowledge: DEC CSVs carry current and previous-year operational ratings, which would give a within-building panel without a separate before/after match. Check the data dictionary.
- **France.** The DPE-tertiaire display obligation for public buildings over 500 m² gives measured-consumption DPEs for public buildings. Linkage to French TED awards and DECP would run through address and commune. Buyer SIRET is not shown as a DPE field in what I read, so a building ↔ buyer join probably needs geocoding (BAN address IDs) — UNVERIFIED.
- **Netherlands.** EP-Online gives label class by address/BAG ID. Joining to TenderNed/TED renovation awards would have to go through the buyer's (municipality, school board, RVB) property addresses, which takes manual work.
- A clean "certificate of the procured building" match at scale is unlikely in any country, because no register records the contract or tender ID. Expect match rates to be modest and selective (new builds with distinctive addresses match best).

### Gaps
- Exact DEC/non-domestic field names (occupier or organisation name? UPRN coverage?) were not retrieved. See the data dictionary at get-energy-performance-data.communities.gov.uk/guidance/data-dictionary.
- I did not verify whether France's OPERAT (décret tertiaire annual consumption declarations) has public building-level open data.
- I did not verify the access procedure, licence or identifiers (BBR/CVR) for Danish EMO bulk extracts.
- I did not verify whether the SEAI non-domestic data / DEC research files include addresses (likely not, given anonymisation).

---

## Construction embodied carbon: MKI/DuboCalc, CO2 Performance Ladder, Nordic climate declarations, EPDs

### Takeaway
No open contract-level dataset of realised embodied carbon exists in what I found. The offered MKI value in Dutch tenders sits inside individual TenderNed documents and award decisions, which would need scraping, and RWS has not released aggregated realised-MKI data that I could find. The Swedish climate-declaration register is open per declaration only and is small (about 3,300 declarations). The CO2 Performance Ladder has no open machine-readable register of certified firms.

### Cited Findings
- **Rijkswaterstaat MKI.** RWS uses the MKI value, calculated with DuboCalc using shadow prices, as an EMVI/BPKV quality criterion. The "Protocol berekenen en aantonen MKI-waarde" governs calculation and monitoring. From 1 Jan 2025 bidders calculate their own bid MKI and RWS checks it, and a new format was introduced for reporting realised environmental costs. In May 2026 RWS announced a further revision of the protocol — [RWS DuboCalc](https://www.rijkswaterstaat.nl/zakelijk/zakendoen-met-rijkswaterstaat/inkoopbeleid/duurzaam-inkopen/dubocalc); [RWS news Dec 2024](https://www.rijkswaterstaat.nl/nieuws/archief/2024/12/aanpassingen-in-protocol-berekenen-en-aantonen-mki-waarde); [RWS news May 2026](https://www.rijkswaterstaat.nl/nieuws/archief/2026/05/ontwikkelingen-duurzaamheidsinstrumenten-mki-protocol-en-a2-weegset)
- RWS publishes a handbook for "gunnen met MKI" (awarding on MKI) for asphalt (GWW) — [RWS handleiding](https://open.rijkswaterstaat.nl/publish/pages/4512/handleiding-gunnen-met-mki-gvo-asfalt-v1.pdf)
- Tender documents with MKI requirements are publicly downloadable from the TenderNed publication API (papi), e.g. — [TenderNed doc](https://www.tenderned.nl/papi/tenderned-rs-tns/v2/publicaties/414059/documenten/7475004/content)
- **CO2 Performance Ladder (SKAO).** More than 5,000 organisations were certified in 2022. Each is audited yearly by an accredited certifying body. Higher ladder levels earn a larger fictitious award discount. Impact reports include an "Overzicht certificaathouders" (overview of certificate holders) as a PDF section. I found no open CSV or API — [Impactverslag 2022](https://www.co2-prestatieladder.nl/app/uploads/2025/06/Impactverslag-CO2-Prestatieladder-2022-DEF.pdf); [Impactverslag 2023](https://co2-prestatieladder.nl/app/uploads/2024/12/Impactverslag-2023.pdf); [Practical guide for public bodies](https://www.co2-prestatieladder.nl/app/uploads/2024/12/Praktische-Gids-voor-overheden.pdf)
- SKAO has access only to anonymised data for its annual measures-list update. This suggests firm-level emissions are not published centrally — [Maatregellijst onderzoek 2023](https://co2-prestatieladder.nl/app/uploads/2024/12/Maatregellijst-Onderzoek-2023.pdf)
- Individual certificates (firm, level, validity) appear as PDFs, e.g. an RVO level-4 certificate valid to 2028 — [RVO certificate](https://www.rvo.nl/sites/default/files/2026-03/CO2_2265964_NL_2025_certificaat%20niveau%204%20tm%202028.pdf)
- **Sweden, Boverket climate declarations (since 2022).** Boverket must keep the register under SFS 2021:789. As of the latest statistics page, 3,274 declarations were registered, 1,509 of them in 2025, and 405 were selected for supervision. The open data are annual statistics plus lookup of individual declarations. Reuse is allowed with attribution to Boverket. The separate climate database has about 200 generic resources via a JSON/XML API — [Boverket open data, climate declarations](https://www.boverket.se/sv/om-boverket/oppna-data/klimatdeklarationer/); [statistics](https://www.boverket.se/sv/klimatdeklaration/om-klimatdeklaration/statistik/); [SFS 2021:789](https://data.riksdagen.se/dokument/sfs-2021-789.text)
- **Denmark BR18 LCA.** Limits are phased in kg CO2e/m²/yr (7.5 in 2025 for apartments and offices), plus a separate 1.5 kg limit for A4–A5. BR18 generic data were built from ÖKOBAUDAT 2020 II. I found no open building-level results database — [Executive order 2025/271](https://www.retsinformation.dk/eli/lta/2025/271/dan/pdf); [AAU BUILD 2023:16](https://vbn.aau.dk/ws/portalfiles/portal/738580344/Udvikling_af_dansk_generisk_LCA-data.pdf)

### Inferences
- **MKI is the most promising embodied-carbon outcome conceptually.** It is a contractual, verified, project-specific number tied to a specific tender (the TenderNed publication ID, which can be cross-walked to the TED notice). But the offered MKI is not in structured notice data. You would have to scrape award documents or Nota van Inlichtingen/PV, and realised MKI after delivery is reported to RWS but not published. Feasibility for weeks: low-medium, and only for "offered" MKI, which is a bid outcome, not a delivered one.
- **CO2 Ladder is a supplier-attribute outcome, not a delivered-contract outcome.** It could be scraped from certifying-body registers (Kiwa, DNV, etc.) and matched to winner names. It cannot measure what a buyer received.
- **Boverket declarations** cover new buildings with building permits applied for from 2022, attributed to the developer (byggherre). Municipal housing companies and regions would show up as developers, but N is small and a contract-to-declaration link would require matching the property designation to the tender. Low feasibility.

### Gaps
- I did not verify whether Boverket provides bulk export or only single lookup (the page text was too long to parse). The fields (byggherre, fastighetsbeteckning, kg CO2e/m²) are unverified.
- I did not research Norway (Statsbygg, Nye Veier climate budgets, TEK17 §17 climate declarations), Finland's 2025/26 climate declaration, or EPD databases (EPD-Norge, ECO Platform, ÖKOBAUDAT). EPD databases are product-level, not contract-level, so they are unlikely to give delivered outcomes.
- I found no RWS or ProRail open dataset of realised MKI per contract.

---

## Vehicles: registers with public-authority owners, bus fleets, EAFO

### Takeaway
Open national vehicle data (RDW NL, Traficom FI) omit the owner. Owner-linked data need paid or contracted access (Norway Statens vegvesen API with Maskinporten; Finland Traficom batch extraction) or researcher microdata (CBS NL). Zero-emission bus fleet data exist at national and PTA level (CROW NL, FRIDA SE, EAFO/Eurostat by country). The Dutch case, where concessions are the procurement unit and ZE shares are monitored per concession, is the most linkable to tender outcomes.

### Cited Findings
- **Netherlands RDW.** Open data are free and unrestricted (e.g. the subcategory dataset is CC-0). The full Basisregistratie Voertuigen is not open, and I saw no owner field in the open datasets. A CBS microdata set describes vehicles including owner details — [data.overheid.nl RDW subcategory](https://data.overheid.nl/dataset/12735-open-data-rdw--gekentekende-voertuigen-subcategorie-voertuig); [BRV](https://data.overheid.nl/dataset/basisregistratie-voertuigen---rdw); [CBS microdata](https://data.overheid.nl/dataset/cbs-microdata-0b01e410803d6f01)
- **Norway Statens vegvesen.** There are two APIs: technical data without the owner, and an owner API that returns owner name and address, or a vehicle list by organisation number. The owner API needs an agreement, Maskinporten authentication, accepted terms and a paid quota (search snippet: 5,000 vehicles/day for NOK 2,640/month, not confirmed on the page). Data may not be used to build a historical register. A vehicle-events API exists — [vegvesen.no owner API](https://www.vegvesen.no/kjoretoy/kjop-og-salg/kjoretoyopplysninger/api-er-for-tekniske-kjoretoyopplysninger/api-for-tekniske-kjoretoyopplysninger-med-eierinformasjon/); [data.norge.no](https://data.norge.no/en/datasets/1b4d8a57-008a-4988-803a-fde4a024eae5/kjoretoyopplysninger)
- **Finland Traficom.** Vehicle open data (registration, approval and technical data for all vehicles in traffic use) is a ZIP-CSV under CC BY 4.0, anonymised, with no personal data. Batch extraction from the Transport Register is paid: EUR 6,875 start-up plus EUR 330 per update, 4 updates/year — [avoindata.fi](https://avoindata.fi/data/en/dataset/ajoneuvojen-avoin-data/resource/00041d67-966e-48cf-a720-255faf09d55c); [Traficom FAQ](https://tieto.traficom.fi/files/media/file/Avoin%20Data%20Usein%20Kysytyimm%C3%A4t%20Kysymykset.pdf); [Traficom data extraction](https://traficom.fi/en/about-traficom/tietojen-luovutus/data-extraction-transport-register)
- **Netherlands ZE buses.** Under BAZEB, all new public transport buses from 2025 must be zero-emission, and all of the roughly 5,000 PT buses by 2030. As of 1 April 2026 there were 2,867 ZE PT buses, a 53% share — [Tweede Kamer document 2026D40190](https://www.tweedekamer.nl/downloads/document?id=2026D40190). CROW reports 850 ZE buses added in 2025 and e-buses covering 26% of km — [Sustainable Bus](https://www.sustainable-bus.com/news/netherlands-zero-emission-buses-2025/). The numbers differ by scope (PT buses vs all, fleet vs km).
- RVO also monitors ZE in closed-group bus transport and in municipally contracted "doelgroepenvervoer" (target-group transport) — [RVO monitor besloten vervoer June 2025](https://www.rvo.nl/sites/default/files/2025-07/Bussen_Besloten_Vervoer__RVO_Monitor_juni2025.pdf); [RVO Monitor Doelgroepenvervoer 2024](https://www.rvo.nl/sites/default/files/2025-10/Monitor%20Doelgroepenvervoer%202024.pdf)
- Concessions set ZE as a hard requirement. For example, the Utrecht Binnen concession, starting 14 Dec 2025, requires 100% ZE by 2028 — [Rechtspraak CBb](https://www.rechtspraak.nl/Organisatie-en-contact/Organisatie/College-van-Beroep-voor-het-bedrijfsleven/Nieuws/Paginas/Concessie-Utrecht-Binnen-voor-tram-en-bus-blijft-overeind.aspx)
- **Sweden.** FRIDA is the vehicle database used by most Svensk Kollektivtrafik members and the regional PTAs (RKM). As of May 2026, 21% of PT buses (more than 2,200) were electric, up 900 in a year — [Svensk Kollektivtrafik press release](https://via.tt.se/pressmeddelande/4376204/fler-elbussar-och-okad-andel-fornybara-branslen-i-kollektivtrafiken?publisherId=3235461). Trafikanalys counts 14,528 buses in traffic at end-2025 (16% electric), and 43% of the more than 2,000 new 2025 registrations were electric — [Trafikanalys Fordon 2025](https://www.trafa.se/globalassets/statistik/vagtrafik/fordon/2026/fordon-2025.pdf). Trafikanalys also publishes vehicles by county and municipality — [Fordon i län och kommuner 2025](https://www.trafa.se/globalassets/statistik/vagtrafik/fordon/2026/fordon-i-lan-och-kommuner-2025.pdf)
- **EAFO / EU level.** EAFO tracks new alternative-fuel bus registrations (M2/M3) by country, with revisions. The latest update seen was 16 April 2026 — [EAFO data update](https://alternative-fuels-observatory.ec.europa.eu/general-information/news/eafo-data-update-16-april-2026). ICCT puts ZE buses and coaches at 24.2% of EU registrations in Q1 2026 (2,732 vehicles) — [Sustainable Bus/ICCT](https://www.sustainable-bus.com/news/eu-zero-emission-bus-registrations-24-percent-market-q1-2026/). T&E reports 6 in 10 new EU city buses in 2025 were ZE, with 100% in BG, DK, EE, LV and SI — [Sustainable Bus/T&E](https://www.sustainable-bus.com/news/electric-buses-city-2025-europe-transport-environment/). Eurostat has road_eqr_zev — [Eurostat news](https://ec.europa.eu/eurostat/de/web/products-eurostat-news/-/ddn-20250114-1)

### Inferences
- **Best vehicle design.** The team's eForms already carry CVD vehicle counts, which is the purchased outcome at notice level. External registers add little unless they verify delivery. A feasible delivered-outcome add-on is the Dutch PT concessions (about 30–40 concessions, each a TED notice). Join the CROW per-concession ZE fleet shares (UNVERIFIED that CROW publishes these per concession; the annual "Zero emissie busvervoer – stand van zaken" report historically had concession tables) to the concession award notice (bids, award criteria). N is small, but outcomes are delivered, and the concession start and ZE share are observable.
- **Sweden FRIDA** could do the same per RKM and traffic contract, but access is via Svensk Kollektivtrafik (UNVERIFIED whether researchers can get contract-level extracts).
- **Owner-type registers** (NO/FI paid; NL via CBS remote access) would allow "vehicles owned by municipality X" panels. NO terms forbid building historical registers, and access costs and lead times (Maskinporten, CBS authorisation) likely exceed a weeks-scale window.

### Gaps
- I did not check whether RDW open data include a lease/owner-type flag ("tenaamstelling" type).
- I did not research ZeEUS or CHIPS (EU projects), the UK DfT bus statistics by operator, or Germany's KBA/BMV e-bus funding lists.
- FRIDA access terms are unknown.

---

## Electricity: guarantees of origin, public energy consumption

### Takeaway
Not researched in depth within the tool budget. I found no source showing public-buyer-level GO cancellation data that is open and linkable.

### Cited Findings
- (None retrieved this session.)

### Inferences
- National GO registries (e.g. AIB members) record cancellations by account holder, but public release by consumer is unlikely. UNVERIFIED.

### Gaps
- GO registries (AIB, Vertogas, Grexel/Finextra), municipal energy statistics (Enova/SSB Norway, KOMMUNAL energy data Sweden "Energimyndigheten kommunal energistatistik"), and UK public-sector energy (DEC electricity kWh is the nearest proxy, see Buildings) all need follow-up.

---

## Food: organic share in public catering (France EGalim / ma cantine; Denmark organic label)

### Takeaway
France's ma cantine data are the strongest delivered-outcome dataset found. They give annual, site-level declared purchases (% organic, % EGalim "durable et de qualité") keyed by SIRET/SIREN of the responsible public entity, open on data.gouv.fr. That identifier can be joined directly to buyer SIRETs in French procurement data. Denmark's Organic Eating Label gives tiered organic shares for about 3,500 eateries, most of them public, but I found no open per-site list.

### Cited Findings
- **France.** "Résultats de campagnes de télédéclaration des cantines" holds annual declared purchase balances (organic % and EGalim %). Only valid declarations are published: purchases filled in, canteen identified by SIRET or SIREN, outliers excluded. Updated regularly (last noted 2 March 2026) — [data.gouv.fr dataset](https://www.data.gouv.fr/datasets/resultats-de-campagnes-de-teledeclaration-des-cantines); [informations tab](https://www.data.gouv.fr/datasets/resultats-de-campagnes-de-teledeclaration-des-cantines/informations)
- Managers must enter the SIRET of the entity responsible for the canteen. If a public school delegates catering to a private firm, the school's SIRET is used. A consolidation with INSEE is in progress because of errors — [data.gouv.fr dataset](https://www.data.gouv.fr/fr/datasets/resultats-de-campagnes-de-teledeclaration-des-cantines)
- From 2024 data onward, statistics are per site: a central kitchen's declaration is split across its satellite canteens — same source.
- The 2021 data lack canteen characteristics (sector, production type, management mode). Users report that the open-data organic and EGalim ratios differ from those shown on ma-cantine.fr — [data.gouv.fr search summary/discussions](https://www.data.gouv.fr/datasets/resultats-de-campagnes-de-teledeclaration-des-cantines/discussions)
- The companion "Registre national des cantines" (DGAL) describes the establishments. The API ma cantine gives aggregated statistics by year and territory — [Registre](https://www.data.gouv.fr/datasets/registre-national-des-cantines); [API ma cantine](https://www.data.gouv.fr/dataservices/api-ma-cantine)
- National 2025 purchases (2026 campaign): 31.1% durable and quality products, including 12.1% organic. The next campaign, on 2026 purchases, runs 13 Jan–31 Mar 2027 — [agriculture.gouv.fr](https://agriculture.gouv.fr/teledeclaration-sur-ma-cantine-en-2026-maintien-du-mode-simplifie-et-nouvel-eclairage-sur-lorigine); [Pleinchamp](https://www.pleinchamp.com/actualite/en-2025-31-de-produits-durables-et-de-qualite-dont-12-de-produits-bio-a-la-cantine)
- About 44% of declaring canteens met the 20% organic target (2025 statistical report) — [EGalim 2025 bilan](https://ma-cantine.agriculture.gouv.fr/static/documents/rapport-bilan-statistique-EGALIM_2025.pdf)
- **Denmark.** The Organic Eating Label (Det Økologiske Spisemærke) has three tiers: bronze 30–60%, silver 60–90% and gold 90–100% organic — [Fødevarestyrelsen guidance Feb 2026](https://foedevarestyrelsen.dk/Media/639063941313773198/Endelig%20Vejledning%20om%20%C3%B8kologisk%20stork%C3%B8kkendrift%20februar%202026.pdf). About 3,500 eateries held it in 2023. At end-2019, public authorities accounted for three in four labelled eateries — [Danmarks Statistik](https://www.dst.dk/da/Statistik/nyt/NytHtml?cid=31962); [DST nyt](https://dst.dk/nytpdf/47048)

### Inferences
- **High feasibility (FR).** Join the ma cantine SIRET (or its SIREN, the first 9 digits) to the buyer SIRET in French DECP/TED award data for CPV 55520000 (catering), 55523100 (school meals), 15* (food products) and 55321000 (meal preparation). Outcome: declared % organic / % EGalim in year t+1 for buyers whose catering or food contracts were awarded in year t, with the number of bids and the green or "circuits courts" criteria as treatment. The SIRET-of-responsible-entity rule means outsourced canteens are attributed to the public buyer, which is what you need for buyer-level linkage. UNVERIFIED but standard: French DECP has the buyer SIRET as acheteur.id, and TED notices for French buyers often include SIRET in the national registration number field.
- Caveats: the outcome is self-declared, not audited; coverage selects on declaring canteens; and the shift to per-site attribution from 2024 makes the series inconsistent.
- **Denmark.** The tier gives a banded organic share per kitchen. Linking needs CVR/P-number matching to Danish buyer IDs in TED, and the list itself is not open (StatBank oeko77 gives only aggregates).

### Gaps
- I could not view the exact column schema (year, SIRET, value_bio_ht, value_total_ht?). See the "schéma de données" resource on data.gouv.fr.
- I did not check whether Fødevarestyrelsen publishes a downloadable holder list with CVR/P-numbers.
- I did not research the Copenhagen House of Food series or Italy's CAM ristorazione monitoring.

---

## Other: EU Ecolabel / energy labels / TCO / GPP monitoring / Procura+

### Takeaway
I found no open dataset recording the eco-label or energy class of products actually delivered under public contracts. EU-level GPP monitoring measures uptake of green criteria in notices, not delivered outcomes.

### Cited Findings
- A Commission report (Oct 2025) finds uneven GPP uptake. About one fifth of above-threshold contracts are classified as green, and more than half of 2022–2025 contracts were awarded on lowest price alone — [Carbon Pulse](https://carbon-pulse.com/445357/); [HealthManagement](https://healthmanagement.org/c/hospital/news/making-eu-procurement-a-driver-of-climate-action)
- Commentators note that new EU data platforms cannot show whether GPP reduces emissions, and call for binding guidance on the eForms environmental tags — [IISD deep dive](https://www.iisd.org/articles/deep-dive/europes-sustainable-public-procurement-data) (via search summary; not fetched)
- Romania's 2025 PNAE GPP monitoring tracks uptake of green criteria as percentages — [Green Forum interview](https://green-forum.ec.europa.eu/news/interview-miruna-bohaltea-2025-07-14_en)

### Inferences
- For products, the realistic "delivered" proxy is supplier-side: winner holds EU Ecolabel or TCO licences, matched by winner name. That is a supplier attribute, not a delivered product. The EU Ecolabel ECAT catalogue lists licence holders (UNVERIFIED access format).

### Gaps
- I did not retrieve Procura+ impact calculator outputs, the TCO Certified product database export terms, EPREL (energy-label registry) public API scope, or EU Ecolabel ECAT bulk export.

---

## Cross-cutting: inventory and feasibility ranking for a weeks-scale study

### Takeaway
The quickest credible delivered-outcome link is **France ma cantine × French procurement (SIRET join)**. Next are **England & Wales DEC × UK TED awards 2012–2020 (address/UPRN + buyer name)** and **Dutch ZE bus share per concession × concession award notices**. Embodied carbon (MKI, climate declarations) and owner-linked vehicle registers are not feasible at scale in weeks.

### Cited Findings
| Dataset | URL | Access | Coverage | Unit | Link keys to notices | Size | Feasibility (weeks) |
|---|---|---|---|---|---|---|---|
| ma cantine télédéclarations | [data.gouv.fr](https://www.data.gouv.fr/datasets/resultats-de-campagnes-de-teledeclaration-des-cantines) | Open (Etalab), bulk + aggregated API | FR, purchases 2021–2025 | canteen/site × year | SIRET/SIREN of responsible public entity | tens of thousands of declarations/yr (exact N unverified) | **High** |
| E&W DEC + non-dom EPC | [MHCLG](https://get-energy-performance-data.communities.gov.uk/) | Free, GOV.UK One Login; OGL v3 with address-licence caveats; CSV + API | E&W, 2008– | building certificate | address, postcode, UPRN (no contract ID) | ~40k DEC buildings >1,000 m² ([GLA](https://data.london.gov.uk/dataset/energy-certificates-for-public-buildings)) | **Medium-high** |
| ADEME DPE tertiaire | [data.gouv.fr](https://www.data.gouv.fr/datasets/dpe-tertiaire-depuis-juillet-2021/) | Open (Etalab), bulk + API | FR, Jul 2021– (older set separate) | certificate | address (error-prone), date | not retrieved | Medium |
| EP-Online | [RVO](https://www.rvo.nl/sites/default/files/2025-02/handleiding-ep-online-opvragen-van-bestanden.pdf) | Free with API key; no open licence listed | NL | label | address / BAG | not retrieved | Medium |
| SEAI BER research tool | [SEAI](https://www.seai.ie/ber/support-for-ber-assessors/ber-assessment-data) | Registration, CC BY 4.0 | IE, domestic | anonymised record | none (anonymised) | not retrieved | Low |
| DK EMO energy labels | [ens.dk](https://ens.dk/media/7590/download) | Public lookup; bulk by request | DK | label | address/BBR (unverified) | not retrieved | Low-medium |
| DE Energieausweis (DIBt) | [DIBt](https://dibt.de/en/we-offer/registration-of-energy-performance-certificates) | No public/research access found | DE | — | — | — | Not feasible |
| RWS MKI in tenders | [RWS](https://www.rijkswaterstaat.nl/zakelijk/zakendoen-met-rijkswaterstaat/inkoopbeleid/duurzaam-inkopen/dubocalc) | Scrape TenderNed docs; realised MKI not public | NL GWW | tender/bid | TenderNed ID ↔ TED | unknown | Low-medium (bid-side only) |
| CO2 Performance Ladder | [SKAO impact report](https://co2-prestatieladder.nl/app/uploads/2024/12/Impactverslag-2023.pdf) | No open register; PDFs / CB registers | NL/BE | certified firm × level | winner name/KvK | >5,000 firms | Medium (supplier attribute) |
| Boverket klimatdeklaration | [Boverket](https://www.boverket.se/sv/om-boverket/oppna-data/klimatdeklarationer/) | Open stats + single lookup | SE, 2022– | building declaration | developer / property ID | 3,274 declarations | Low |
| RDW open data | [data.overheid.nl](https://data.overheid.nl/dataset/11441-open-data-rdw--gekentekende-voertuigen) | Open CC-0, no owner | NL | vehicle | none to buyer | ~all NL vehicles | Low (for linkage) |
| Statens vegvesen owner API | [vegvesen.no](https://www.vegvesen.no/kjoretoy/kjop-og-salg/kjoretoyopplysninger/api-er-for-tekniske-kjoretoyopplysninger/api-for-tekniske-kjoretoyopplysninger-med-eierinformasjon/) | Agreement + Maskinporten + fee; no historical register | NO | vehicle/owner | org. number = buyer ID | — | Low (time/cost) |
| Traficom | [avoindata.fi](https://avoindata.fi/data/en/dataset/ajoneuvojen-avoin-data/resource/00041d67-966e-48cf-a720-255faf09d55c) | Open (no owner); paid batch EUR 6,875 + 330/update | FI | vehicle | none open | ~5.2M rows (one listing) | Low |
| NL ZE PT bus (CROW/BAZEB) | [Tweede Kamer](https://www.tweedekamer.nl/downloads/document?id=2026D40190) | Reports (per-concession tables unverified) | NL | concession/fleet | concession ↔ TED award | ~5,000 buses | Medium |
| SE FRIDA (Svensk Kollektivtrafik) | [press release](https://via.tt.se/pressmeddelande/4376204/fler-elbussar-och-okad-andel-fornybara-branslen-i-kollektivtrafiken?publisherId=3235461) | Member database; access unknown | SE | vehicle × PTA contract | RKM / traffic contract | >2,200 e-buses | Low-medium |
| EAFO / Eurostat road_eqr_zev | [EAFO](https://alternative-fuels-observatory.ec.europa.eu/general-information/news/eafo-data-update-16-april-2026) | Open | EU27+ | country × period | country only | — | Low (aggregate only) |
| DK Organic Eating Label | [DST](https://www.dst.dk/da/Statistik/nyt/NytHtml?cid=31962) | Aggregates open; list unverified | DK | eatery tier | CVR (unverified) | ~3,500 | Low-medium |

### Inferences
- For "an outcome that responds to competition or green criteria", French catering is the cleanest because three things line up. (a) Buyers repeatedly tender food and catering on TED/DECP with varying numbers of bids and award criteria. (b) The outcome is annual and buyer-identified. (c) There is a policy shock: the EGalim targets (50% quality/durable incl. 20% organic) applied from 2022, according to the EGalim law (UNVERIFIED date in this session).
- The DEC route gives measured energy, but it is limited to the UK pre-2021 TED window and suffers address-matching attrition.

### Gaps
- I found no academic paper that already links these outcome datasets to TED/DECP at contract level. This is a potential contribution, but the absence should be rechecked in Scopus or Google Scholar.
- Electricity (GOs), ICT (TCO), EU Ecolabel/EPREL and Norway/Finland construction climate data remain unresearched because of the tool budget.
