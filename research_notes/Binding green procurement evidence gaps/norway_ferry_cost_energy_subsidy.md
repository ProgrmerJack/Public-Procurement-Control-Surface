# Norwegian ferry connections: cost, subsidy and metered-energy data for a cost-per-tonne estimate of the zero/low-emission tender requirement

Scope: data for each ferry connection (samband) on (a) public compensation before and after re-tender, (b) metered energy, and (c) Enova and NOx-fund subsidies, with published cost-per-tonne benchmarks. Research date: 2026-12-04. Tags: [read] = I opened or downloaded and read the document; [snippet] = seen only in a search snippet, not verified.

Local download folder: `/home/user/zdata/no_ferry_cost/` (subfolders `reports/`, `enova/`, `noxfond/`, `ssb/`, `ted/`, plus Ferjedatabanken probe files in the root). Row counts below exclude the header row.

Blocked or limited hosts in this session:
- **regjeringen.no**: HTTP 403 to both curl and WebFetch. This blocks the Prop. 1 S budget PDFs, the DNV GL 2020 summary report (`dnv-gl-sammendragsrapport.pdf`), KMD report 1701 and the 2023 hearing note.
- **cms12.regjeringen.no**: does not resolve in this sandbox, so it is outside the allowed network domains.
- **ks.no**: HTML news pages return 403. The PDFs under `/contentassets/` downloaded fine.
- **vestlandfylke.no**: news page returned HTTP 500.
- **forvaltningsdatabasen.sikt.no**: the Enova annual-report URLs return 404.
- **Doffin public API** (`api.doffin.no/public/v2`): HTTP 401, needs a subscription key.
- **Ferjedatabanken API**: needs a login token.

I did not try to get around any of these blocks.

---

## Q1. Contract value / annual compensation per connection, and before-vs-after re-tender

### Takeaway
No public dataset gives annual compensation for each connection across re-tenders. The closest sources are:
- **State (riksveg) ferries:** a Storting answer with the net state cost per contract for 2022, and national totals for 2021–2025.
- **Tender award values:** TED/eForms award notices give total value at award (2014–2026).
- **County spending:** SSB/KOSTRA table 12368 gives county ferry spending for each year (2015–2025, county level only).
- **One study with before/after costs for each connection:** Oslo Economics (2016) for Statens vegvesen compared operator connection budgets ("sambandsbudsjett") for 22 connections across two tender periods. It found +24.6 MNOK per connection per year on average (+87%). The underlying budgets are held by Statens vegvesen and are not published.
- **Ex-ante extra-cost estimates for each connection:** Menon (2025) for Samferdselsdepartementet covers the remaining 70 county connections. DNV GL (2021) covers Nordland.

### Cited Findings

**State (riksveg) ferries – cost per contract**
- Net state cost for each riksveg contract in 2022, MNOK (kap. 1320 post 72 spending minus kap. 4320 post 04 ticket revenue). Answer dated 19 Jan 2023 [read] — [Storting answer no. 947 (2022–23)](https://stortinget.no/globalassets/pdf/dokumentserien/2022-2023/dok15-202223-0947-vedlegg.pdf)

  | Contract | MNOK 2022 |
  |---|---|
  | E39 Anda–Lote | 68 |
  | Rv85 Bognes–Lødingen + Rv80 Bodø–Røst–Værøy–Moskenes | 338 |
  | E6 Bognes–Skarberget + Rv827 Drag–Kjøpsvik | 139 |
  | E39 Halhjem–Sandvikvåg | 326 |
  | E39 Halsa–Kanestraum | 66 |
  | Rv13 Hjelmeland–Nesvik–Skipavik | 97 |
  | Rv5 Mannheller–Fodnes + Rv13/55 Vangsnes–Hella–Dragsvik | 140 |
  | E39 Lavik–Oppedal | 113 |
  | E39 Molde–Vestnes | 76 |
  | E39 Mortavika–Arsvågen | 491 |
  | Rv651 Volda–Folkestad + E39 Festøya–Solavågen | 107 |
  | Rv19 Moss–Horten | 0 |
  | **Total** | **1,961** |

  The same answer says fares on 15 connections were 33.75% lower than in January 2021, and ticket revenue would have been just under 500 MNOK higher without the fare cuts.
- National riksveg ferry figures, MNOK [read]. The answer attributes part of the growth to "innføring av nullutsleppsteknologi på fem samband" (introduction of zero-emission technology on five connections), alongside price growth, contract fluctuations and service changes. The answer is dated 2 Jan 2025 — [Storting answer no. 687 (2024–25)](https://stortinget.no/globalassets/pdf/dokumentserien/2024-2025/dok15-202425-0687-vedlegg.pdf)

  | Year | Post 72 (spending) | Post 04 (ticket revenue) | Net cost |
  |---|---|---|---|
  | 2021 | 1,598.1 | 0 | 1,598.1 |
  | 2022 | 2,764.4 | 803.4 | 1,961.0 |
  | 2023 | 3,042.5 | 706.0 | 2,336.5 |
  | 2024 (budget) | 3,359.8 | 688.2 | 2,671.6 |
  | 2025 (budget) | 3,284.1 | 735.0 | 2,549.1 |

  Net cost rose by 951 MNOK (about 60%) from 2021 to 2025. Gross budgeting started in 2022, which creates a series break.
- Statens vegvesen's NTP implementation plan for 2022–2027 sets a net frame of 8.9 bn NOK for buying riksveg ferry services (post 72 minus post 04). Statens vegvesen says it buys about half of Norway's ferry market, and that since 2015 there has been a general instruction to require zero- or low-emission technology in all new riksveg tenders "when it is feasible" [read] — [Statens vegvesen, Gjennomføringsplan 2022–2027: Ferje](https://www.vegvesen.no/vegprosjekter/nasjonal-transportplan/tidligere-gjennomforingsplaner/gjennomforingsplan-2022-2027/ferje/)
- Statens vegvesen also holds monthly reports from operators for each connection, including work hours. Estimated full-time equivalents per riksveg connection in 2022 ranged from 21 (Volda–Folkestad) to 184 (Moss–Horten), 1,140 in total [read] — [Storting answer no. 880 (2023–24)](https://www.stortinget.no/globalassets/pdf/dokumentserien/2023-2024/dok15-202324-0880-vedlegg.pdf)
- The Prop. 1 S budget propositions (kap. 1320 post 72, "Tilskudd til riksveiferjedriften") show only the total, not a split by connection. Search snippets give 2,861.6 MNOK in the 2023 proposal and 694.5 MNOK in 2015 [snippet] — [Prop. 1 S 2022–23 (regjeringen.no, blocked)](https://www.regjeringen.no/contentassets/4d488bcc172e4e039dfe9c3b1e563217/no/pdfs/prp202220230001_sddddpdfs.pdf); [Innst. 13 S 2014–15](https://stortinget.no/no/Saker-og-publikasjoner/Publikasjoner/Innstillinger/Stortinget/2014-2015/inns-201415-013/3/)

**Before vs after re-tender (Oslo Economics 2016)** [read] — [Oslo Economics/DNV GL/Inventura, Premissanalyser – tiltaksanalyse for utvikling av ferjemarkedet på lang sikt (rapport 2016-23, for Statens vegvesen)](https://www.Vegvesen.no/globalassets/fag/horinger/2016/15-223484-75-utvkl-ferjemarkedet-20161031/oslo-economics-rapport-2016-23-premissanalyser.pdf)
- **Sample:** 22 connections, listed in Table 7-1 (Abelnes–Andabeløy, Anda–Lote, Askvoll–Gjervik–Fure–Værlandet, Brattvåg–Dryna–Nordøyane, Hareid–Sulesund, Hella–Vangsnes–Dragsvik, Hjelmeland–Nesvik–Skipavik, Isane–Stårheim, Larsnes–Åram–Voksa–Kvamsøya, Launes–Kvellandsstrand, Lauvvik–Oanes, Lavik–Oppedal, Mannheller–Fodnes, Melbu–Fiskebøl, Måløy–Oldeide–Husevågøy, Rysjedalsvika–Rutledal–Krakhella, Skjeltene–Lepsøya–Haramsøya, Storstein–Lauksundskaret, Sølsnes–Åfarnes, Volda–Lauvstad, Volda–Folkestad, Årvika–Koparneset).
- **Data source:** "sambandsbudsjett" (operator connection budgets submitted with each bid), broken down by cost item (fuel, crew, repair and maintenance, capital, interest, administration, other).
- **Average cost:** 28.2 MNOK per connection per year in tender period 1 (nominal) vs 52.7 MNOK in period 2 (2015 kr). That is +24.6 MNOK (+87%).
- **Spread:** only 1 of 22 connections fell; 9 rose by more than 80%, 4 of them by more than 150%.
- **Attribution of the increase:** price adjustment 22%, budget vs accounts gap 10%, more ferries 19%, capacity requirements 7%, frequency and opening hours 5%, reserve vessels 5%, universal design 7%, other (including competition and risk premiums) 24%.
- The report also explains how operator connection budgets are structured (Vedlegg 1).

**Counties – KOSTRA spending (SSB table 12368)**
- Function 731 "Fylkesveiferjer" (county road ferries), with gross spending (AGD10) and net spending (AGD2) by county, 2015–2025, in 1000 NOK. This is county-level only, not by connection.
- Downloaded via the PxWeb v2 API [read]: `ssb/ssb12368_fylkesveiferjer_731.csv` (492 rows; dimensions county × art [AGD10, AGD2, AGD51, A370, A600, AGD14] × accounting scope [A = consolidated group, B = county treasury], years 2015–2025). For example, Møre og Romsdal gross spending was 626,893 (2015) → 1,222,112 (2025); Vestland was 1,189,651 (2020) → 1,531,677 (2025) — [SSB 12368](https://www.ssb.no/statbank/table/12368)
- Companion SSB tables, also county-level only [read]:
  - 11911 "Fylkesveifergesamband" (county road ferry connections): number of connections, vehicles carried, car-equivalent units (PBE), share of connections where ≥98% of vehicles got their desired departure, 2015–2025. Saved as `ssb/ssb11911_fylkesveifergesamband.csv`, 41 rows.
  - 11910: route-km and trips by function, including "Fylkesveiferjer". Saved as `ssb/ssb11910_rutekm.csv`, 205 rows.

  Sources: [SSB 11911](https://www.ssb.no/statbank/table/11911); [SSB 11910](https://www.ssb.no/statbank/table/11910)

**Counties – KS/Statens vegvesen/Jernbanedirektoratet 2026 cost report** [read] — [Fylkeskommunal kollektiv- og ferjetransport: kostnadsutvikling (Feb 2026), commissioned by Samferdselsdepartementet (assignments 18-2025 / 17-2025)](https://www.ks.no/contentassets/7ce42639d9864f18acc07bcc4ffb19ef/rapport-kostnadsutvikling-kollektivtransport-februar-2026.pdf)
- National gross ferry spending, 2019–2024: 2,995,659 → 5,241,618 kNOK (+75% nominal, +45% real).
- After the authors' adjustment for the switch from net to gross contracts, the real increase is about +16%.
- Net spending: +59% real (+1.8 bn NOK).
- The report attributes Vestland's 2019→2020 jump to new Hordaland contracts with "oppstartskostnader – blant annet til elektrisk drift" (start-up costs, partly for electric operation).
- Its Table 4-2 lists counties that switched from net to gross ferry contracts (e.g., Troms: two connections in Feb 2021; Buskerud).

**Ministry answer on new contracts** — [Storting answer no. 1705 (2025–26), 26 Feb 2026](https://www.stortinget.no/globalassets/pdf/dokumentserien/2025-2026/dok15-202526-1705-vedlegg.pdf)
- [read] County ferry cost growth 2019–2024 was "i underkant av 16 %" (just under 16%) after correcting for the net→gross switch.
- [read] A KS analysis in autumn 2025 of new county bus, boat and ferry contracts found an average cost increase of about 30%, of which about 5% was linked to electrification.
- [snippet] KS's own page describes this survey as covering bus contracts in seven counties, with about 5 percentage points of the increase linked to electrification, and says few counties signed new boat or ferry contracts in 2025. The page returned 403 to me — [KS, "Store utfordringer i kollektivsektoren" (10.10.2025)](https://www.ks.no/fagomrader/samfunnsutvikling/samferdsel/store-utfordringer-i-kollektivsektoren/)

**Award values in TED/eForms (2014–2026)** [read]
- Downloaded from the TED Search API v3 (`POST https://api.ted.europa.eu/v3/notices/search`, anonymous, no key) with buyer-country=NOR and CPV ∈ {60610000, 60600000, 60651000, 60653000, 60640000, 60620000}, publication date ≥ 2014-01-01. Result: 941 notices, of which 267 are award or VEAT notices.
- Fields: publication-number, notice-type, publication-date, buyer-name, notice-title, total-value (NOK), BT-759-LotResult, received-submissions-type-code, winner-name, tender-value.
- Files: `ted/ted_v3_no_cpv606_2014_2026.csv` (941 rows) and `ted/ted_v3_no_cpv606_can_2014_2026.csv` (267 rows).
- Before 2024 the titles are generic ("Norway-Bergen: Ferry transport services"), and research-vessel charters (Havforskningsinstituttet, Fiskeridirektoratet) are mixed in. Filter on buyer to separate them.
- Examples of award values (NOK):
  - Hordaland/Skyss ferry packages: 3.573 bn and 4.27 bn (2017).
  - Møre og Romsdal Nordmøre package: 2.003 bn (2018).
  - Møre og Romsdal: 1.152 bn (2020).
  - Statens vegvesen Rv80 Bodø–Røst–Værøy–Moskenes: 4.77 bn (2022).
  - Skyss Sogn og Fjordane + Osterøy package: 4.501 bn (Dec 2024).
  - Troms Nord-Troms package 2027–2039: 1.3 bn (2026).
  - Statens vegvesen E39 Lavik–Oppedal 2026–2034: 2.754 bn (Nov 2026).

  Source: [TED API v3](https://api.ted.europa.eu/v3/notices/search)
- Doffin (the national notices portal) has a public API at `https://api.doffin.no/public/v2/search`, but it returned HTTP 401 "missing subscription key". A free key is needed from the Doffin developer portal [read; tested] — [Doffin API](https://api.doffin.no/public/v2/search?searchString=ferje)

**Ex-ante extra cost for each connection – Menon (2025)** [read] — [Menon Economics, "Anslag på fylkeskommunale merkostnader som følge av nullutslippskrav til ferger", Menon-publikasjon nr. 1/2025, for Samferdselsdepartementet (also on KUDOS)](https://kudos.dfo.no/dokument/b99ca373-ffe1-4361-9fd5-82260884f247/filer/13d50ede-a959-49ba-8912-6f12bb96d8d9.pdf)
- **Starting set:** 109 county connections. Of these, 26 are already electrified, and 13 are excluded because of planned ferry replacement or because cost is above the 6,000 kr/t threshold. That leaves 70 connections.
- **Exclusion table (Table 2.1)** gives estimated cost per tonne for some connections, e.g.:
  - Borgan–Ramstadlandet: 16,000–21,000 kr/tCO2
  - Eidshaug–Gjerdinga: 32,000–49,000
  - Mikkelvik–Bromnes: ~13,200
  - Skei–Gutvik: 12,000–38,000
  - Rotsund–Havnnes: ~5,900
  - Rysjedalsvika–Rutledal–Krakhella: ~5,900
- **Annual extra cost by county:**

  | County | MNOK/yr | Notes |
  |---|---|---|
  | Finnmark | 27–30 | about 20 for 2 electrified connections, plus 7.3–10.2 for switching 3 LNG connections to biogas |
  | Troms | 12–36 | |
  | Nordland | 132–178 | Søvik–Herøy alone about 75–93 |
  | Trøndelag | 19–32 | |
  | Møre og Romsdal | 51–152 | |
  | Vestland | 33–80 | |
  | Rogaland | 18–32 | |

- **Vestland example (Table 4.8):** extra cost for each connection, split into grid connection contribution, quay/charging, and vessel (MNOK). E.g., Askvoll–Gjervik–Fure–Værlandet: 10.2 / 64.9–94 / 91.3.
- **National path (Table 3.1):** accumulated annual extra cost of 280–527 MNOK by 2035, or 94–337 MNOK net of saved CO2 tax.
- **Method:** investment is annualised over 10 years. Vessel extra cost and operating savings are excluded; citing DNV 2020, the authors assume these roughly cancel out on average.
- The 2025 state budget gave 50 MNOK compensation through the rammetilskudd (block grant, Table C), allocated by the ferry criterion.

**Ex-ante extra cost – DNV GL (2021), Nordland** [read] — [DNV GL rapport 2021-0013, "Analyse av lav- og nullutslippsløsninger for buss, ferge og hurtigbåt i Nordland", for Nordland fylkeskommune](https://www.nfk.no/_f/p1/i206c8b5f-d870-47ab-86c9-5e4574c36724/rapport-dnv-gl-analyse-av-lav-og-nullutslippslosninger-i-nordland.pdf)
- Table 3-3 gives modelled MGO (marine gas oil) fuel cost and CO2 for each Nordland connection, e.g., Vennesund–Holm 4.2 MNOK/yr and 1,589 t CO2/yr; Sandnessjøen–Dønna–Løkta 9.1 MNOK and 3,488 t.
- Table 3-8, electrification:
  - 10 cheapest connections: ΔCAPEX 550 MNOK, ΔOPEX −28 MNOK/yr, 16,757 t/yr, 2,037 NOK/t.
  - Others: 7,773 NOK/t.
  - All: ΔCAPEX 1,663 MNOK, 29,585 t/yr, 4,524 NOK/t.

**DNV GL (2020) – 12 county tender packages, 29 connections** — [DFØ/Miljødirektoratet/Sjøfartsdirektoratet, "Utredning: Lav- og nullutslippskrav ved anskaffelse av ferger og hurtigbåter" (2022; anskaffelser.no copy 2023)](https://anskaffelser.no/sites/default/files/2023-11/Utredning%2520av%2520nullutslippskrav%2520til%2520ferger%2520og%2520hurtigb%C3%A5ter%5B1%5D.pdf)
- The full report (rapport 2020-0460, for Samferdselsdepartementet) is on regjeringen.no and was blocked for me — [DNV GL sammendragsrapport (blocked)](https://www.regjeringen.no/contentassets/7e9e2220540a4ecd8bf335c0e6dbfc60/dnv-gl-sammendragsrapport.pdf)
- Its figures as quoted by the DFØ report [read]:
  - Average net environmental cost per connection over the contract period (9–14 years): 20 MNOK, ranging from a saving of 30 MNOK to an extra cost of 81 MNOK. This includes NOx-fund and Enova support.
  - Land-side investment: 1–93 MNOK (mean 33) with Enova support; 2–109 MNOK (mean 52) without.
  - Sea-side investment including NOx support: 3–78 MNOK (mean 27).
  - Fuel savings: 1–139 MNOK (mean 41).
  - One third of connections had a negative net cost.

**Earlier KS estimate (Menon/TØI 2019)** [read] — [Menon-publikasjon 4/2019, "Kostnader ved overgang til fossilfri kollektivtransport" (for KS)](https://www.ks.no/contentassets/0cc8c8fc21044d24850061eedd0c5c13/Rapport-Kostnader-ved-overgang-til-fossilfri-kollektivtransport-16052019.pdf)
- Covers 36 county ferry connections decided or already electrified by 2024, listed in Table 3.3 with phase-in year and km per year (e.g., Hareid–Sulesund 2019, 247,123 km/yr).
- Table 3.4: county infrastructure investment 1,011 MNOK (excluding Enova); Enova one-off support 569 MNOK; annual extra cost 357 MNOK; total annual extra cost including infrastructure depreciation 468 MNOK (2019 kr).
- Quote from Hordaland's budget: the operating budget increase from 2019 to 2020 was 285 MNOK.

**Vestland compensation** [snippet]: Vestland reported its new ferry contracts raise spending by 350 MNOK a year and that the 110 MNOK in state money does not cover it. The page returned HTTP 500 to me — [Vestland fylkeskommune news 2020](https://www.vestlandfylke.no/nyheitsarkiv/2020/gledeleg-med-110-millionar-kroner-ekstra-til-elektriske-ferjer/)

**Møre og Romsdal annual report 2025** [read] — [Møre og Romsdal fylkeskommune, Årsrapport 2025 (Euronext attachment)](https://live.euronext.com/sites/default/files/company_press_releases/attachments_oslo/2026/03/20/668969_%C3%85rsrapport%202025.pdf)
- Half of its county ferry connections now have green ferries. Compensation received is "langt under dei samla kostnadane" (far below total costs).
- 10 connections remain.
- The revised national budget added 22.3 MNOK to the ferry frame, which was used to cover price indexation of ferry contracts.

**Riksrevisjonen**: I found no audit by the Office of the Auditor General specifically on ferry costs or tenders. Search results returned only road-maintenance audits [snippet] — [Riksrevisjonen årsrapport 2025](https://www.riksrevisjonen.no/globalassets/om-riksrevisjonen/arsrapport/2025.pdf)

### Inferences
- The only published before/after comparison for each connection (Oslo Economics 2016) covers re-tenders up to about 2015, mostly before electrification. Electrification-era re-tenders (2016–2026) need to be rebuilt from three pieces:
  1. Award values (TED/eForms total value ÷ contract years from the market overview's Fra_Dato/Til_Dato).
  2. Statens vegvesen per-contract net cost (2022 is public; other years must be requested).
  3. County budgets and annual reports.
- The net→gross contract switch breaks the series in both SSB 12368 and post 72 (gross budgeting from 2022). Ticket revenue for each connection from the Ferjedatabanken API (InntektEksBompenger) can be used to put net and gross contracts on a common basis.
- Award "total value" in TED usually covers the whole contract, including options. It is nominal and may be gross or net depending on contract type. Expect ±20–30% noise as a measure of annual compensation.

### Gaps
- No published annual compensation for each county connection by year. Getting it needs requests under the Freedom of Information Act (offentleglova): to Statens vegvesen for operator connection budgets and contract payments (it administered county ferry contracts before 2020), and to counties or their transit agencies (Skyss, Kolumbus, AtB, Møre og Romsdal, Nordland, Troms, Finnmark) for current contracts.
- Not read, because regjeringen.no is blocked: the Prop. 1 S PDFs, the DNV GL 2020 report with its table for each connection, KMD report 1701 ("Utgiftsbehov til ferjer og hurtigbåter"), and the 2023 hearing note (which reportedly cites a DNV estimate of 56 MNOK extra per connection over the contract [snippet]).
- I could not open the TØI ferry studies or the KS 2025 contract survey document itself.

---

## Q2. Bidders: number of tenders received per ferry tender, before vs after 2015

### Takeaway
Bidder counts were falling before 2015 and are low after it. For 2004–2015, Oslo Economics' ferry database gives averages of 2.9 → 2.4 → 1.8 bidders per tender. In TED award notices for ferry-operation contracts, the mean was 1.6 for 2014–2015 (n=5) and about 2.9 for 2016–2023 (n=19). eForms BT-759 for 2024–2026 shows 1–9 tenders, with several single-bid awards.

### Cited Findings
- Average bidders per ferry tender: 2.9 (2004–2007), 2.4 (2008–2011), 1.8 (2012–2015). No new entrants since competitive tendering began in 2004. Longer lead times are associated with more bidders: 1.8 with 0–2 months between notice and deadline, 2.5 with 2–3 or more than 3 months; 1.7 → 2.5 → 2.8 as the time between deadline and contract start grows [read] — [Oslo Economics 2016, Premissanalyser](https://www.Vegvesen.no/globalassets/fag/horinger/2016/15-223484-75-utvkl-ferjemarkedet-20161031/oslo-economics-rapport-2016-23-premissanalyser.pdf)
- Existing TED file in hand (`/home/user/zdata/no_ferry/ted_ferry_awards.parquet`, NUMBER_OFFERS = `n`), filtered to ferry-operation award notices (CPV 60610000/60600000), 29 rows. Offers by year:

  | Year | Offers |
  |---|---|
  | 2014 | 1, 2, 3 |
  | 2015 | 1, 1 |
  | 2016 | 3, 3 |
  | 2017 | 4, 1 |
  | 2018 | 2, 4, 1 |
  | 2019 | 3, 1, 5, 4, 5 |
  | 2020 | 4, 4, 2, 1 |
  | 2021 | 4 |
  | 2022 | 4 |
  | 2023 | 1 |

  Mean before 2016 is 1.6 (n=5); 2016+ is 2.95 (n=19). Several rows have missing counts. [read; computed from local file] — [TED CSV (EU Open Data)](https://data.europa.eu/data/datasets/ted-csv)
- eForms BT-759 "received submissions" from TED v3 for 2024–2026 ferry operation awards (`ted/ted_v3_no_cpv606_can_2014_2026.csv`) [read] — [TED API v3](https://api.ted.europa.eu/v3/notices/search):

  | Award | Tenders |
  |---|---|
  | Kolumbus, Utsira (2024) | 6 |
  | Skyss, Breistein–Valestrand (2024) | 1 |
  | Kolumbus, Lysefjorden (2024) | 5 (6 requests to participate) |
  | Luster kommune (2024) | 1 |
  | Skyss, Sogn og Fjordane + Osterøy (Dec 2024) | 5 |
  | Kolumbus, Utsira K24-20 (2025) | 9 |
  | Troms, Gryllefjord–Andenes (2026) | 1 |
  | Troms, Nord-Troms package (2026) | 2 |
  | Troms, Hansnes–Reinøy (2026) | 3 |
  | Statens vegvesen, Lavik–Oppedal (Nov 2026) | 3 |

- Hordaland's 2016 tender for 17 connections drew "tilbud fra flere operatørselskap for hver av de [5 kontraktene]" (offers from several operators for each of the 5 contracts) [read] — [DFØ casebeskrivelse, Klimavennlige ferger, Hordaland fylkeskommune (2019)](https://anskaffelser.no/sites/default/files/casebeskrivelse_klimavennlige_ferger_hordaland_fylkeskommune_v1.0_2019.pdf)

### Inferences
- With so few observations and a falling trend that started before 2015, simple before/after comparisons of bidder counts are confounded. Any comparison of electrified vs non-electrified tenders should control for contract size and lead time (Oslo Economics' covariates).

### Gaps
- Bidder counts for tenders below the EU threshold, Doffin-only tenders, and pre-2014 tenders were not retrieved. The Oslo Economics ferry database (2004–2015) is not public; it may be obtainable from Statens vegvesen or Oslo Economics.

---

## Q3. Enova, NOx-fund and Klimasats grants by connection, operator or vessel

### Takeaway
- **Enova project list (2017–2026):** 38,043 projects decided 2017-01-03 to 2026-11-19. It is embedded in Enova's public "Kunnskapshuset" web app and was extracted to CSV here.
- **Enova before 2017 is missing:** that list excludes the key 2016 Hordaland grants (133.6 + 140 MNOK, known from a DFØ case study).
- **NOx fund (NOx-fondet):** publishes a measure-level spreadsheet with ship IMO numbers. It shows 79 granted ferry (Ropax) measures, 1,162 MNOK granted, 1,000 MNOK paid out, concentrated in 2017 (787 MNOK). Estimated CO2 reduction is given for each vessel.
- **Linking to connections:** Enova county grants name a connection or package in the title. NOx grants link through IMO to the vessel register and then to the connection.

### Cited Findings

**Enova project list** [read; extracted] — [Enova, Prosjektliste 2017–2026](https://enova.no/nb/om-oss/resultater/prosjektliste); [app](https://kunnskapshuset.enova.no/prosjektliste)
- The page renders through the public SPA at `kunnskapshuset.enova.no/prosjektliste`. The full list is embedded as JSON in `https://kunnskapshuset.enova.no/assets/index-B1oxd8RA.js`, which also has a client-side "export to XLSX" function.
- Extracted to `enova/enova_prosjektliste_2017_2026.csv`: 38,043 projects, 44.72 bn NOK total.
- Fields:
  - saksnummer (case number), prosjekttittel (project title), prosjekteier (project owner), organisasjonsnummer (org. no.)
  - stottebelop_vedtatt (support granted, NOK), stottebelop_vedtatt_opprinnelig (original grant)
  - levetid (lifetime, years)
  - klimaresultat_vedtatt (climate result; magnitude suggests kg CO2e per year — inferred, not documented on the page)
  - energiresultat_vedtatt (energy result, kWh per year)
  - stotteobjekt_navn, stotteobjekt_underkategori, stotteobjekt_antall (support object name, subcategory, count)
  - status, stotteprogram (programme), sektor (sector), prosjektfylke, prosjektkommune (county, municipality)
  - prosjektstart_gjeldende_dato, prosjektslutt_gjeldende_dato, vedtaksdato (project start, end and decision dates, epoch ms)
- Data portal `https://data.enova.no` lists APIs, but most need specific rights.
- Ferry-related subsets:
  - `enova/enova_ferry_projects_2017_2026.csv`: 15 rows with ferry keywords in the title, 235.8 MNOK.
  - `enova/enova_ferry_candidates_2017_2026.csv`: 66 rows from the programme "Infrastruktur kommunale og fylkeskommunale transporttjenester" plus maritime grants to counties and operators, 859.8 MNOK. This includes bus projects, so filter it.
- Ferry grants identified (support granted, MNOK; decision date):

  | Recipient | Project | MNOK | Decided |
  |---|---|---|---|
  | Møre og Romsdal | Nordmørspakken | 54.57 | 2017-05-11 |
  | Møre og Romsdal | Romsdalspakken | 46.50 | 2017-09-26 |
  | Møre og Romsdal | Indre Sunnmøre-pakken | 30.00 | 2017-12-13 |
  | Møre og Romsdal | Ytre Sunnmøre | 9.42 | 2019-02-14 |
  | Troms | Elektrifisering av fergesamband i Troms | 80.93 | 2018-09-12 |
  | Nordland | Tjøtta–Forvik 2020–2029 | 15.36 | 2018-11-07 |
  | Nordland | Vennesund–Holm | 17.29 | 2019-08-15 |
  | Nordland | Horn–Andalsvåg | 15.63 | 2019-08-15 |
  | Rogaland | Vassøysambandet | 4.44 | 2018 |
  | Rogaland | Lysefjordsambandet | 7.60 | 2021 |
  | Rogaland | Røvær (likely boat routes) | 4.00 + 2.92 | 2020–2021 |
  | Rogaland | Hommersåk (likely boat routes) | 8.76 | 2020 |
  | Østfold | Hvalersambandet | 2.84 | 2021 |
  | Torghatten Sør (riksveg Moss–Horten) | Convert Bastø IV/V to fully electric + Moss charging | 136.53 | 2019-12-10 |
  | Torghatten Sør (riksveg Moss–Horten) | Horten charging | 31.42 | 2019-04-12 |
  | Osterøy Ferjeselskap | MF Ole Bull hybrid conversion | 5.26 | 2018 |
  | Osterøy Ferjeselskap | MF Ole Bull energy optimisation | 3.77 | 2023 |
  | Vestlandske Trafikk | "Batteri i nullutslippskip" (battery in zero-emission ship): Jotunheim | 17.2 | 2025-11-14 |
  | Vestlandske Trafikk | "Batteri i nullutslippskip": Preikestolen | 51.6 | 2025-11-14 |

  The table gives the climate result for each grant, e.g., Nordmørspakken 6,614,240 and Troms 7,201,216.
- No Enova grants to Statens vegvesen. Fjord1 has only a 1 MNOK energy-management grant; Norled has none for car ferries.
- Hordaland: Enova gave 133.6 and 140 MNOK for shore installations across 5 contracts (17 connections, 20 ferries). Hordaland also required operators to apply to the NOx fund, and "Estimerte støttebeløp … inngikk i prisskjemaet og ble dermed hensyntatt i tilbudsevalueringen" (estimated support amounts were entered in the price schedule and so counted in bid evaluation). Expected reductions: −86 to −92% CO2 and −58 to −74% energy for each contract; "vesentlige merkostnader for 15 av de 17 sambandene" (substantial extra costs for 15 of 17 connections) [read] — [DFØ casebeskrivelse Hordaland 2019](https://anskaffelser.no/sites/default/files/casebeskrivelse_klimavennlige_ferger_hordaland_fylkeskommune_v1.0_2019.pdf). TU.no reported the 133.6 MNOK as granted in April 2016 [snippet] — [TU.no](https://www.tu.no/artikler/hordaland-far-140-mill-til-ladestasjoner-for-ferger/346050)
- Enova says its infrastructure programme ("Infrastruktur for kommunale og fylkeskommunale transporttjenester") supported 42 ferry connections, 53 ferries, 7 passenger boats and 623 e-buses, with more than 1 bn NOK across all modes, including 140 MNOK to Hordaland. The programme was closed because the market had matured. Press release dated 7 Feb 2022 [read] — [Enova/NTB, "Enova mønstrer av batteriferjenes historiske reise"](https://kommunikasjon.ntb.no/pressemelding/17941965/enova-monstrer-av-batteriferjenes-historiske-reise?publisherId=17848299)
- Counties reported 569 MNOK of Enova support for ferry infrastructure by 2019 [read] — [Menon 4/2019](https://www.ks.no/contentassets/0cc8c8fc21044d24850061eedd0c5c13/Rapport-Kostnader-ved-overgang-til-fossilfri-kollektivtransport-16052019.pdf). Menon/TØI/DNV 2018 put Enova commitments to the ferry sector at "over 550 mill. kroner" [read] — [Menon 79/2018, Klimatiltak innenfor kollektivtransport](https://www.transport.no/siteassets/dokumenter/rapporter/analyse-av-klimatiltak-innenfor-kollektivtransport.pdf)

**NOx fund** [read; downloaded] — [NOx-fondet, Rapporter (tiltaksdata 2025 xlsx)](https://www.noxfondet.no/siteassets/dokumenter/arsrapporter/vedlegg-tiltaksdata/tiltaksdata-2025-til-hjemmesiden.xlsx); [report page](https://www.noxfondet.no/artikler/rapporter/)
- File: `noxfond/noxfond_tiltaksdata_2025.xlsx`, sheet "Data3", 1,023 applications. Decision dates run 2010-12 to 2025-11. Outcomes: 797 granted, 112 rejected; 127 rows flagged as confidential.
- Fields:
  - Søknadsnummer (application no.), Vedtak (decision), Dato for vedtak (decision date)
  - Objekttype (object type), Objekt (vessel name), Unik ID (IMO number)
  - Næring (industry), Virksomhet (company), Org.nummer
  - Tiltakstype (measure type), Tiltaksbeskrivelse (DNV) (measure description)
  - Estimert tiltakskostnad (estimated measure cost), Verifisert tiltakskostnad (verified measure cost)
  - NOx-reduksjon til grunn for støtte (NOx reduction used for support, kg/yr)
  - Omsøkt støtte (support applied for), Innvilget støtte (support granted), Sum utbetalt (total paid), first and last payment dates
  - Estimert CO2-reduksjon per år (estimated CO2 reduction, t CO2e/yr), Oppdatert CO2-estimat etter verifikasjon (updated CO2 estimate after verification)
- CSV copies: `noxfond/noxfond_tiltaksdata_2025_Data3.csv` (1,023 rows) and `noxfond/noxfond_ferry_ropax_measures.csv` (110 rows, object type "Ropax, ferry").
- Ferry results:
  - 79 granted measures, 1,162.3 MNOK granted, 1,000.4 MNOK paid.
  - Estimated CO2 reduction sums to 130,731 t per year.
  - By decision year (MNOK): 2015: 30.7; 2016: 45.3; 2017: 786.9 (38 measures); 2018: 163.3; 2019: 48.7; 2020: 21.2; 2024: 22.6; 2025: 37.8.
  - By operator (MNOK): Fjord1 503.1 (34), Torghatten Nord 440.2 (21), Torghatten Midt 101.2 (6), Norled 49.0 (11), Boreal 27.2 (3).
  - IMO is present on 77 of the 79 grants; CO2 estimate on 70.
  - Example: Giskøy (IMO 9832303, Fjord1, battery) 19.06 MNOK, 3,406 t/yr.
- The annual report PDF is also saved (`noxfond/noxfond_arsrapport_2025.pdf`, not analysed).

**Klimasats** (Miljødirektoratet's grant scheme for municipalities and counties) [snippet] — [Klimasats project database](https://www.miljodirektoratet.no/ansvarsomrader/klima/for-myndigheter/kutte-utslipp-av-klimagasser/klimasats/klimasatsprosjekter/klimasats-forklaring/); [example: Trøndelag ferry planning](https://www.miljodirektoratet.no/ansvarsomrader/klima/for-myndigheter/kutte-utslipp-av-klimagasser/klimasats/2021/prosjektering-av-ferjetiltak/)
- Grants are searchable by measure type, year and county (type "Sjøtransport, nullutslipp i ferger og hurtigbåter"). Ferry grants appear to be mainly planning-stage (e.g., 0.5 MNOK, Trøndelag 2021).
- I found no bulk download.

**State compensation to counties** [read; Menon 2025 and Møre og Romsdal 2025, cited above]
- 2025: 50 MNOK through the rammetilskudd, Table C, allocated by the ferry criterion.
- 2020: 110 MNOK extra for electric ferries [snippet, Vestland].

### Inferences
- **Subsidies may already be priced into the observed compensation.** In Hordaland, and probably elsewhere, NOx-fund vessel support was built into bid prices. Observed compensation is therefore net of NOx support. Total resource cost = compensation + NOx grants (vessel) + Enova grants (land side, booked by the county) + county-funded quay/grid capex.
- **Timing:** Enova infrastructure support ran about 2016–2021 and the programme has since closed. NOx battery support peaked in 2017. Tenders after 2022 will mostly carry no subsidy, which gives a natural contrast for studying subsidy effects.
- **Linking keys:**
  - Enova: org. number + connection name in the title, matched to the connection list in the market overview.
  - NOx: IMO matched to the decoded vessel register, matched to the connection.

### Gaps
- Enova grants decided before 2017 (2012–2016: Hordaland 2016, early Møre og Romsdal/Sogn og Fjordane, MF Ampere-era projects) are missing from the extracted list. Enova's "Prosjektlisten fra 2012" is referenced on its definitions page but I did not locate the file. The annual-report appendices with project lists ("Vedlegg B prosjektliste") were not reachable (forvaltningsdatabasen 404, regjeringen 403).
- NOx-fund measures marked confidential (127 rows overall) may have redacted fields.
- Klimasats ferry grants were not compiled.

---

## Q4. Metered energy for each connection

### Takeaway
The public Ferjedatabanken API does **not** hold energy data. Its swagger (v1/v2) exposes only connection metadata and AutoPASS traffic and revenue, behind a login token.

The "Tab_Energiforbruk" table (fields Samband, Beregnet CO2, Energiforbruk kWh, Energibærer, Rapporteringår — connection, calculated CO2, energy use, energy carrier, reporting year) appears only as a Power Pivot table in Statens vegvesen's market-overview workbook. In the published 2026 workbook its pivot cache holds just one connection and no records.

Metered energy for each connection therefore exists only in operator reports to the contracting authorities (Statens vegvesen and counties) and must be requested. Published proxies:
- county climate accounts (fuel litres and kWh across all of a county's ferries; e.g., Møre og Romsdal 2025);
- national totals for riksveg ferries (Statens vegvesen);
- quay-level counts of chargers (SSB/Kystverket 2019/2021/2026);
- vessel-level ex-ante CO2 estimates (NOx fund, Enova).

### Cited Findings

**Ferjedatabanken** [read; tested]
- Swagger specs downloaded from `https://api.ferjedatabanken.no/swagger/docs/v1` and `/v2` (`fdb_swagger_v1.json`, `fdb_swagger_v2.json`).
- Endpoints: `POST /v1/Login` (Username/Password → Token, ValidTo), `GET /v1/Profilkoder`, `GET /v1|v2/Samband`, `GET /v1|v2/TrafikkData/{FraDato}/{TilDato}`.
- Samband2Model fields: FDBLineID, Samband, Fylke, Operatør, Oppdragsgiver (contracting authority), Regulativ (fare regulation), Vegtype (road type), KontraktStart, KontraktSlutt, Status.
- TrafikkData2Model fields: FDBLineID, Samband, Dato, FraKai, TilKai (from/to quay), Regulativ, Takstgruppe (fare group), Fylke, Operatør, Nullutslipp (zero-emission *vehicle* flag), DataType, Tellinger (counts), InntektEksBompenger (revenue excluding tolls), MVABeløp (VAT), InntektBompenger (toll revenue), PBE (car-equivalent units).
- Every method needs the header "Authorization" with a token from Login. Licence is CC BY 4.0.
- There is no energy endpoint. Sources: [Ferjedatabanken API swagger](https://api.ferjedatabanken.no/swagger/docs/v2); [Dataportalen entry: contact Skyttel AS, ferjedatabanken@skyttel.no, access "public", CC BY 4.0](https://dataut.vegvesen.no/en/dataset/ferjedatabank)
- The Ferjedatabanken website says it holds statistics from AutoPASS ticketing plus Moss–Horten. Each month's data are published after the 15th of the following month. Revenue is the value of registered trips after discount [read] — [ferjedatabanken.no/info](https://ferjedatabanken.no/info); [kommentarer](https://ferjedatabanken.no/kommentarer)
- On request process and turnaround for a login: I found no published procedure beyond the contact email. Statens vegvesen's general API page says some APIs have fixed test credentials while others need ordered access [snippet] — [Statens vegvesen, Slik får du tilgang til et API](https://www.vegvesen.no/om-oss/om-organisasjonen/apne-data/slik-far-du-tilgang-til-et-api/)

**Energy table in the market-overview workbook** [read; local inspection of `/home/user/zdata/no_ferry/mo2026.xlsx`]
- The "Energi" sheet ("Energiforbruk og CO2 utslipp") is a pivot on data-model table `Tab_Energifrobruk` (sic) with fields Samband, Sum av Beregnet CO2, Sum av Energiforbruk [kWh], Energibærer, Rapporteringår.
- `xl/pivotCache/pivotCacheDefinition1.xml` has saveData="0" and recordCount="0", was refreshed 2021-11-24 (Excel serial 44524), and has a single shared Samband item, "Bognes - Lødingen". Energibærer and year have no items.
- Whether the compressed Power Pivot model (`xl/model/item.data`, 368 kB) holds more rows is untested; it needs Excel or an ABF/XPress9 decoder.
- Source of the workbook: [Statens vegvesen, Markedsoversikt for ferje (via vegvesen.no/fag/trafikk/ferje)](https://www.vegvesen.no/fag/trafikk/ferje/)

**Riksveg ferries – Statens vegvesen**
- Direct emissions were about 300,000 t CO2e in 2015 and about 157,000 t in 2025. At end-2025, 29 of 44 main riksveg vessels used battery or hydrogen in ordinary operation. All except MF Ampere are hybrids with a secondary fuel on board. Statens vegvesen "har imidlertid ikke oversikt over hvilke konsekvenser overgangen til nullutslipp har hatt for regularitet og utslipp" (has no overview of the consequences for regularity and emissions) [read] — [Storting answer no. 1705 (2025–26)](https://www.stortinget.no/globalassets/pdf/dokumentserien/2025-2026/dok15-202526-1705-vedlegg.pdf)
- At end-2024: 27 electric + 1 hydrogen-electric of 44 main ferries, and 13 on LNG [read] — [Statens vegvesen, Grønn ferjedrift](https://www.vegvesen.no/nn/fag/trafikk/ferje/gronn-ferjedrift/)

**County climate accounts**
- Møre og Romsdal 2025, scope 1 ("Fossildrivne ferjer", fossil-fuelled ferries): 7,964,735 litres, 79,947,906 kWh, 21,186 t CO2e.
- Scope 2 ("Eldrivne ferjer", electric ferries): 47,875,407 kWh.
- Ferry emissions are 60% below 2019. All 10 planned connections are electrified, but "Alle dei elektrifiserte ferjesambanda brukar framleis fossilt drivstoff" (all electrified connections still use fossil fuel as well).
- These are county totals, not figures for each connection [read] — [Møre og Romsdal Årsrapport 2025](https://live.euronext.com/sites/default/files/company_press_releases/attachments_oslo/2026/03/20/668969_%C3%85rsrapport%202025.pdf)

**SSB/Kystverket chargers**
- Number of charging installations for car ferries at each quay, by municipality and ferry quay: 15 (2019), 51 (2021), 101 (Sept 2026).
- 101 installations on 59 connections; 14 of 16 riksveg and 44 of 111 county connections.
- Kystverket notes the counts may include inactive installations.
- SSB says the counts do not show how much the installations are used, and that electricity was only 3.7% of coastal transport energy in 2025.
- Files: `ssb/ssb_tab1_ladeanlegg_bilferger_kommune_kai_2026.csv` (171 rows: Kommune og ferjekai, 2019, 2021, 2026) and `ssb/ssb_tab1_ladeanlegg_ferjer_2019_2021.csv` (170 rows; corrected 2 Nov 2026) [read] — [SSB, "Flere ladeanlegg for ferger og landstrømanlegg ved norske havner" (11 Nov 2026)](https://www.ssb.no/transport-og-reiseliv/sjotransport/artikler/flere-landstromanlegg-og-ladestasjoner-for-ferjer); [Tabell 1 (2026)](https://www.ssb.no/transport-og-reiseliv/sjotransport/artikler/flere-landstromanlegg-og-ladestasjoner-for-ferjer/tabell-1.ladeanlegg-for-bilferger-fordelt-etter-kommune-og-fergekai); [2021 article](https://www.ssb.no/transport-og-reiseliv/sjotransport/artikler/okning-i-antall-ladestasjoner-for-ferjer-og-anlegg-for-landstrom)

**Other sources**
- [snippet] About 186 GWh of electricity was used in electric ferries and fast boats in 2023 (166 GWh in 2022) — [SSB, "Full fart mot elektrisk transport"](https://www.ssb.no/transport-og-reiseliv/landtransport/artikler/full-fart-mot-elektrisk-transport)
- [snippet] Skyss annual report 2023: 22 of 28 ferries are hybrid, primarily electric — [Skyss annual report 2023](https://rapport.skyss.no/annual-report-2023/)
- [read] Studies estimate energy for each connection from AIS data, not meters. Menon 2025 used a regression of energy per crossing on crossing time and PBE capacity, calibrated on DNV (2018, 2021) data, Vestland data and Kystverket AIS. DFØ/Miljødirektoratet 2022 used AIS-based emissions by vessel (580 kt ferries and 130 kt fast boats in 2019), linked to connections by DNV for Klimakur 2030 — [Menon 1/2025](https://kudos.dfo.no/dokument/b99ca373-ffe1-4361-9fd5-82260884f247/filer/13d50ede-a959-49ba-8912-6f12bb96d8d9.pdf); [DFØ 2022 utredning](https://anskaffelser.no/sites/default/files/2023-11/Utredning%2520av%2520nullutslippskrav%2520til%2520ferger%2520og%2520hurtigb%C3%A5ter%5B1%5D.pdf)
- [read] The zero-emission regulation requires authorities that use an exception to report to DFØ within one month: which exception was used and why. This creates an administrative record of per-tender cost and feasibility claims — [Lovdata FOR-2024-11-13-3329](https://lovdata.no/dokument/SF/forskrift/2024-11-13-3329)

### Inferences
- **Correction to the brief:** the claim that Ferjedatabanken holds per-connection energy is not supported by the API. Energy for each connection probably sits in Statens vegvesen's internal contract-reporting database (the same source as the market overview, which also has Tbl_Kontrakt, Tbl_Ferjer, etc.) and in county contract reporting.
- The fastest legal route is a request under offentleglova (Freedom of Information Act) to Statens vegvesen (postmottak@vegvesen.no, via "Innsyn etter offentleglova" on vegvesen.no) for "rapportert energiforbruk (kWh, liter per energibærer) per samband og år" (reported energy use by carrier, by connection and year) for riksveg contracts. Send parallel requests to Skyss, Møre og Romsdal, Nordland, Troms, Trøndelag/AtB and Kolumbus, and email ferjedatabanken@skyttel.no for API credentials (traffic only).
- Hybrid ferries burn fossil fuel on electrified connections. Modelled 90–100% reductions therefore overstate abatement unless metered fuel is used. Møre og Romsdal's 60% fall in ferry emissions vs 2019 after electrifying 10 of about 20 connections can serve as a calibration check.

### Gaps
- **Turnaround:** no published service level for Ferjedatabanken access requests. Offentleglova requires answers "utan ugrunna opphald" (without undue delay), but I did not open a source for typical response times.
- **County climate accounts:** only Møre og Romsdal 2025 was checked. Vestland, Nordland and Troms accounts not verified.
- **Charger electricity:** no data from grid companies or NVE on electricity delivered by each ferry charger was found. Grid metering data at quay level is not public.

---

## Q5. Published cost-per-tonne estimates for Norwegian ferry electrification (benchmarks)

### Takeaway
Estimates range from below zero (Klimakur 2030, social cost, vessel side only: −119 kr/t) to about 4,500 kr/t (DNV 2021, Nordland average) and about 5,000 kr/t (Menon 2023, county budget cost excluding grid). Individual small connections exceed 10,000–49,000 kr/t. The regulation sets the feasibility threshold at 6,000 kr per tonne CO2e reduced (net present value of the authority's total cost ÷ total reduction).

### Cited Findings
- **Regulation threshold:** 6,000 NOK/t CO2e, defined as NPV of the authority's total cost divided by total CO2e reduced. Exceptions: biogas, a planned ferry replacement, no grid power, or "ikke teknisk eller økonomisk gjennomførbart" (not technically or economically feasible). In force 1 Jan 2025 for procurements announced after that date. Amended by FOR-2026-04-21-622 (in force 1 Jul 2026; amended text not reviewed) [read] — [Lovdata FOR-2024-11-13-3329](https://lovdata.no/dokument/SF/forskrift/2024-11-13-3329)
- **Klimakur 2030** (via DFØ report): social cost of electrifying ferry connections −119 kr/t CO2, vessel side only, excluding shore infrastructure; the average was assumed below 500 kr/t. Battery fast boats: just over 500 kr/t plus infrastructure. Klimasats experience suggests extra costs "godt over 1500 kr/tonn" (well above 1,500 kr/t) for fast boats [read] — [DFØ 2022 utredning](https://anskaffelser.no/sites/default/files/2023-11/Utredning%2520av%2520nullutslippskrav%2520til%2520ferger%2520og%2520hurtigb%C3%A5ter%5B1%5D.pdf)
- **Menon/TØI/DNV (2018), DNV part II**, cost to the operator or county, 2018–2030:

  | NOK/t CO2e | Biodiesel | Biogas | Hydrogen | Battery |
  |---|---|---|---|---|
  | All connections | 1,054 | 994 | 1,538 | 199 |
  | Cheapest 10 | 731 | 724 | 1,235 | −3 |
  | Most expensive 10 | 1,191 | 2,536 | 2,502 | 3,138 |

  Social cost of battery: <0 for the average and the cheapest 10; 2,294 for the most expensive 10. Battery phase-in modelled at the next contract start, from Statens vegvesen's ferry database [read] — [Menon-publikasjon 79/2018](https://www.transport.no/siteassets/dokumenter/rapporter/analyse-av-klimatiltak-innenfor-kollektivtransport.pdf)
- **Menon/TØI (2019) for KS:** county extra costs for fossil-free public transport about 650 MNOK/yr by 2025 against about 250 kt CO2e, i.e. about 2,600 kr/t (all modes). Some solutions cost more than 10,000 kr/t [read] — [Menon 4/2019](https://www.ks.no/contentassets/0cc8c8fc21044d24850061eedd0c5c13/Rapport-Kostnader-ved-overgang-til-fossilfri-kollektivtransport-16052019.pdf)
- **Menon (2023) for KS:** net extra costs for vessel, quay and operations "oppunder 5 000 kr/tCO2 for ferger" (just under 5,000 kr/t for ferries), plus grid upgrades. About 690 MNOK/yr for ferries; 970–2,400 MNOK/yr for ferries plus fast boats. Fast boats 3,000–18,000 kr/t (ZEVS) [read] — [Menon 109/2023](https://menon.no/wp-content/uploads/2023-109-Fylkeskommunale-kostnader-ved-nullutslippskrav-for-ferger-og-hurtigbater.pdf)
- **Menon (2025) for Samferdselsdepartementet:** per-connection exclusions at 12,000–49,000 kr/t. Several connections near 5,900 kr/t were treated as at the threshold. Accumulated extra cost 280–527 MNOK/yr by 2035. In 2027, 190–293 MNOK/yr for about 45,500 t CO2/yr of emissions, assuming 90% reduction [read] — [Menon 1/2025](https://kudos.dfo.no/dokument/b99ca373-ffe1-4361-9fd5-82260884f247/filer/13d50ede-a959-49ba-8912-6f12bb96d8d9.pdf)
- **DNV GL (2021), Nordland:** 2,037 NOK/t (10 cheapest), 7,773 (others), 4,524 (all); several connections above 10,000 [read] — [DNV GL 2021-0013](https://www.nfk.no/_f/p1/i206c8b5f-d870-47ab-86c9-5e4574c36724/rapport-dnv-gl-analyse-av-lav-og-nullutslippslosninger-i-nordland.pdf)
- **DNV GL (2019) for Miljødirektoratet**, measures package for all domestic shipping: weighted average 3,400 NOK/t without biofuel, 3,000 with 50% biofuel (not ferry-specific) [read] — [Miljødirektoratet M-1626 / DNV GL 2019-0939](https://www.miljodirektoratet.no/globalassets/publikasjoner/m1626/m1626.pdf)
- **Miljødirektoratet tiltaksark (measure sheets) 2026, S01:** the ferry zero-emission requirement is now in the reference path, so ferries are no longer costed in S01. Fast-boat electrification is about 6,000 kr/t on average for the county (range 2,000 to more than 20,000) and 3,000 kr/t social cost. About half of electrification investment for ferry connections was grid and charging, slightly under half vessel technology (citing DNV 2020) [read] — [Miljødirektoratet, Klimatiltak 2026, S01](https://www.miljodirektoratet.no/tjenester/klimatiltak/tiltaksark-2026/sjofart-fiske-og-havbruk/s01-nullutslippslosninger-i-offentlig-passasjertransport-pa-sjo/)
- **KS 2025 contract survey:** about 5% of the roughly 30% cost increase in new 2025 contracts linked to electrification (ministerial summary [read]; KS page [snippet], bus-specific). Electric operation is cheaper once infrastructure is in place — [Storting answer 1705](https://www.stortinget.no/globalassets/pdf/dokumentserien/2025-2026/dok15-202526-1705-vedlegg.pdf)

### Inferences
- From Menon 2025's footnote numbers, the implied county cost in 2027 is roughly (190–293 MNOK) ÷ (0.9 × 45,500 t) ≈ 4,600–7,200 kr/t before CO2-tax savings. This is my arithmetic, not a figure Menon published.
- Benchmarks differ mainly in three ways: whether grid and quay capex is included, whether the cost is social or fiscal (the CO2 tax is a transfer), and whether the hybrid residual fossil share is counted.
- An ex-post estimate should report both:
  - **fiscal cost per tonne:** Δcompensation + county capex − state compensation;
  - **resource cost per tonne:** add back Enova and NOx grants, and exclude the CO2-tax transfer.

### Gaps
- Not read because regjeringen.no is blocked: the DNV GL 2020 report's per-connection table (12 packages, 29 connections) and the 2023 hearing note.
- No ex-post (realised-contract) cost per tonne was found in any source. All published figures are ex-ante.

---

## Q6. Recommended data assembly plan, and what is blocked

### Takeaway
A credible connection-level cost per tonne can be assembled from public data plus three targeted access requests:
1. Statens vegvesen: payments and reported energy for each contract.
2. Counties and their transit agencies: compensation and energy for each contract.
3. Skyttel: Ferjedatabanken traffic API credentials.

Treat the subsidies as explicit cost add-backs, linked through IMO numbers (NOx fund) and connection names or org. numbers (Enova).

### Cited Findings (sources underpinning each step; all cited above)
- **Timing of treatment (electrification) by connection:**
  - charger counts by quay for 2019/2021/2026 [read] — [SSB Tabell 1 (2026)](https://www.ssb.no/transport-og-reiseliv/sjotransport/artikler/flere-landstromanlegg-og-ladestasjoner-for-ferjer/tabell-1.ladeanlegg-for-bilferger-fordelt-etter-kommune-og-fergekai)
  - phase-in years for 36 county connections [read] — [Menon 4/2019, Table 3.3](https://www.ks.no/contentassets/0cc8c8fc21044d24850061eedd0c5c13/Rapport-Kostnader-ved-overgang-til-fossilfri-kollektivtransport-16052019.pdf)
  - remaining fossil connections with contract end years [read] — [Menon 1/2025, Tables 4.2–4.9](https://kudos.dfo.no/dokument/b99ca373-ffe1-4361-9fd5-82260884f247/filer/13d50ede-a959-49ba-8912-6f12bb96d8d9.pdf)
- **Compensation:**
  - riksveg net cost by contract, 2022 [read] — [Storting answer 947](https://stortinget.no/globalassets/pdf/dokumentserien/2022-2023/dok15-202223-0947-vedlegg.pdf)
  - before/after for 22 connections [read] — [Oslo Economics 2016](https://www.Vegvesen.no/globalassets/fag/horinger/2016/15-223484-75-utvkl-ferjemarkedet-20161031/oslo-economics-rapport-2016-23-premissanalyser.pdf)
  - award values [read] — [TED API v3](https://api.ted.europa.eu/v3/notices/search)
  - county totals [read] — [SSB 12368](https://www.ssb.no/statbank/table/12368)
- **Subsidies:**
  - [Enova prosjektliste](https://enova.no/nb/om-oss/resultater/prosjektliste) [read]
  - [NOx-fondet tiltaksdata](https://www.noxfondet.no/siteassets/dokumenter/arsrapporter/vedlegg-tiltaksdata/tiltaksdata-2025-til-hjemmesiden.xlsx) [read]
  - Hordaland 2016 [read] — [DFØ casebeskrivelse](https://anskaffelser.no/sites/default/files/casebeskrivelse_klimavennlige_ferger_hordaland_fylkeskommune_v1.0_2019.pdf)
- **Energy:** riksveg totals [read] — [Storting answer 1705](https://www.stortinget.no/globalassets/pdf/dokumentserien/2025-2026/dok15-202526-1705-vedlegg.pdf); county totals [read] — [Møre og Romsdal Årsrapport 2025](https://live.euronext.com/sites/default/files/company_press_releases/attachments_oslo/2026/03/20/668969_%C3%85rsrapport%202025.pdf)

### Inferences (recommended plan)

**(i) Change in annual compensation at re-tender, electrified vs not**
1. **Build a contract spine.** Start from the market overview (Samband, Oppdragsgiver, Operatør, Fra_Dato/Til_Dato) and add:
   - Ferjedatabanken v2 `Samband` (FDBLineID, KontraktStart/Slutt, Regulativ) once credentials arrive;
   - TED award notices: 2012–2023 from the existing CSV (NUMBER_OFFERS, VALUE), and 2024–2026 from `ted/ted_v3_no_cpv606_can_2014_2026.csv` (BT-759, total-value), matched on buyer, title or award date to the connection or package.
2. **Annual compensation for each contract:**
   - Riksveg: request from Statens vegvesen the post 72 payments for each contract and year, 2010–2026. The 2022 values in answer 947 can be used to validate.
   - County: request each county's contract payments for each connection and year. Fallback: TED total value ÷ contract years, inflated with SSB's cost index for domestic shipping (ferries).
   - Pre-2016 baseline: request the Oslo Economics/Statens vegvesen operator connection budgets.
3. **Put net and gross contracts on a common basis.** Add ticket revenue for each connection (Ferjedatabanken `InntektEksBompenger` + `InntektBompenger`) to compensation under net contracts. Use KS 2026 Table 4-2 for which contracts switched.
4. **Define the electrification flag at re-tender.** Use contract requirements (market overview energy carrier and vessel register) and the date the first charger appears (SSB quay table). Controls: connections re-tendered in the same years without electrification (Menon 2025 excluded and threshold connections; LNG or biogas connections in Finnmark and Nordland).

**(ii) Tonnes CO2 avoided per connection**
1. **Baseline:** pre-tender fuel or emissions from MarU/AIS (already in hand) for each vessel, aggregated to the connection.
2. **After electrification, in order of preference:**
   - (a) metered fuel litres and kWh by connection and year from Statens vegvesen and county contract reporting (requests);
   - (b) county climate accounts as a check on county totals (Møre og Romsdal scope 1/2 ferry rows);
   - (c) MarU/AIS after electrification;
   - (d) ex-ante estimates (NOx-fund "Estimert CO2-reduksjon per år" by IMO; Enova klimaresultat per grant), used only as bounds.
3. **Residual fossil use on hybrids:** apply a bound of 60–95% reduction, reflecting Møre og Romsdal's observed 60% and the 90% definition used by Menon and the counties, until metered data arrive.

**(iii) Cost per tonne with uncertainty**
1. **Annualise all components:**
   - Δcompensation at re-tender (real, net-to-gross corrected);
   - plus county land-side capex (Menon 2025 Table 4.8 values, or county investment budgets) annualised over 10 years (contract) and 40 years (grid);
   - plus Enova land-side grants (add back for resource cost);
   - plus NOx vessel grants (add back, because they were priced into bids);
   - minus state compensation (50 MNOK in 2025; 110 MNOK in 2020) for the county-net figure only.
2. **Divide by avoided tonnes from step (ii).**
3. **Report** fiscal (county) and resource-cost versions, with and without the CO2-tax transfer.
4. **Uncertainty:** bootstrap across connections, and run sensitivity on:
   - hybrid residual share (60–95%);
   - fallback of TED total value ÷ years vs actual payments;
   - the share of compensation growth not related to electrification. Oslo Economics found about 78% of pre-2015 growth came from price adjustment, capacity and other factors, so a matched control group is needed.

**Access actions and status**

| Source | Status | Action |
|---|---|---|
| Ferjedatabanken API | Login needed; traffic and revenue only | Email ferjedatabanken@skyttel.no |
| Statens vegvesen per-contract payments and energy reporting | Not public | Request under offentleglova via vegvesen.no "Innsyn etter offentleglova" |
| County payments and energy (Skyss, Møre og Romsdal, Nordland, Troms, Trøndelag/AtB, Kolumbus, Finnmark, Agder) | Not public | Requests under offentleglova |
| Doffin API | Free subscription key needed | Register on the Doffin developer portal |
| regjeringen.no documents (Prop. 1 S, DNV GL 2020, KMD 1701, hearing note) | Blocked in this sandbox | Fetch from an unrestricted network, or allow regjeringen.no and cms12.regjeringen.no |
| Enova grants 2012–2016 | Not located | Ask Enova (post@enova.no) for "Prosjektlisten 2012–2016" |

### Gaps
- I did not establish whether Statens vegvesen will release the internal energy table (Tab_Energiforbruk) or how long it would take.
- The match between TED notices and connections for 2014–2023 legacy notices is incomplete, because titles are generic and research-vessel charters share the CPV codes.
- Not verified: the reported 56 MNOK-per-connection DNV estimate in the 2023 hearing note, and Vestland's 350 MNOK/yr increase (both snippets only).
