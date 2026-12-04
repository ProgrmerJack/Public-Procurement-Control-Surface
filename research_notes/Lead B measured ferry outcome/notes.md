# Lead B: a measured outcome for the ferry zero-emission DiD

Checked 2026-12-04. Literature and access check only; no estimation. Small files are saved in `/home/user/zdata/leads/B/`.

## 1. SSB petroleum sales (marine gas oil, MGO)

### There is no public table by municipality
- The SSB API search ("petroleumsprodukt", "salg av petroleumsprodukter", "marine gassoljer", "anleggsdiesel") returns only national, county or buyer-group tables. No table with the title "Salg av petroleumsprodukter etter kommune og brukergruppe" exists.
- The statistics page lists the regional level as "Nasjonalt nivå". The text says "fordelt på fylke" (by county).
  - Source: https://www.ssb.no/energi-og-industri/olje-og-gass/statistikk/sal-av-petroleumsprodukt (saved as `ssb_petroleumsalg_page.txt`).

Relevant tables (metadata saved as `ssb_<id>_meta_v0.json`):

| Table | Content | Region | Industry | Unit | Years |
|---|---|---|---|---|---|
| 10449 | Annual final figures | County | Splits **50i Innenriks sjøfart** from 50.101/50.201/50.204 Utenriks sjøfart | 1 000 litres | 2009–2014 (closed) |
| 11185 | Annual final figures | County (old and new counties) | Only **50 Sjøfart** (domestic not split from international) | 1 000 litres | 2009–2020 (closed) |
| 13615 | Annual final figures; products 00–98 incl. 03 Marine gassoljer and 09 LPG/LNG; variables Total / Petroleum / Biodrivstoff | County (2024 counties) | 50 Sjøfart | 1 000 litres | 2020–2025 |
| 13585 | Monthly preliminary figures | Country only | Buyer group "66_67_83 Sjøtransport og marinaer" | million litres | 2021M01–2026M10 |
| 11174 | Monthly preliminary figures | County | Buyer group | million litres | 2010M01–2022M01 (closed) |

- API: `https://data.ssb.no/api/v0/no/table/<id>`. GET returns metadata; POST with a JSON query returns data. Both were tested and return HTTP 200.

### Microdata route
- The annual survey collects for each sale:
  - "Organisasjonsnummer til mottakar av varen"
  - "Adresse til mottakar"
  - "Postnummer for varelevering"
- SSB states: "SSB kan gje tilgang til datagrunnlaget (avidentifiserte eller anonymiserte mikrodata) ... til forskarar ... etter søknad og på vilkår."
- A municipality-level MGO series could therefore only come from an application for SSB microdata (from 2009 on, by delivery postcode and buyer organisation number). That route is untested and takes months.

### Location problem: exact quotes [read]
Source: SSB Notater 63/2012, Isaksen, Høie & Flugsrud, "Oljeselskapenes kunderegistre som kilde i petroleumsstatistikken". File: `ssb_notat_2012_63.pdf`. URL: https://www.ssb.no/emner/10/90/notat_201263/notat_201263.pdf

- p. 11: "Fylkesnummer settes vanligvis ut i fra leveringsadresse. Det vil imidlertid forekomme situasjoner hvor en kunde henter produktet i ett fylke og videreselger eller bruker det i et annet. ... Dette fører til at salget i praksis registreres der oljeselskapet leverer varen, og ikke nødvendigvis der hvor sluttforbruket finner sted."
- p. 12: "Det vil være rimelig å anta at videreforhandlere i større grad holder seg innefor et fylke, enn innenfor samme kommune. Ved aggregering på kommunenivå vil det derfor hefte større usikkerhet om fordeling av salget enn ved et grovere aggregeringsnivå (som fylke)."
- Summary: "En sammenligning av data for 2009 og 2010 viser imidlertid at det til dels er svært stor forskjell mellom kommunene målt i salg per innbygger. Enkelte kommuner har også svært store endringer fra 2009 til 2010."
- p. 6–7: "Om det faktisk er mulig å stedsfeste forbruket på en god måte og eventuelt spore effekter av klimatiltak i kommunene er imidlertid svært usikkert."

The current "Om statistikken" text on industry placement contains a ferry-specific point: "Eit busselskap kan til dømes både drive med busstrafikk og ferjetrafikk ... blir denne berre kopla opp mot ei næring". The industry and resale allocation also uses a "fordelingsnøkkel" (allocation key) for sales to resellers.

### Breaks and suppression
- **2021 revision.** At the 2021 publication, MGO and autodiesel were corrected for 2012–2019 because SSB had collected sales figures that were too low. Monthly MGO figures from 2020 on are not comparable with earlier periods.
- **Spring 2026.** The annual statistics moved to a new production system, re-run back to 2021, which "har ført til endringar i næringsfordelinga".
- **2014.** Products were reclassified, and annual sales were moved from buyer groups to SN2007 industries.
- **Domestic vs international shipping.** The split exists only in 10449 (2009–2014). Notat 63/2012 says domestic shipping was over-recorded at the expense of international shipping.
- **Confidentiality rule.** No cell is published with fewer than three units, or where one or two reporters dominate.
- In table 13615, county × Sjøfart × MGO is ".." ("for usikre til å publiseres") for Vestland, Møre og Romsdal and Nordland in **all** years 2020–2025. The national total for 2020 is also "..".
- In table 11185, Møre og Romsdal and Nordland for 2020 are ":" (suppressed).

### Noise: small published sample, county level (`ssb_11185_sample_sjofart_mgo.json`)
Table 11185, Sjøfart, Marine gassoljer, 1 000 litres:

| County | 2015 | 2016 | 2017 | 2018 | 2019 |
|---|---|---|---|---|---|
| Sogn og Fjordane | 63 729 | 52 145 | **2 309** (−96%) | 2 205 | 2 741 |
| Hordaland | 85 281 | 65 018 | 53 515 | 34 803 | **172 379** (+395%) |
| Møre og Romsdal | 33 175 | 19 209 | 7 909 | 8 134 | 4 040 |
| National | 374 375 | 301 234 | 336 014 | 314 486 | 299 759 |

- National year-to-year changes run from −20% to +17%.
- Table 13615, national: 2021 134 791; 2022 140 940; 2023 337 512 (+139%). This is a classification or production-system break.

Reading: the changes are much larger than any plausible ferry effect. They are consistent with sales moving between depots, resellers and classification codes. Even at county level the series cannot show a 24% fall.

## 2. Elhub open data (Energy Data API)

### Access and structure
- Dataset: `CONSUMPTION_PER_GROUP_MUNICIPALITY_HOUR`. Public, no authentication. Rate limit is 5 calls per second per IP.
- Endpoint: `https://api.elhub.no/energy-data/v0/municipalities/{kommunenr}?dataset=CONSUMPTION_PER_GROUP_MUNICIPALITY_HOUR&startDate=...&endDate=...`
- Portal: https://api.elhub.no/energy-data-api (a JavaScript single-page app; the dataset texts were read from its JS bundle).
- Fields: `startTime`, `endTime`, `consumptionGroup`, `quantityKwh`, `meteringPointCount`, `lastUpdatedTime`.
- Groups returned for municipalities: **business, industry, private**. The household/cabin split is not returned for this dataset.
- Group definitions from `/energy-data/v0/consumption-groups` (saved as `elhub_consumption_groups.json`):
  - business = "Same as Tertiary Industry" = "All section codes G through U. Also includes all consumption that has incorrect or missing NACE Code."
  - industry = primary + secondary. Secondary = "All industry section codes B through F", which **includes D (35, electricity supply)**.
  - private = household + cabin.
- **Time limit per call.** "The time period from startDate to endDate cannot exceed one day" (HTTP 400 otherwise). This holds with or without a municipality ID. The CSV export path returned 404.
  - A full pull is about 1 800 days × 120 municipalities ≈ 216k calls, or about 12 h at 5/s.
  - Alternatively, one call per day for all municipalities (about 275 kB per hour of data) is about 1 800 calls.
- **Start of data.** Tested on Brønnøy 1813: 2019-06-01, 2020-06-01 and 2020-12-31 return empty; 2021-01-01 returns data. **Data start 2021-01-01.**
- **Municipality codes.** Data use the 2024 codes (360 entries including 0000 "Ukjent tilhørighet") and are back-mapped. Haram 1580 returns data for 2021 although it was part of Ålesund 2020–2023. The old code 5401 returns empty.
- Unassigned consumption sits in 0000. In one hour on 2 Jan 2024 this was about 2.5 MWh business and 10.9 MWh industry.
- **No suppression observed.** Utsira, Fedje (7 industry metering points), Træna and Røst all return values.

### Which group ferry chargers fall in
- Classification follows the NACE code of the metering point's customer.
  - Operator as customer (NACE 50.1, section H) → **business/tertiary**.
  - County or Statens vegvesen as customer (84) → business/tertiary.
  - Power or grid company as customer (35, section D) → **industry/secondary**.
- No source was found that states which party holds ferry-charger metering points. Plan to track both business and industry.
- SSB 14490 note (2025 publication), an example of a reclassification revision: "Strømforbruk i «sekundærnæringer» i Meløy kommune har blitt nedrevidert for perioden 2020-2024 ... Mens strømforbruk i «tertiærnæringer» i Meløy har blitt opprevidert". Meløy has ferry connections; the cause is not stated.
- A route has two quays, often in different municipalities, and the charger may sit at one or both ends. The measured electricity therefore lands in the charger municipality, not necessarily in the municipality assigned AIS emissions.

### Before 2021: SSB annual municipal electricity tables (metered)
| Table | Source of data | Groups | Unit | Years |
|---|---|---|---|---|
| 10314 "Nettoforbruk av elektrisk kraft" | NVE eRapp to 2019; Elhub from 2020 | 00 alle; 10-50 Bergverksdrift og industri mv.; 60-70 Tjenesteyting mv.; 80 Husholdninger og jordbruk; 810-820; 830; 840 | GWh | 2010–2023 (closed) |
| 14490 "Forbruk av elektrisk kraft" | Elhub | 0 I alt; 1 Primær; 2 Sekundær; 3 Tertiær; 4 Husholdninger; 4.1 Boliger; 4.2 Hytter | GWh | 2020–2025 |

- 10314 uses period-specific municipality codes. For example, Gulen is 1411 to 2019 and 4635 from 2020; the old codes show 0 after the change. Users must harmonise to fixed boundaries for 2020 and 2024.
- **Break between tables.** For the same year (2020), Gulen shows "Tjenesteyting mv." = 44.6 GWh in 10314 but "Tertiærnæringer" = 19.5 GWh in 14490. Industry is 23.8 in 10314 vs Sekundær 49.0 in 14490. The groups are defined differently, so 10314 and 14490 cannot be spliced without the 2020–2023 overlap.
- From the SSB electricity page (https://www.ssb.no/energi-og-industri/energi/statistikk/elektrisitet, saved as `ssb_elektrisitet_page.txt`): "Ved publisering av tall for 2020 ble datakilden Elhub tatt i bruk for første gang. Tidligere var statistikken basert på eRapp ... det er kun marginale avvik på hovedstørrelsene". The groups follow SN2025 from 2026; SN2025 moves 41.1 from sekundær to tertiær.
- Confidentiality: the same SSB rule applies, but no suppression was seen in the spot checks (Utsira, Fedje, Træna).

### Noise in tertiary electricity, annual (my arithmetic on published SSB values)
Year-to-year change in "Tjenesteyting mv." (table 10314):

| Municipality | Period | SD (pp) | Median absolute change |
|---|---|---|---|
| Ålesund (1504) | 2011–19 | 3.1 | 3% |
| Brønnøy (1813) | 2011–23 | 4.4 | 3% |
| Høyanger (1416) | 2011–19 | 6.8 | 4% |
| Gulen (1411) | 2011–19 | 18.4 (mean +16%/yr, trend) | 18% |

- In 14490, tertiary in small municipalities moves ±10–30% in single years. Examples: Gulen −28% in 2022; Høyanger −23% and then +29%.
- Signal scale, from Fjord1 Berekraftsrapport 2024 [read, p. 35–37]: electricity was 113 035 MWh in 2023 and 123 980 MWh in 2024, across 24 fully electric connections. That is roughly 5 GWh per connection on average (my division; it varies widely by route).
- Tertiary consumption bases are about 14–45 GWh in small ferry municipalities and about 260 GWh in Ålesund. One charger is therefore roughly +10–35% of tertiary in a small municipality (above the noise) but about 2% in a town (inside the noise).

## 3. Third sources: operators and agencies
- **Fjord1 Berekraftsrapport 2024** [read p. 8, 35–37]. Company totals only:
  - Diesel "frå 17 millionar liter i 2023 til 14 millionar liter i 2024".
  - Electricity 113 035 → 123 980 MWh.
  - MGO budget: 13 611 t (2023 result), 11 813 t (2024 result).
  - It states "Fjord1 har god oversikt på energiforbruk for fartøya", so per-vessel data exist internally but are not published per connection.
- **Boreal Bærekraftsrapport 2024** [read, energy section]. Company totals only:
  - Electricity 53 476 MWh; fuel 337 179 MWh.
  - "vi måler faktisk forbruk i antall liter og kWh" (90.8% activity data).
- Norled 2024 report (issuu) and Torghatten: not opened. Issuu may be bot-gated.
- SSB article "Flere landstrømanlegg og ladestasjoner for ferjer" (11 Nov 2026) [read via fetch summary]:
  - It counts chargers by municipality and quay from Kystverket: about 101 chargers on 59 connections in Sep 2026.
  - It notes the count "sier ikke nødvendigvis hvor mye anleggene benyttes" (says nothing about how much the chargers are used).
- No Statens vegvesen, NVE, DNV, Menon or TØI report was found that publishes measured energy per connection or that uses SSB fuel sales or Elhub to measure ferry electrification [snippet-level searches only].
  - Possible leads, not opened: Menon 2025 for Samferdselsdepartementet (modelled energy need per connection); DNV 2020-0460.
- **Possible measured route.** Miljøkontrakter (environmental contracts) carry bonus or malus on energy use reported to the buyer (Fjord1 report, p. 37). Per-contract energy reports to fylkeskommuner or Statens vegvesen could be requested under offentleglova (Norway's freedom-of-information law). This is untested.

## Verdict
- **SSB MGO cannot work.**
  - No public municipal series exists.
  - County sjøfart MGO is suppressed or "too uncertain" for 2020–2025 in the key counties.
  - Pre-2020 county series jump by −96% and +395% from depot and reseller relocation.
  - SSB's own documentation says sales are recorded where the oil company delivers.
  - The only theoretical route is microdata by delivery postcode.
- **Electricity is the usable measured outcome.**
  - Annual, municipal, metered: SSB 10314 (2010–2023) plus 14490 (2020–2025).
  - Hourly: Elhub (2021+).
  - It covers all ~80 treated municipalities, with no suppression observed.
  - It can show the rise where the charger municipality is small, the charger sits in the measured group, and the contract started 2020+ (Elhub hourly: 2022+ starts).
  - It will not show a 24% fall in fossil fuel. It measures the electricity side only, at the charger end, in a group with 3–7% annual noise (up to 18% in small municipalities). There is also a 2020 definitional break between tables.
