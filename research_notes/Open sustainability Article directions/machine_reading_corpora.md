# Machine reading of public sustainability corpora with existing ground truth: what is open, what is done, what is left

Accessed 2026-12-05. Every fact carries one of two labels:

- **[OPENED]** I loaded the page or API response myself in this session and read the property there.
- **[SEARCH]** search-engine summary only; not verified on the source page.

Where I rely on background knowledge that I neither opened nor searched, I say **[UNVERIFIED RECALL]** and keep it out of the Cited Findings.

Access method: plain `curl` with its default user agent, plus web search. Where a site answered with a bot check, a login wall or an error, I recorded that and did not retry by other means. "Not opened" below means "not opened by me with this client"; it is not a statement that the site is closed to a person with a browser.

Working assumptions for size and cost (mine, not from any source): 1 page ≈ 3,000 characters ≈ 700 tokens. Model prices were not checked; costs are given as token counts so the reader can apply a current price.

---

## Key Question 1: Which large public corpora exist and are downloadable in bulk or through open APIs?

### Takeaway
Seventeen corpora or registers opened for me with a size or an access route readable on the page, and nine of them answered an anonymous API call directly (World Bank, Climate Policy Radar stocktake data, ResourceContracts, CBD, OpenAlex, GCF, NSF, UKRI, CDP); the strongest are the World Bank document API (625,415 documents with plain-text endpoints), the CBD clearing-house API, ResourceContracts, the WTO Environmental Database, ECOLEX, ParlaMint, BIS speeches and the ungated Climate Policy Radar stocktake dataset. Five headline corpora in the brief did not open for me (UNFCCC, FAOLEX, SEC EDGAR, the EEA industrial registry, the ESEF filings index), and Climate Policy Radar's full corpus sits behind a Hugging Face login, so by the brief's rule it does not count as open.

### Cited Findings

**A. Opened, with a size or an access route read**

| Corpus | Publisher | Size read | Languages read | Bulk route read | Licence read |
|---|---|---|---|---|---|
| Documents & Reports | World Bank | 625,415 documents in all | per-document `lang` field | JSON API, no key; each record has `pdfurl` and `txturl` | not read |
| Global Stocktake open data | Climate Policy Radar | 1,578,645 text blocks; 229 MB parquet | card tag `en`; has `translated` and `document_languages` fields | Hugging Face, ungated; `full_text.parquet`, `metadata.csv` | card text says CC BY 4.0 |
| ResourceContracts | NRGI and partners | 5,125 contracts | first 100 listed: en 42, es 30, fr 24, pt 4 | JSON API, no key; per-page text, PDF links, annotations | not read |
| CBD clearing-house index | CBD Secretariat | 107,560 indexed records | titles carried in 6 UN languages | Solr-style JSON API, no key | not read |
| Environmental Database (EDB) | WTO Secretariat | 11,187 notifications; 24,492 measures; 17,592 TPR entries | not read | Excel/CSV export from search; yearly sheets 2009–2016 | not read |
| ECOLEX | IUCN, UNEP, FAO | legislation 198,559; treaties 2,182; treaty decisions 16,715; jurisprudence 3,711; literature 40,676 | site in EN/FR/ES | web search only; no bulk route read | "User Agreement" exists; not read |
| ParlaMint 5.0 | CLARIN.SI | 8,073,406 utterances; 1.23 billion words; 29 countries; mostly 2015 to mid-2022 | 29 listed | repository download | not read |
| Central bankers' speeches | BIS | all speeches since 1996 in one 124 MB file | not read | direct download; `gingado` library | non-commercial use, BIS terms |
| OpenAlex | OpenAlex | 297,881,933 works | not read | API answered without a key; response carries a `cost_usd` field | not read |
| Company accounts data | UK Companies House | daily and monthly ZIPs of filed accounts | English (not read) | free ZIP download; iXBRL/XBRL | "free of charge" |
| GCF projects | Green Climate Fund | 394 projects | not read | JSON API, no key | not read |
| TREND | Laval University (Morin) | 775 trade agreements, about 300 provision types (already coded) | not read | dataset and codebook download | not read |
| NSF awards | US NSF | not read | English | JSON API with `abstractText` | not read |
| Gateway to Research | UKRI | not read | English | XML API with `abstractText` | not read |
| ECHO | US EPA | national datasets by programme | English | bulk downloads page | not read |
| CDP open data portal | CDP | at least 400 data assets | not read | Socrata API | not read |
| EUR-Lex / Cellar | EU Publications Office | not read | all EU languages (not read) | SPARQL endpoint and REST API open; data dump and web service need EU Login | "free of charge, subject to copyright conditions" |

- World Bank document counts by type: Environmental Assessment 18,564; Resettlement Plan 7,648; Implementation Completion and Results Report 8,630; ICR Review 7,899; Implementation Status and Results Report 60,092; Project Appraisal Document 7,012; Environmental and Social Management Plan 3,537; Procurement Plan 144,934. [OPENED] — [World Bank WDS API](https://search.worldbank.org/api/v3/wds?format=json&rows=0&docty_exact=Environmental+Assessment)
- World Bank Environmental Assessments by language: English 12,429; French 2,710; Spanish 1,595. Top countries: China 1,823; India 1,321; Viet Nam 943. [OPENED] — [World Bank WDS API](https://search.worldbank.org/api/v3/wds?format=json&rows=0&docty_exact=Environmental+Assessment&fct=count_exact)
- A sample World Bank plain-text file opened (886 kB, a French-language impact notice dated November 2026). Twelve further Environmental Assessment text files ranged from 42 kB to 720 kB, mean about 272 kB. [OPENED] — [sample text file](https://documents.worldbank.org/curated/en/099120426122535470/text/P172769-4672a112-0b26-421e-bc71-0af3f380e24a.txt)
- World Bank Projects API lists 22,729 projects. The project record I opened had no coordinates or safeguard-category field. [OPENED] — [World Bank Projects API](https://search.worldbank.org/api/v2/projects?format=json&rows=1)
- Climate Policy Radar stocktake dataset: card describes document metadata plus parsed full text for sources relevant to the first Global Stocktake. [OPENED] — [Hugging Face dataset card](https://huggingface.co/datasets/ClimatePolicyRadar/global-stocktake-documents)
- ResourceContracts: list endpoint returns `total: 5125`; annotation endpoint returns category, cluster, page number and bounding box for each annotation; text endpoint returns per-page text and a PDF link. Years in the first 100 records run 1990–2017. [OPENED] — [ResourceContracts API](https://api.resourcecontracts.org/contracts?per_page=1)
- CBD index, production realm only: 4,015 national targets under the Kunming-Montreal framework from 176 governments; 149 seventh national reports; 9,495 seventh-report indicator-data records; 470 NBSAP records across 195 governments; 190 sixth national reports. The index also holds a small training realm (21 targets), which must be filtered out. [OPENED] — [CBD API](https://api.cbd.int/api/v2013/index/select?q=schema_s:nationalTarget7&rows=0&wt=json)
- WTO EDB: covers all environment-related notifications and environmental measures mentioned in Trade Policy Reviews; data since 2017 downloadable in Excel or CSV through search. [OPENED] — [WTO EDB](https://edb.wto.org/); [EDB documents](https://edb.wto.org/documents)
- ECOLEX record counts as listed above. [OPENED] — [ECOLEX results page](https://www.ecolex.org/result/?type=legislation)
- ParlaMint 5.0 size, countries and period as listed above. [OPENED] — [CLARIN.SI record](https://www.clarin.si/repository/xmlui/handle/11356/2004)
- BIS: "pre-compiled full text extract of the speeches delivered by central bankers since 1996"; last updated 1 Oct 2026; non-commercial use. [OPENED] — [BIS download page](https://www.bis.org/cbspeeches/download.htm)
- OpenAlex works count and the `cost_usd: 0.0001` field in the response. [OPENED] — [OpenAlex API](https://api.openalex.org/works?per-page=1)
- Companies House: "free downloadable ZIP file" of accounts filed electronically, in iXBRL, XBRL or zipped iXBRL. [OPENED] — [Companies House accounts data](https://download.companieshouse.gov.uk/en_accountsdata.html)
- GCF API: 394 project records with fields including `LifeTimeCO2`, `DirectBeneficiaries`, `RiskCategory`, `Disbursements`, `Status`. [OPENED] — [GCF API](https://api.gcfund.org/v1/projects)
- TREND: "nearly 300 different types of environmental provisions in 775 trade agreements", updated 2022, built on DESTA agreement texts. [OPENED] — [TREND page](https://www.chaire-epi.ulaval.ca/en/trend)
- CDP portal: categories include "Full cities public datasets" (37 assets) and "Full states and regions public datasets" (15); newest asset "2026 GCoM Cities Public Data Separated by Question". The only company-level asset among 400 was "French Companies 2011 CDP Data". [OPENED] — [CDP open data API](https://data.cdp.net/api/views.json?limit=400)
- EUR-Lex: bulk data dump of legal acts in force "per language" needs an EU Login account; the web service is for registered users; Cellar SPARQL and REST are described as directly accessible. [OPENED] — [EUR-Lex reuse page](https://eur-lex.europa.eu/content/help/data-reuse/reuse-contents-eurlex-details.html)
- NSF and UKRI award APIs returned abstracts without a key. [OPENED] — [NSF API](https://api.nsf.gov/services/v1/awards.json?keyword=climate&rpp=1); [UKRI GtR API](https://gtr.ukri.org/api/projects?s=1)
- ECHO lists bulk national downloads by data system (air, NPDES water, hazardous waste, enforcement). [OPENED] — [ECHO data downloads](https://echo.epa.gov/tools/data-downloads)

**B. Opened as a landing page only (no bulk route or size read)**

- Climate Change Laws of the World: "Search over 9000 climate laws, policies and UNFCCC submissions"; "over 196 countries, territories, and the European Union". [OPENED] — [CCLW](https://climate-laws.org/)
- CCLW "records over 1,500 climate laws, including 75 climate framework laws across 69 countries" as of October 2025. [SEARCH] — [LSE Grantham](https://www.lse.ac.uk/granthaminstitute/news/how-climate-laws-create-impact/). The two CCLW figures count different things (laws only versus laws, policies and submissions); I did not reconcile them.
- Sabin Center Climate Litigation Database: "more than 3,000 cases". [OPENED] — [Climate Litigation Database](https://www.climatecasechart.com/). It holds "over 15,000 case documents", and downloads come with Sabin metadata, labels and summaries. [SEARCH] — [Sabin Center relaunch note](https://climate.law.columbia.edu/news/sabin-center-and-climate-policy-radar-relaunch-climate-litigation-database)
- GEF project database, GEF IEO "Data & Ratings" (an interactive dashboard), ADB projects, EIB public register, IFC disclosure portal, EITI open data, IATI datastore, Land Matrix, IEADB, EDIT investment-treaty database, Climate Policy Database, CORDIS datalab, UK modern slavery statement registry, PADDDtracker: each page loaded; I read no document counts or bulk routes. [OPENED] — [GEF](https://www.thegef.org/projects-operations/database); [GEF IEO](https://www.gefieo.org/en/data-rating); [ADB](https://www.adb.org/projects); [EIB](https://www.eib.org/en/registers/all/index.htm); [IFC](https://disclosures.ifc.org/); [EITI](https://eiti.org/open-data); [Land Matrix](https://landmatrix.org/); [IEADB](https://www.iea.ulaval.ca/en); [EDIT](https://edit.wti.org/); [Climate Policy Database](https://climatepolicydatabase.org/); [CORDIS](https://cordis.europa.eu/datalab); [UK registry](https://modern-slavery-statement-registry.service.gov.uk/); [PADDDtracker](https://www.padddtracker.org/)
- Accountability Console (now "Accountability Toolkit"): complaint list, complaint map, "Remedy Data", document search; the page shows "Register / Login". [OPENED] — [Accountability Console](https://accountabilityconsole.com/). About 1,600 cases (2023), 27 mechanisms, with detailed filtering reserved for registered users. [SEARCH] — [Accountability Counsel](https://www.accountabilitycounsel.org/blog/introducing-the-accountability-console-a-database-of-human-rights-and-environmental-grievances)

**C. Not open, or not opened by me**

| Corpus | What happened | Consequence |
|---|---|---|
| Climate Policy Radar full corpus | Hugging Face flag `gated: auto`; the dataset card returned "Access … is restricted. You must have access to it and be authenticated". Metadata shows 48 parquet files, about 6.5 GB, tag CC BY 4.0. | Needs an account (auto-approved). By the brief's rule it does not count as open. |
| UNFCCC (NDC registry, BTR pages, CDM registry) | Incapsula bot-check page | Not opened. UNFCCC documents are reachable only through Climate Policy Radar's copies. |
| FAOLEX open-data page | Cloudflare "Just a moment" | Not opened. All FAOLEX facts below are SEARCH. |
| SEC EDGAR API | HTTP 403 "Undeclared Automated Tool" | Not opened. SEC wants a declared user agent with contact details; I did not change the user agent. |
| EEA industrial emissions registry | time-outs, then HTTP 503 "Temporary disruption to European Environment Agency online services" | Not opened. |
| filings.xbrl.org (ESEF/CSRD reports) | connection reset, twice | Not opened. |
| AfDB documents; IDB project search; OECD website; IEG website; ESMAP RISE | Cloudflare challenge or block page | Not opened. (IEG ratings and OECD CAPMF opened through their separate data APIs.) |
| Lens patents | HTTP 202, empty body | Not opened. |
| Google Patents public data | Cloud console shell only | No property read. |
| FSC certificate search; Verra registry | JavaScript shell only | No property read; no bulk route found. |
| RSPO audit reports | the URL I tried returned 404 | No bulk route found. |
| OpenLandContracts API | HTTP 502 | Not opened. |
| NEPATEC 1.0 (US impact statements) | `gated: auto` on Hugging Face | Needs an account; US only. |
| Sustainability Reporting Navigator | domain redirects to a "/lander" page | No open CSRD corpus verified. |
| Gazettes.Africa | page title "Gazettes.Africa has closed" | No multi-country gazette corpus found. |

- Climate Policy Radar full-corpus gating and file list. [OPENED] — [Hugging Face API](https://huggingface.co/api/datasets/ClimatePolicyRadar/all-document-text-data)
- FAOLEX holds "over 180,000 legal and policy documents" from more than 200 countries, in over 40 languages (the count looks like a 2020-era figure); the open-data page offers bulk datasets; licence in the recommended citation is CC BY-NC-SA 3.0 IGO. [SEARCH] — [FAOLEX open data](https://www.fao.org/faolex/opendata/en); [AGROVOC entry](https://www.fao.org/agrovoc/institutions/faolex)
- UNFCCC: 137 first biennial transparency reports by 30 September 2026, reporting nearly 5,800 policies and measures. [SEARCH] — [UNFCCC 2026 BTR synthesis](https://unfccc.int/2026-Synthesis-Report-of-Biennial-Transparency-Reports). 127 new NDCs representing 154 Parties recorded between 1 January 2024 and 31 August 2026. [SEARCH] — [UNFCCC CMA 2026/9](https://unfccc.int/sites/default/files/resource/cma2026_09.pdf)
- EDGAR-CORPUS on Hugging Face is ungated and tagged English. [OPENED] — [Hugging Face API](https://huggingface.co/api/datasets/eloukas/edgar-corpus). I read no coverage years.

### Inferences
- The only corpora that are global, large and fully verified end to end in this session are the World Bank document API, the CBD API, ResourceContracts, the WTO EDB and the ungated Climate Policy Radar stocktake dataset. Candidate ranking in Key Question 5 leans on that.
- CDP corporate responses are not on the open portal, since only one decade-old company file appeared among 400 assets. They should be treated as not open.
- A non-commercial licence (BIS, and FAOLEX per search) does not block academic work but does limit redistribution of derived text.

### Gaps
- Budgets and subsidy documents: I found no multi-country open corpus of budget documents. The Open Budget Survey page offers "Download Data" for survey scores; I did not verify a document library. — [IBP](https://internationalbudget.org/open-budget-survey/)
- National court portals, national gazettes and environmental permits outside the US: not checked individually; no global corpus found.
- PATSTAT, CDP corporate data, EU Login-gated EUR-Lex dump, Japan's EDINET and India's BRSR filings: not checked.
- Licences are unread for most corpora in table A.

---

## Key Question 2: What structured, human-made ground truth already exists for validation?

### Takeaway
For most corpora a hand-made or official structured counterpart exists and is open, so extraction accuracy can be scored without new coders. The best-matched pairs are World Bank documents with IEG ratings, climate documents with Climate Watch's hand-structured NDC indicators and Climate Policy Radar's expert-annotated targets, trade measures with the WTO's own coding, contracts with ResourceContracts annotations, and CBD targets with the Parties' own structured mappings.

### Cited Findings
- **IEG project ratings**: 12,685 rows as of 3 December 2026, with `outcome`, `bank_performance`, `quality_at_entry`, `quality_of_supervision`, `me_quality`, `evaluation_type` and project ID. [OPENED] — [World Bank data API, dataset DS00053](https://datacatalogapi.worldbank.org/dexapps/fone/api/apiservice?datasetId=DS00053&resourceId=RS00050&top=2&type=json)
- **Climate Watch NDC content**: API returns hand-structured indicators per country and NDC version (example opened: Brazil, category "Overall Comparison with Previous NDC"). [OPENED] — [Climate Watch API](https://www.climatewatchdata.org/api/v1/data/ndc_content?countries%5B%5D=BRA&per_page=2)
- **Climate Policy Radar national climate targets**: 2,610 passages with 1,193 target mentions, labelled Net zero (203), Reduction (359), Other (631) by three domain experts; a target is defined as quantifiable with a deadline; CC BY 4.0; ungated. [OPENED] — [dataset card](https://huggingface.co/datasets/ClimatePolicyRadar/national-climate-targets)
- **Net Zero Tracker**: hand-assessed targets for 198 countries, 722 regions, 1,185 cities and 1,981 companies; "Download Data" offered. [OPENED] — [Net Zero Tracker](https://zerotracker.net/)
- **OECD CAPMF** (policy stringency index): the SDMX dataflow `DSD_CAPMF@DF_CAPMF` responds. [OPENED] — [OECD SDMX API](https://sdmx.oecd.org/public/rest/dataflow/OECD.ENV.EPI/DSD_CAPMF@DF_CAPMF). I read no coverage figures.
- **WTO EDB** is itself Secretariat-coded ground truth for environment-related measures in notifications and Trade Policy Reviews. [OPENED] — [WTO EDB](https://edb.wto.org/)
- **WTO Quantitative Restrictions database**: notified trade prohibitions and restrictions with their legal justification. [OPENED] — [WTO QR](https://qr.wto.org/en)
- **Rotterdam Convention import responses database**: page loaded (menu only read). [OPENED] — [PIC import responses](https://www.pic.int/Procedures/ImportResponses/Database/tabid/1370/language/en-US/Default.aspx)
- **TREND** is hand-coded ground truth for environmental provisions in 775 trade agreements. [OPENED] — [TREND page](https://www.chaire-epi.ulaval.ca/en/trend)
- **ResourceContracts annotations**: clause-level human annotations with category keys and page locations (example opened: contract 1000, five annotations). [OPENED] — [annotations endpoint](https://api.resourcecontracts.org/contract/1000/annotations). Contract 62 returned zero annotations, so coverage is partial.
- **CBD**: 2,582 `nationalTarget7Mapping` records (Parties' own mapping of national targets to global targets) and 9,525 indicator-data records sit beside the target texts. [OPENED] — [CBD API facet query](https://api.cbd.int/api/v2013/index/select?q=*:*&rows=0&wt=json&facet=true&facet.field=schema_s&facet.limit=60)
- **GCF API fields** (`LifeTimeCO2`, beneficiaries, risk category) give structured values against which extraction from funding proposals can be scored. [OPENED] — [GCF API](https://api.gcfund.org/v1/projects)
- **ICIJ resettlement data**: "Explore data from 120 countries" on ten years of World Bank resettlement. [OPENED] — [ICIJ](https://www.icij.org/investigations/world-bank/explore-10-years-world-bank-resettlement-data/). ICIJ estimated more than 3 million people displaced by nearly 1,000 projects in 2004–2013, drawing figures from resettlement plans and completion reports. [SEARCH] — [ICIJ methods](https://www.icij.org/investigations/world-bank/thousands-world-bank-documents-unique-new-database/)
- **World Bank 2014 Involuntary Resettlement Portfolio Review** contains a table "Magnitude of Anticipated Versus Actual Resettlement Impacts". [SEARCH] — [World Bank document](https://documents1.worldbank.org/curated/en/506211468914692838/pdf/Early-experience-with-involuntary-resettlement-overview.pdf)
- **CDP-ICLEI Track structured city responses** are the natural check for anything read from city plan documents. [OPENED] — [CDP open data API](https://data.cdp.net/api/views.json?limit=400)
- **Framework-law accountability coding**: Higham et al. (2021) reviewed 43 climate framework laws by hand for accountability elements. [SEARCH] — [LSE Grantham](https://www.lse.ac.uk/granthaminstitute/publication/accountability-mechanisms-in-climate-change-framework-laws/)
- **Oxford Climate Policy Monitor**: assesses 37 jurisdictions and scores stringency by how mandatory and enforced rules are. [SEARCH] — [Climate Policy Monitor Annual Review 2025](https://www.bsg.ox.ac.uk/sites/default/files/2025-11/Climate%20Policy%20Monitor%20Annual%20Review%202025.pdf)
- **FSC corrective action requests**: FSC is moving audit reports to a machine-readable template; aggregated request counts per certification body are public. [SEARCH] — [FSC digital audit reporting](https://connect.fsc.org/innovation-sustainability/digital-audit-reporting)
- **UNFCCC inventory review reports** organise findings in tables (recalculations, completeness). [SEARCH] — [UNFCCC 2025 simplified review, Greece](https://unfccc.int/sites/default/files/resource/srr2025_GRC.pdf)

### Inferences
- Two kinds of ground truth are on offer and should not be mixed. One scores the reading itself (Climate Watch, ResourceContracts annotations, WTO coding, TREND, GCF fields). The other scores the world (IEG ratings, measured datasets in Key Question 4). A convincing paper needs one of each.
- Where the ground truth was built from the same documents (TREND, WTO EDB, Climate Watch), a machine reading that merely matches it adds nothing. The value comes from extending the coding to documents, years or attributes the humans did not cover.

### Gaps
- I did not download the ICIJ data file, the Net Zero Tracker file, TREND or the WTO export, so formats and row counts are unread.
- Accountability Console data appear to need registration for detailed use; whether a bulk export exists is unknown.
- I found no open structured ground truth for the content of environmental permits or of certification audit reports.

---

## Key Question 3: What has been done with language models on each corpus, and what consequential quantity has not been extracted?

### Takeaway
Published work is concentrated on classifying and searching text (targets, topics, climate relevance) in climate laws, NDCs, corporate reports and central-bank speeches. I found no study that reads appraisal or audit documents at scale and scores them against what later happened, and none that measures whether dated, quantified public targets were met.

### Cited Findings

**Laws and policies**
- Climate Policy Radar trained a classifier for quantified, dated targets in national laws and policies and released model and data. [SEARCH] — [arXiv 2404.02822](https://arxiv.org/abs/2404.02822)
- A January 2025 Scientific Data paper built a 1954–2022 climate policy stringency index for China using lexicons, machine learning and a large language model. [SEARCH] — [DOAJ record](https://doaj.org/article/32f0486c8da741d6a24a886b1e3288ca)
- A multilingual transformer fine-tuned on national policy documents from the CCLW database reports 0.90 F1. [SEARCH] — [arXiv 2510.17425](https://www.arxiv.org/pdf/2510.17425)
- A 2024 Lille working paper proposes a text-based Multi-dimensional Environmental Legislation Stringency Index using topic models; whether it uses FAOLEX was not confirmed. [SEARCH] — [Lille DT2024-02](https://lem.univ-lille.fr/fileadmin/user_upload/laboratoires/lem/DocTravail2024/DT2024-02.pdf)
- FAO's Data Lab built a machine-learning tool to classify new FAOLEX documents. [SEARCH] — [FAO Data Lab](https://www.fao.org/datalab/analysis-of-documents/policies-and-legislation-analysis/classifying-policies-and-legislation/en)
- The search found no single global corpus scored for policy stringency by a language model; the nearest general review is a 2025 paper on limits and opportunities of language models in climate policy. [SEARCH] — [arXiv 2502.02191](https://arxiv.org/pdf/2502.02191)

**UNFCCC submissions**
- An Oxford-hosted study ran Gemini 1.0 over the NDCs of 158 countries to map climate–SDG synergies and trade-offs. [SEARCH] — [Oxford ORA](https://ora.ox.ac.uk/objects/uuid:2357c4c7-4d0f-4b2c-8a1d-bc11f6e576ac/files/rn583xx496)
- A 2026 German Environment Agency study used a language model to extract 14 Global Stocktake mitigation outcomes from 2025-round NDCs; 92% of the sample mention the stocktake. [SEARCH] — [UBA 38/2026](https://www.umweltbundesamt.de/system/files/medien/11850/publikationen/2026-06/38_2026_CC.pdf)
- The UNFCCC's own 2026 synthesis found 61 Parties had made progress towards NDC targets, 27 had moved further away, and 23 could not be assessed. [SEARCH] — [UNFCCC 2026 BTR synthesis](https://unfccc.int/2026-Synthesis-Report-of-Biennial-Transparency-Reports)
- The search found no language-model analysis of biennial transparency reports and no ex-post assessment of sectoral NDC targets. The nearest hit reports that 63% of new NDCs include quantified renewable targets. [SEARCH] — [UNDP NDC Insights 9](https://climatepromise.undp.org/sites/default/files/2026-02/NDC%20Insights%209_Final%20Issue_Feb%202.pdf)

**Impact assessments and development-bank documents**
- Work on impact assessment is confined to US NEPA question-answering benchmarks and screening. [SEARCH] — [arXiv 2407.07321](https://arxiv.org/abs/2407.07321); [Cilliers et al. 2025](https://ueaeprints.uea.ac.uk/id/eprint/100627)
- World Bank work predicts project outcome ratings statistically; a news report describes language-model embeddings of project documents (secondhand). [SEARCH] — [World Bank working paper](https://openknowledge.worldbank.org/entities/publication/8f9de0e6-4a37-5970-a45a-f01551d46b43/full)
- Resettlement: ICIJ's 2015 count and the World Bank's 2014 portfolio review were manual; no text-mining comparison of predicted and actual displacement was found. [SEARCH] — [ICIJ methods](https://www.icij.org/investigations/world-bank/thousands-world-bank-documents-unique-new-database/)
- No systematic test was found of whether appraisal-stage assessments had identified the harms later raised in complaints; counts of complaints differ by source (758 at 11 banks; more than 1,800). [SEARCH] — [Bankwatch](https://bankwatch.org/press_release/report-finds-development-banks-fail-people-harmed-by-their-projects)
- The multilateral climate funds jointly report about 9.3 billion tonnes of expected lifetime reductions against about 710 million tonnes achieved by December 2024, with the caveat that the gap is largely timing. [SEARCH] — [Joint Results Report](https://www.adaptation-fund.org/wp-content/uploads/2025/11/Multilateral-Climate-Funds-Joint-Results-Report.pdf)

**Corporate disclosure**
- A 2025 Scientific Data benchmark extracts emission figures from company reports with a language-model pipeline and human checks. [SEARCH] — [PubMed record](https://pubmed.ncbi.nlm.nih.gov/40866389/)
- Production-grade extraction of linked emission-target metrics is described in a 2024 preprint. [SEARCH] — [arXiv 2411.03402](https://arxiv.org/html/2411.03402v1)
- First-wave CSRD reports have been reviewed by EFRAG (using generative AI), Datamaran (304 statements) and PwC (100, then about 250). [SEARCH] — [EFRAG State of Play 2025](https://www.efrag.org/sites/default/files/media/document/2025-07/EFRAG_State%20of%20Play%202025%20Report%20final.pdf); [Datamaran](https://www.datamaran.com/hubfs/Datamaran%20Reports/Datamaran%20CSRD%20Reports%20Uncovered%20May%202025.pdf)
- No study was found that reconciles CSRD-reported Scope 1 emissions with EU ETS verified emissions. [SEARCH] — [search result set including EEA data-quality note](https://sdi.eea.europa.eu/catalogue/api/records/49d0cf8e-7aff-4129-9e88-7353ddc8f2b6/attachments/ETC-CM%20EU-ETS%20data%20quality%20September_2025.pdf)

**Trade agreements, contracts, courts**
- An ECPR paper applies an open 20-billion-parameter model to hundreds of trade agreements and replicates established depth rankings; an ASEAN pilot reached Macro-F1 of only 0.442. [SEARCH] — [ECPR paper page](https://ecpr.eu/Events/Event/PaperDetails/85991); [ASEAN project](https://diyouva.github.io/LLM-assisted-Free-Trade-Agreements/)
- Stabilisation clauses have been studied by hand on small samples (Shemberg 2008; an IISD survey of 41 oil and gas contracts). No analysis across ResourceContracts was found. [SEARCH] — [IISD survey](https://www.iisd.org/itn/?p=1679); [Shemberg paper](https://documents1.worldbank.org/curated/en/502401468157193496/pdf/452340WP0Box331ation1Paper01PUBLIC1.pdf)
- Climate litigation: the 2026 Grantham "Global Trends" report used a language model to deduplicate and summarise cases, with manual checks; no outcome classifier was found. [SEARCH] — [Grantham annexes](https://www.lse.ac.uk/granthaminstitute/wp-content/uploads/2026/06/Global-trends-in-climate-litigation_annexes.pdf)

**Certification, permits, cities, biodiversity, finance, science**
- FSC corrective action requests were analysed by hand for 22 Indonesian units (933 requests). [SEARCH] — [Romero et al. 2018](https://ideas.repec.org/a/eee/forpol/v96y2018icp28-37.html)
- RSPO audits: over 300 audits in 2018 found about six non-conformities each; no comparison of audit findings with satellite detections was found. [SEARCH] — [RSPO non-conformity analysis](https://rspo.org/wp-content/uploads/rspo-non-conformity-analysis-.pdf)
- EU industrial permits: an IMPEL report finds that "generally, the highest value of the BAT-AEL range is applied"; no text-mining comparison across member states was found. [SEARCH] — [IMPEL 2022 WG5 report](https://impel.eu/contents/libraryfile/IA%202022(I)WG5%20Various%20Aspects%20of%20BAT%20Conclusions%20and%20Permits%20Final%20Report.pdf)
- City plans: natural-language processing of 318 net-zero city documents (2022) and of adaptation plans for 548 large cities (2025 conference abstract). [SEARCH] — [npj Urban Sustainability](https://www.nature.com/articles/s42949-022-00065-x.pdf); [EGU25-1046](https://meetingorganizer.copernicus.org/EGU25/EGU25-1046.html)
- Biodiversity: the CBD Secretariat analysed national targets submitted through the online reporting tool; Reed et al. (2025) found poor alignment of NBSAPs with the framework on equity and Indigenous issues. No language-model study was found. [SEARCH] — [CBD SBI note](https://www.cbd.int/doc/c/4fc4/fb7a/aee60317b2bf743207635649/sbi-06-inf-05-en.pdf); [Reed et al. 2025](https://ueaeprints.uea.ac.uk/99381/1/Reed_etal_2025_ConservationLetters.pdf)
- Central banks: 35,487 speeches from 131 central banks analysed (1986–2023); a separate study finds climate speeches mostly follow policy rather than lead it. [SEARCH] — [Campiglio et al. 2025](https://www.lse.ac.uk/granthaminstitute/wp-content/uploads/2025/01/working-paper-418-Campiglio-et-al.pdf); [Gupta 2025](https://ora.ox.ac.uk/objects/uuid:b6be35d4-7c96-4b59-ae82-cd30d6896c84)
- Carbon credits: language-model extraction from project documents for forestry projects across three registries (2025 workshop paper). [SEARCH] — [ClimateNLP 2025](https://preview.aclanthology.org/landing_page/2025.climatenlp-1.12.pdf)
- Budgets: the nearest work covers 25 development-bank project documents; about 23 countries have climate budget tagging, and tags are not comparable across countries. [SEARCH] — [arXiv 2504.05104](https://arxiv.org/pdf/2504.05104v1); [WRI](https://www.wri.org/paying-paris-agreement/how-much-being-spent)
- Trade bans: studies cover single bans (China's waste ban; Nigeria's import bans). For the Rotterdam Convention, Zou et al. (2023) analysed 66,156 Comtrade records for 46 chemicals and treated trade continuing after an import refusal as non-compliance. No cross-domain study of many bans was found. [SEARCH] — [Nature Sustainability](https://www.nature.com/articles/s41893-023-01158-w); [CEP DP2181](https://cep.lse.ac.uk/pubs/download/dp2181.pdf)
- Inventories: national inventories have been reconciled with atmospheric inversions (Deng et al.), now including first transparency reports; nothing found on inventory method tiers or on mining review reports. [SEARCH] — [ESSD 2025](https://essd.copernicus.org/articles/17/1121/2025/)
- Grants: no global language-model classification of research grants for climate was found. [SEARCH] — [nearest hit, arXiv 2411.10055](https://arxiv.org/html/2411.10055v1)

**Quantities not found in any of the above**
1. The share of dated, quantified public targets that were met, by target type and legal form.
2. How often appraisal documents (impact assessments, resettlement plans) predicted what later occurred.
3. Whether audit reports record what satellites observe on the same land in the same year.
4. Whether legislated bans are followed by a fall in partner-reported trade, across many product domains.
5. Stringency of permits relative to the legally allowed range, across countries.
6. The prevalence and scope of clauses in resource contracts that freeze environmental law.

### Inferences
- Each "not found" rests on one or two standard searches. They mark where to look harder, and they do not establish novelty.
- [UNVERIFIED RECALL] Older studies that any novelty check must cover: Eskander and Fankhauser (2020, Nature Climate Change) on counts of climate laws and emissions; Stechemesser et al. (2024, Science) on policy mixes using OECD data; Toetzke et al. (2022) on re-classifying climate finance project descriptions; Carlson et al. (2018, PNAS) on RSPO certification and forest loss; Jiang et al. (2025, Nature Climate Change) on outcomes of corporate 2020 emission targets.

### Gaps
- No full-text reading of any paper cited here; all are search summaries.
- Climate Policy Radar is building target and concept classifiers on the same corpus; what it has in preparation is unknown and is the main scooping risk for candidates 1 and 6.

---

## Key Question 4: Which extracted quantities can be linked to an independently measured outcome?

### Takeaway
Three links are clean because the outcome is measured by someone other than the document's author: legislated trade bans to partner-reported trade, quantified national targets to emissions and energy statistics, and land-based audit or assessment claims to satellite products. Links that rest on completion reports or self-reported indicators are weaker and should be labelled as such.

### Cited Findings
- **BACI** bilateral trade: 200 countries, 5,000 products at six-digit level, 1995–2024, version 202601, licence Etalab 2.0. [OPENED] — [CEPII BACI](https://www.cepii.fr/CEPII/en/bdd_modele/bdd_modele_item.asp?id=37)
- **Climate TRACE**: free data covering 2,765,771 emission sources summarised from 901,019,777 assets; public API; latest release 24 November 2026 with monthly data through September 2026. [OPENED] — [Climate TRACE data](https://climatetrace.org/data); [API](https://api.climatetrace.org/v6/definitions/sectors)
- **PRIMAP-hist** national emission series are retrievable through Zenodo's API. [OPENED] — [Zenodo API](https://zenodo.org/api/records?q=PRIMAP-hist&size=1)
- **EU and UK emissions trading registries** have public report sites. [OPENED] — [Union Registry](https://union-registry-data.ec.europa.eu/report/welcome); [UK ETS reports](https://reports.view-emissions-trading-registry.service.gov.uk/ets-reports.html). I read no data tables.
- **IEG ratings** are an independent evaluator's judgement of outcome, not a physical measurement. [OPENED] — [World Bank data API](https://datacatalogapi.worldbank.org/dexapps/fone/api/apiservice?datasetId=DS00053&resourceId=RS00050&top=2&type=json)
- **CBD seventh-report indicator data** are reported by the Parties themselves. [OPENED] — [CBD API](https://api.cbd.int/api/v2013/index/select?q=schema_s:nationalReport7IndicatorData&rows=0&wt=json)
- Mirror trade data have already been used to detect evasion after China's waste ban, and trade after a Rotterdam refusal has been read as non-compliance. [SEARCH] — [CEP DP2181](https://cep.lse.ac.uk/pubs/download/dp2181.pdf); [Nature Sustainability](https://www.nature.com/articles/s41893-023-01158-w)
- Satellite analysis in 2026 placed about 14,500 ha of burned area inside RSPO-certified concessions, 45% of it in two concessions. [SEARCH] — [The Edge Malaysia](https://theedgemalaysia.com/node/824543)
- Inversions give an independent check on reported national methane and CO2. [SEARCH] — [ESSD 2025](https://essd.copernicus.org/articles/17/1121/2025/)

| Extracted from text | Independent measure | Strength of link |
|---|---|---|
| Product, date and scope of a legislated import or export ban | Partner-reported trade (BACI) | Strong: the partner, not the legislating country, reports |
| Quantified national target with deadline (renewable capacity or share, emission level, forest area) | Energy statistics, PRIMAP-hist, Climate TRACE, forest-loss products | Strong where the target has an absolute level; weak for targets relative to an unpublished baseline |
| Audit finding of "no conversion" or "no fire" on a certified unit | Satellite forest-loss and fire products | Strong if unit boundaries are public |
| Predicted clearing or displacement in an impact assessment | Satellite loss near the site; evaluator ratings; complaints registers | Medium: needs project coordinates, which the project API record I opened did not carry |
| Company-reported Scope 1 | Registry-verified installation emissions | Medium: boundary differences |
| Permit limit value | Reported plant emissions | Medium: EU only; registry not opened |
| Expected tonnes in a climate-fund proposal | Fund's own performance reports | Weak: self-reported |

### Inferences
- The trade-ban and target-delivery links need no geocoding, which removes the largest source of matching error.
- For anything satellite-based, the binding constraint is public boundaries of the unit the document is about, not the reading of the document.

### Gaps
- Not opened in this session: IRENA and Ember energy statistics, Global Forest Watch or Hansen forest loss, the World Database on Protected Areas, UN Comtrade, the US GHG reporting programme, E-PRTR. Their openness is assumed from general knowledge and must be checked. [UNVERIFIED RECALL]
- No source of project coordinates for development-bank projects was verified.

---

## Key Question 5: Candidate directions, ranked

### Takeaway
I would do candidate 1 first: a global ledger of dated, quantified climate targets that have now fallen due, scored against measured data. Its corpus and two validation sets opened without an account, the outcome data are independent, the first feasibility count costs almost nothing, and no ex-post assessment of sectoral targets turned up in search.

### Cited Findings
The candidates rest on the facts cited under Key Questions 1–4. Repeated here only where a number drives feasibility.

- Target-ledger inputs: stocktake dataset of 1,578,645 text blocks, ungated [OPENED] — [dataset card](https://huggingface.co/datasets/ClimatePolicyRadar/global-stocktake-documents); 2,610 expert-annotated passages [OPENED] — [targets dataset](https://huggingface.co/datasets/ClimatePolicyRadar/national-climate-targets); Climate Watch structured NDC indicators [OPENED] — [Climate Watch API](https://www.climatewatchdata.org/api/v1/data/ndc_content?countries%5B%5D=BRA&per_page=2)
- World Bank inputs: 18,564 Environmental Assessments, 7,648 Resettlement Plans, 8,630 completion reports, 12,685 IEG rating rows [OPENED] — [WDS API](https://search.worldbank.org/api/v3/wds?format=json&rows=0&docty_exact=Environmental+Assessment); [IEG ratings API](https://datacatalogapi.worldbank.org/dexapps/fone/api/apiservice?datasetId=DS00053&resourceId=RS00050&top=2&type=json)
- Biodiversity inputs: 4,015 national targets from 176 governments, 149 seventh national reports [OPENED] — [CBD API](https://api.cbd.int/api/v2013/index/select?q=schema_s:nationalTarget7&rows=0&wt=json)
- Trade-ban inputs: 24,492 WTO-coded environment-related measures [OPENED] — [WTO EDB](https://edb.wto.org/); 198,559 ECOLEX legislation records [OPENED] — [ECOLEX](https://www.ecolex.org/result/?type=legislation); BACI 1995–2024 [OPENED] — [CEPII](https://www.cepii.fr/CEPII/en/bdd_modele/bdd_modele_item.asp?id=37)
- Contract inputs: 5,125 contracts with clause annotations [OPENED] — [ResourceContracts API](https://api.resourcecontracts.org/contracts?per_page=1)

### Inferences

Size estimates use my assumptions (3,000 characters or 700 tokens per page) and the document sizes I sampled; they are orders of magnitude.

**1. Which climate targets get met (do first)**
- Claim: "Of the ___ quantified national climate targets with a deadline of 2025 or earlier, ___% were met according to independent data, and targets that named a responsible body and a legal basis were met ___ times as often."
- Corpus and access: NDCs and other UNFCCC submissions in the ungated stocktake dataset. National laws and policies need the full Climate Policy Radar corpus, which requires a Hugging Face account.
- Validation of the reading: Climate Watch indicators, the 2,610 annotated passages, Net Zero Tracker.
- Outcome: emission series, energy statistics, forest-loss products.
- Size: UNFCCC submissions alone are of order 10^4–10^5 pages (under 100 million tokens); the full law-and-policy corpus is of order 10^6 pages. Both are affordable with a general model.
- Closest prior work: the Climate Policy Radar target classifier finds targets but does not score delivery; the UNFCCC synthesis scores only headline NDC targets (61 progressing, 27 regressing, 23 not assessable).
- Why new: sectoral and non-headline targets have no ex-post record that I could find.
- Main risk: few targets may have both an absolute level and a past deadline; baseline-relative targets cannot be scored. The share that cannot be scored is itself reportable. Validation risk: Climate Watch covers NDCs only, so accuracy on laws rests on the smaller annotated set.
- Why it matters: it turns the debate on ambition into evidence on delivery, across all countries and target types at once.
- First gate: count targets with deadline ≤ 2025 and an absolute level in Climate Watch and the stocktake dataset.

**2. Did the appraisal see it coming? World Bank assessments against outcomes**
- Claim: "World Bank resettlement plans predicted ___ displaced people across ___ projects; completion documents record ___; projects whose assessments named fewer than ___ risks received unsatisfactory outcome ratings ___ times as often."
- Corpus and access: World Bank API, fully open, with text endpoints.
- Validation: IEG ratings by project ID; ICIJ's hand-built displacement figures; the Bank's 2014 anticipated-versus-actual table.
- Size: Environmental Assessments alone about 5 × 10^9 characters, roughly 1.7 million pages or 1.2 billion tokens; resettlement plans and completion reports add perhaps half as much again. Feasible with a small model for triage and a larger one on extracted sections; of order thousands of US dollars under most price assumptions.
- Closest prior work: manual counts by ICIJ and the Bank; statistical prediction of ratings.
- Why new: no reading of the whole assessment archive against outcomes was found.
- Main risk: "actual" figures come from the Bank's own completion reports, and most do not include a census (per ICIJ). Validation risk: the ICIJ file was not downloaded; its format is unknown.
- Why it matters: impact assessment is the main safeguard on development-bank infrastructure lending, and its predictive record is unmeasured.

**3. Do auditors see what satellites see?**
- Claim: "In ___% of certified forestry or palm-oil units where satellites recorded more than ___ ha of forest loss or fire in a year, that year's audit report recorded no related non-conformity."
- Corpus: FSC public summaries and RSPO audit reports.
- Validation: certificate suspensions and the aggregated request counts FSC publishes.
- Outcome: satellite forest-loss and fire products.
- Size: thousands of reports a year; of order 10^5 pages.
- Closest prior work: hand analysis of 933 requests in 22 Indonesian units; RSPO's own non-conformity tally.
- Why new: no audit-versus-satellite comparison was found.
- Main risk: access. I found no bulk route for either scheme, and unit boundaries may not be public. This candidate is parked until a person confirms a download route; the question itself stands.
- Why it matters: certification underpins deforestation-free trade rules.

**4. Do legislated bans bite?**
- Claim: "Of ___ national import or export bans on environmentally harmful goods enacted since 1995, ___% were followed within three years by a fall of at least 90% in partner-reported trade."
- Corpus: WTO notifications (open), ECOLEX legislation (open to search; bulk route unread), FAOLEX (not opened by me).
- Validation: WTO EDB and QR coding; Rotterdam import responses.
- Outcome: BACI.
- Size: 11,187 notifications plus a filtered subset of roughly 200,000 legislation records; of order 10^5–10^6 pages after filtering.
- Closest prior work: single-ban studies and the Rotterdam analysis of 46 chemicals.
- Why new: no cross-domain ledger was found.
- Main risk: where a register already lists product and date, the text adds little, so the contribution must come from bans that exist only in national law. Mapping legal product descriptions to trade codes is error-prone. Validation risk: registers and laws may describe different measures.
- Why it matters: bans are the most common hard instrument in environmental law and their compliance rate is unknown.

**5. National biodiversity targets against the global framework**
- Claim: "___% of the 4,015 national targets are quantified and dated; summed national commitments reach ___% protected area against the global 30%."
- Corpus and access: CBD API, fully open.
- Validation: Parties' own target mappings; indicator data.
- Size: of order 10^4 pages; trivially cheap.
- Closest prior work: Secretariat analyses and Reed et al. 2025.
- Main risk: novelty. The Secretariat has done much of this, and the outcome data are self-reported until independent protected-area data are joined.
- Why it matters: first test of whether national targets add up to the framework.

**6. Accountability anatomy of climate laws**
- Claim: "Only ___% of climate laws assign a target to a named body with a deadline and a consequence for missing it."
- Corpus: Climate Policy Radar full corpus (account needed).
- Validation: the 43 hand-coded framework laws; OECD CAPMF; Oxford Climate Policy Monitor.
- Size: of order 10^6 pages.
- Main risk: crowded field and a gated corpus. Best run as the explanatory half of candidate 1 and not as a separate paper.

**7. Clauses that freeze environmental law in resource contracts**
- Claim: "___% of public mining and petroleum contracts signed since 1990 contain a stabilisation clause covering environmental regulation."
- Corpus and access: ResourceContracts API, fully open.
- Validation: its own clause annotations.
- Size: 5,125 contracts; one sample ran to 64 pages, so of order 10^5 pages.
- Closest prior work: hand samples of 41–76 contracts.
- Main risk: the public set is not a random sample of contracts; annotation coverage is partial; no measured outcome is attached yet.
- Why it matters: such clauses can make new climate rules costly for host states.

**8. Company-reported emissions against registry-verified emissions**
- Claim: "___% of first-wave CSRD reporters disclose Scope 1 emissions below the verified emissions of their own EU ETS installations."
- Corpus: ESEF filings index (not opened).
- Outcome: Union Registry.
- Main risk: corpus access unverified; boundary differences can explain gaps; installation-to-company matching.
- Parked until the filings index is confirmed open.

**9. Permit stringency within the legal range (EU)**
- Claim: "___% of permits set limits at the laxest end of the allowed range."
- Corpus and outcome: EEA registry and reported emissions (not opened; service disrupted today).
- Closest prior work: the IMPEL survey finding.
- Main risk: 24 languages, scanned permits, no hand-coded validation set verified. Retry when the EEA service is back.

**10. Inventory quality read from text against atmospheric measurement**
- Claim: "Countries whose inventory documents rely on default methods for ___% of methane under-report against inversions by ___%."
- Corpus: UNFCCC inventory documents and review reports (not opened by me).
- Validation: the review reports' own findings tables.
- Outcome: inversion ensembles.
- Main risk: transparency reports now carry structured method tables, which may make text reading unnecessary.

**11. Remedies and evidence in climate litigation**
- Claim: "___% of decided cases order a concrete remedy; ___% cite attribution science."
- Corpus: Sabin database, over 15,000 documents per search.
- Validation: Sabin metadata; Grantham outcome coding.
- Main risk: no measured outcome; many jurisdictions and languages.

**Why candidate 1 first**
- It is the only candidate where corpus, reading-validation and outcome data are all open and independent of one another.
- Its gate is a count, not a build.
- If the gate shows too few scoreable targets, that failure limits the design (NDC-only) and not the question; the redesign is to add laws and policies from the full corpus, which needs one account.
- Candidate 2 is the fallback with the most securely verified access, at the cost of a self-reported outcome.

### Gaps
- No candidate has been tested on data; every blank is unfilled and every novelty statement rests on a few searches.
- Candidates 3, 8, 9 and 10 depend on sources I could not open today. Each needs a person to confirm access in a browser before work starts.
- Model prices were not checked; cost statements are token counts plus my own order-of-magnitude judgement.
- I did not check whether Climate Policy Radar's terms of use permit the planned analysis of the gated corpus.
