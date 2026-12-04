# Directions for a Nature Sustainability paper (2026-12-04)

**Recommendation:** build the paper around a measured "slack" of green procurement requirements (requirement minus existing practice) and show that costs and delivered outcomes appear only where slack is negative. Three pieces make that desk-safe: a cross-instrument slack atlas (Direction 1), an award-level pivotality test in data already held (Direction 2), and one binding case where a measured outcome moves (Direction 3, Norwegian ferries).

Nothing was run on project data. Every figure below is tagged **[read]** (opened this session), **[snippet]** (seen only in a search-result summary, page not opened) or **[assumed]**.

## What I found that the record did not have

- **Regulators' own files show slack.** California's DGS study of its Buy Clean limits reports that 13 of 14 facilities (hollow structural sections), 15 of 23 (steel plate), 7 of 14 (rebar) and 27 of 27 (flat glass) already complied with the current limit: 62 of 78 facility cells, 79% **[read]**.
- **Some laws set slack by design.** California's statute sets limits at the industry average **[snippet]**. New York's concrete limits are 150% of the regional baseline **[snippet]**. Japan's Green Contract Act brochure says thresholds for electricity are set to "allow multiple (three or more) retail electricity suppliers to participate in principle" **[read]**.
- **Slack is not uniform, so the atlas is not a foregone conclusion.** ENERGY STAR 2023 market penetration: computers 99%, dehumidifiers 94%, dishwashers 67%, boilers 49%, central AC/heat pumps 23%, commercial coffee brewers 7%, ceiling fans 4% **[read]**. That federal buyers must purchase ENERGY STAR products is **[assumed]** from background knowledge.
- **Norway's ferry database is real and documents contract dates per connection.** The API schema lists `Samband` with `KontraktStart`, `KontraktSlutt`, `Operatør`, `Oppdragsgiver` **[read]**. Unauthenticated calls returned 404 and the catalogue lists a login route, so access needs a request to Skyttel; licence is CC BY 4.0 **[read]**. Its `Nullutslipp` field appears to count zero-emission vehicles carried, not vessel propulsion **[assumed from parameter names]**.
- **NTD records delivered zero-emission service, not only purchases.** The fuel-and-energy table has battery kWh and miles by fuel per agency, mode and year **[read]**.

## 1. Ranked directions

### 1. Slack atlas: do green procurement requirements sit below existing practice?

- **Question:** across instruments and countries, what share of the relevant market or buyers already met the requirement when it took effect?
- **Basis:** R21 (13 of 18 large California agencies already at ≥25%); the closed CVD design (NL 99.5% vs 22.5%); the stringency null in R16.
- **Sentence it changes:**
  - Majority slack: "green procurement is costless" becomes "green procurement rules mostly codify existing practice, which is why they cost nothing and deliver nothing".
  - Majority binding: the headline becomes "costless despite binding", a stronger pro-GPP claim, and the emerging synthesis is dropped.
- **Data (each row is one atlas cell or family):**
  - Buy Clean California: DGS GWP adjustment study, 4 materials, facility counts **[read]**; NY, CO, federal GSA limits from statute and guidance.
  - US federal energy-efficient purchasing: ENERGY STAR Unit Shipment reports, ~45 categories, 22 annual editions **[read for 2023]**.
  - CVD: 27 states × vehicle categories; ICCT counts 18 of 27 meeting ZE bus targets and 15 the clean target **[snippet]**; five possible misses named (CZ, HU, EE, SK, HR) **[snippet]**. National reports follow Implementing Regulation 2025/2606 **[snippet]**; their public availability is not confirmed.
  - US transit: NTD inventory (held).
  - France EGalim: targets above practice and unenforced (held; from the earlier report).
  - Japan: FY2023 item-level results, 174 of 217 items met criteria **[snippet]**.
  - Korea: KEITI purchase-record API, data.go.kr 15158381 (schema not confirmed).
- **Method:** one pre-specified coding rule: slack = share already compliant in the two years before the effective date. Report the distribution, value-weighted and unweighted. Then use slack as a moderator in the held cost estimates: CVD single-bidding effect by national gap, and FPDS sustainability-clause effect by product-category penetration.
- **Decidability:** with ~150 cells, a proportion has half-width ~±8 pp; separating 50% from 75% gives ~3. The FPDS moderator: half-width ~2.4 pp if the larger ≥$25k sample is used (SE 0.6 doubled for a split) against a 5 pp effect, ~2 **[assumed scaling]**.
- **Threats:** coder discretion; cells not comparable; selection of instruments with data; "already compliant" measured on the market rather than on public purchases.
- **Effort:** 4–6 weeks.
- **Needs from user:** a request to DG MOVE or ministries for national CVD reports if they are not public.

### 2. Pivotality: how often does a green award criterion change the winner?

- **Question:** in awards with green criteria, how often is the winner also the lowest bid, and what premium over the lowest bid is paid when it is not?
- **Basis:** price premium 0–1%; no dose-response even above 30% weight; the memo concluded "costless because toothless" was unsupported, but never tested pivotality.
- **Sentence it changes:**
  - Winner is the lowest bid as often as in non-green awards: "criteria are costless" gains its mechanism, "because they rarely decide the award".
  - Green awards pick non-lowest bids more often and pay a premium: "price premium 0–1%" is replaced by a revealed willingness to pay, and the non-binding thesis is rejected for voluntary criteria.
- **Data:** eForms 2024–26 held: lowest tender BT-710, winner and tender values. Field completeness is **[assumed]** and must be checked first.
- **Method:** within buyer × CPV, compare P(winner = lowest) across no criterion, green criterion by weight bin, and non-green quality criteria. Pre-register on 2024–25, confirm on 2026.
- **Decidability:** with ~30,000 usable green awards **[assumed]**, a buyer-clustered half-width of ~2 pp against a 5 pp difference gives ~2.5; the level itself is a reportable result.
- **Threats:** missing or misreported lowest-tender values; lots; abnormally low bids excluded.
- **Effort:** 1 week. No user input.

### 3. Norway's ferries: a binding requirement and a measured response

- **Question:** when a ferry connection was re-tendered under the 2015 zero- or low-emission requirement, did operation and emissions change relative to connections not yet re-tendered, and at what cost in bidders and price?
- **Basis:** the earlier report's top stretch design, blocked only by missing connection-level data; the paper lacks any case where an outcome responds.
- **Sentence it changes:**
  - Emissions fall: "delivered outcomes do not move" becomes "they move where the requirement exceeds practice, at a measured competition cost".
  - No measurable fall: even a binding, enforced requirement does not show in measured emissions, which makes the null general.
- **Data:**
  - Contracts: Ferjedatabanken `Samband` **[read schema]**; vegvesen market overview, PDF and XLSX, ~130 connections, snapshot 1 Jan 2026 **[read]**.
  - Scale: ~137 connections and ~180 ferries in 2022; ~72 electric ferries in 2022 **[read]**; 111 by Aug 2026 **[snippet]**.
  - Emissions: Miljødirektoratet municipal accounts, 2009–2023, 45 sources, shipping from Kystverket's AIS-based model **[snippet]**. A passenger-vessel breakdown is not confirmed.
  - Bids: Norwegian ferry tenders in TED (held).
- **Method:** staggered event study on contract start, using pre-2015 contract starts as placebo events; placebo inference.
- **Decidability:** depends on the emissions breakdown.
  - With a passenger-vessel series: effect ~60% **[assumed; one route reports −95%, snippet]**, noise 20% **[assumed]**, ~50 treated municipalities, half-width ~8%, ratio ~7.
  - With total shipping only: effect ~12%, ratio ~1.3. Gate on this before any work.
- **Threats:** Enova subsidies coincide with tenders; the specification fixes the vessel (acceptable here because the mandate is the treatment); the story is known qualitatively.
- **Effort:** 4–6 weeks.
- **Needs from user:** an access request to ferjedatabanken@skyttel.no.

### 4. US transit: delivered zero-emission service and supplier exit

- **Question:** did agencies exposed to Proterra's bankruptcy (August 2023) and Nova Bus's US exit (announced June 2023) deliver less zero-emission service afterwards?
- **Basis:** the supply-side erosion result; the withdrawn "thinning markets" claim; R21.
- **Sentence it changes:**
  - Effect found: "delivered outcomes do not respond to competition" becomes "supplier exit reduced delivered zero-emission service by X".
  - Null: the withdrawal stands on a measured outcome.
- **Data:** NTD fuel and energy, dataset 8ehq-7his, report years 2022–25 **[read]**; 2014–21 files sit on transit.dot.gov (blocked). Manufacturer field in the held inventory is **[assumed]**.
- **Decidability:** on log battery miles, half-width ~0.14 against −0.35 gives ~2.5; on battery-mile share, ~1 **[all inputs assumed]**.
- **Threats:** Proterra customers are early adopters; few post years.
- **Effort:** 2–3 weeks.
- **Needs from user:** upload of the 2014–21 NTD fuel files.

### 5. Requirement versus practice at buyer level, from tender documents

- **Question:** does the organic share a Swedish municipality writes into its food tender exceed what it already buys, and does delivery rise only when it does?
- **Basis:** R19's working outcome panel (ratio 3.51); two failures where requirements "sit in tender documents, not notices".
- **Sentence it changes:** gives a buyer-level slack distribution; a null on positive gaps would add "even requirements above practice are not delivered".
- **Data:** tender documents by public-records request; Kolada U07514 (held).
- **Decidability:** ~1.3–1.7 with 40–60 binding tenders **[assumed]**; worth it only because the null changes a sentence.
- **Effort:** 2–3 months.
- **Needs from user:** records requests to municipalities.

### 6. Korea: an enforced mandate with institution-level purchase records

- **Question:** did institutions' green purchase shares respond to mandate enforcement through annual evaluation?
- **Basis:** the need for scale beyond the EU and US.
- **Data:** KEITI API 15158381 **[read metadata only]**; 1,160 institutions evaluated in 2024 **[snippet]**.
- **Decidability:** unknown until the schema and years are seen; gate first.
- **Needs from user:** a data.go.kr service key.

## 2. Paths looked at and rejected

- **Satellite NO2 or CO2 around depots and routes.** A bus fleet is a small share of urban NOx and ODIAC is a modelled downscaling, not a measurement that procurement can move **[assumed, not read]**; ratio below 1.
- **London bus routes with roadside monitors.** TfL publishes per-route tenderer counts and bids **[snippet]**, but tfl.gov.uk returned 403; one buyer; ratio ~0.7–1.1 **[assumed]**. The 28% NO2 fall in bus zones is a before-after figure from a retrofit programme **[snippet]**.
- **EC3 plant-level EPDs as a causal Buy Clean test.** Few treated states; publishing an EPD is itself a response; API terms require notifying the provider **[snippet]**. Use as atlas cells only.
- **MRIO footprints with uncertainty.** Changes stakes, not the headline.
- **Japan as a causal design.** Aggregate only; useful as atlas evidence.
- **Extending the costless null to Chile or Colombia.** Same question, same kind of data.
- **Korean single-institution files on data.go.kr.** One institution, 12 rows **[read]**.

## 3. Single best bet

Direction 1 with Direction 3 as its binding case: the atlas explains the nulls and the ferries supply the outcome that responds.

1. Write and lock the slack coding rule; code the cells already in hand (Buy Clean California, ENERGY STAR, California ICT, CVD, EGalim).
2. Run the Direction 2 completeness check on eForms lowest-tender fields; if usable, pre-register and run.
3. Email Skyttel for Ferjedatabanken access and download the vegvesen market overview and the Miljødirektoratet municipal file; check for a passenger-vessel series and gate.
4. Ask DG MOVE whether national CVD reports are public.
5. Withdraw or disclose preprint rs-8767793 before submission.

## 4. Sources actually opened

- https://api.ferjedatabanken.no/swagger/docs/v2
- https://dataut.vegvesen.no/en/dataset/ferjedatabank
- https://www.vegvesen.no/fag/trafikk/ferje/markedsoversikt/
- https://journals.aau.dk/index.php/djtr/article/view/8072/6722
- https://www.miljodirektoratet.no/ansvarsomrader/klima/klimagasser-utslippstall-regnskap/klimagassregnskap-for-kommuner-og-fylker/
- https://www.dgs.ca.gov/-/media/Divisions/PD/Engineering/EPP/Buy-Clean-California-Act/BCCA-GWP-adjustment-study-final.pdf
- https://filesnewbuilding.s3.amazonaws.com/wp-content/uploads/2025/07/2023-Unit-Shipment-Data-Summary-Report_508.pdf
- https://www.env.go.jp/content/000311069.pdf
- https://catalog.data.gov/dataset/2022-2024-ntd-annual-data-fuel-and-energy
- https://data.transportation.gov/api/views/8ehq-7his/columns.json
- https://www.data.go.kr/catalog/15158381/openapi.json
- https://www.data.go.kr/en/data/15062373/fileData.do

Returned 403 or no content, so not used as evidence: tfl.gov.uk tender pages, the ICCT quarterly, the Miljødirektoratet municipal service page.
