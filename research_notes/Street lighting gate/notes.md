# Street lighting gate: feasibility check (one day, 2026-12-05)

Scope: verify rules from primary texts, locate and count data. No effect is estimated anywhere in this file. Counts are descriptive.

Evidence labels used on every statement:
- FILE = I saw rows in a file I downloaded or that is on disk.
- OPENED = I read the document (via the DILA legal dump, a PDF I converted to text, or a web page through the WebFetch tool, which returns a model-written summary of the page, not the page itself; where a quote is given it is from a document I extracted to text myself, not from a summary).
- SEARCH = only a search-result summary; nothing opened.
- NOT VERIFIED = my own belief or inference; not checked against a document or a file.

Data written to `/home/user/zdata/fr_lighting/` (one folder per source, each with SOURCES.md): `cerema/`, `ofgl/`, `dgfip_balances/`, `banatic/`, `legi/`, `decp_electricity/`, `ted_electricity/`. Scripts are in the session scratchpad only, not in the repo.

Blocked or refused access, with the exact error:
- `www.data.gouv.fr`, `static.data.gouv.fr`, `data.gouv.fr`, `geo.data.gouv.fr`, `ecologie.data.gouv.fr`, `object.files.data.gouv.fr`: plain `curl` ends with `curl: (35) Recv failure: Connection reset by peer` (TLS handshake reset at the egress proxy; the proxy log for two other hosts said `connect_unreachable` / `ws_closed_mid_exchange`). Tried once for the Cerema file (`https://www.data.gouv.fr/api/1/datasets/r/3d287eae-cdc9-4266-be3a-2e4eaaf481f2`), plus the dataset API; not retried after that. The WebFetch tool could read the dataset page, a separate route.
- `www.legifrance.gouv.fr`: HTTP 403 on the home page; not tried further, as instructed. `papers.ssrn.com` and `www.info.gouv.fr`: HTTP 403 through WebFetch. `www.cre.fr` electricity page: 404 (wrong URL guess; no second try).
- No CAPTCHA, login, or WAF was bypassed. No user-agent was changed.

---

## A. Rules from primary texts

Source for A1-A4: the DILA open-data LEGI "Freemium global" dump `Freemium_legi_global_20261108-140000.tar.gz` (1,260,809,118 bytes, from `https://echanges.dila.gouv.fr/OPENDATA/LEGI/`; gzip test passed). I streamed it once and pulled the XML of the Code de l'énergie articles `*337-*` and of the texts named below into `/home/user/zdata/fr_lighting/legi/extracted/`. The dump is a snapshot of 8 Nov 2026 (consolidated versions with start and end dates). The loi's own article 64 text is the version published in 2019; I did not compare it with the Journal officiel PDF. Label: OPENED for everything quoted below.

### A1. Eligibility for the regulated electricity tariff (TRVE): Code de l'énergie L. 337-7

Version in force 2020-01-01 to 2025-02-01 (LEGIARTI000039370352, created by loi n° 2019-1147 du 8 novembre 2019, art. 64). OPENED. Verbatim:

> I.-Les tarifs réglementés de vente d'électricité mentionnés à l'article L. 337-1 bénéficient, à leur demande, pour leurs sites souscrivant une puissance inférieure ou égale à 36 kilovoltampères : 1° Aux consommateurs finals domestiques, y compris les propriétaires uniques et les syndicats de copropriétaires d'un immeuble unique à usage d'habitation ; 2° Aux consommateurs finals non domestiques qui emploient moins de dix personnes et dont le chiffre d'affaires, les recettes ou le total de bilan annuels n'excèdent pas 2 millions d'euros. II.-Pour la souscription d'un nouveau contrat aux tarifs réglementés, les clients non domestiques attestent préalablement qu'ils remplissent les critères d'éligibilité mentionnés au 2° du I et portent la responsabilité du respect de ces critères d'éligibilité pour leur contrat d'alimentation. III.-Les clients finals non domestiques qui disposent d'un contrat aux tarifs réglementés de vente d'électricité sont tenus de le résilier dès lors qu'ils ne respectent plus les critères mentionnés au 2° du I [...]

English: Regulated tariffs are available, on request, for sites with subscribed power of 36 kVA or less, to (1) households and (2) non-household final consumers that employ fewer than ten people and whose turnover, receipts or balance-sheet total does not exceed EUR 2 million a year. New non-household contracts require a prior self-attestation; the customer carries responsibility for meeting the criteria; a customer who stops meeting them must cancel its regulated contract.

Previous version (2011-06-01 to 2020-01-01, LEGIARTI000023986696), verbatim: "bénéficient, à leur demande, aux consommateurs finals domestiques et non domestiques pour leurs sites souscrivant une puissance inférieure ou égale à 36 kilovoltampères" (no employee or receipts condition). OPENED.

Current version (from 2025-02-01, LEGIARTI000049406625): same employee and EUR 2 million test, but the 36 kVA limit is no longer in L. 337-7 itself (the "bleu" tariff in R. 337-18 still covers sites of 36 kVA or less). Not relevant to 2021-2023 but shows the text moved. OPENED.

### A2. Dates (loi 2019-1147, art. 64)

Verbatim, art. 64 XIII: "Les I et II de l'article L. 337-7 du code de l'énergie, dans leur rédaction résultant de la présente loi, entrent en vigueur le 1er janvier 2020 et le III du même article L. 337-7 entre en vigueur le 1er janvier 2021." OPENED.
Art. 64 VIII: "Jusqu'au 31 décembre 2020, les dispositions du code de l'énergie modifiées par le I [...] restent applicables dans leur rédaction antérieure à la présente loi aux contrats aux tarifs réglementés de vente d'électricité en cours d'exécution [...]". Art. 64 III speaks of "la fin de leur éligibilité aux tarifs réglementés au 31 décembre 2020". English: the new criteria apply to new contracts from 1 Jan 2020; existing contracts keep the old rule until 31 Dec 2020; the duty to cancel applies from 1 Jan 2021. So the "1 Jan 2021" in the design is correct as the end of the transition, not as the date the text was voted (8 Nov 2019). OPENED.

### A3. What "employees" and "receipts" mean for a commune

- L. 337-7 does not define either term for local authorities. OPENED (text above).
- Art. 64 II A 1° (transition only): the supplier counted "les clients non domestiques dont l'effectif, pour l'application de l'article 51 de la loi n° 2008-776 du 4 août 2008 de modernisation de l'économie, est inférieur à dix personnes, sur la base des entreprises et de leurs établissements publiée par l'Institut national de la statistique et des études économiques". English: headcount as in art. 51 of the 2008 LME law, taken from the Insee business register (Sirene). I did not open art. 51 of the 2008 law. OPENED for art. 64; NOT VERIFIED for art. 51.
- Décret n° 2022-1774 du 31 décembre 2022, art. 1 (as first published, version 2023-01-02 to 2023-02-05): "Les consommateurs finals non domestiques [...] éligibles au dispositif du VIII de l'article 181 [...] sont ceux qui emploient moins de dix personnes et dont le chiffre d'affaires, les recettes ou le total de bilan annuels n'excèdent pas 2 millions d'euros, pour leurs sites souscrivant une puissance inférieure ou égale à 36 kilovoltampères. Les critères d'emploi et de chiffres d'affaires s'entendent au sens de l'annexe I du règlement n° 651/2014 du 17 juin 2014." The second sentence is absent from the version in force from 2023-02-05 (décret n° 2023-61 du 3 février 2023 changed it; I did not read that decree's own text, only the dump's consolidated versions). OPENED.
- Attestation form annexed to the same decree (self-declaration by SIREN): "j'ai un chiffre d'affaires, des recettes ou un budget annuel de moins de 2 M€ et, cumulativement, j'emploie moins de 10 équivalents temps plein", assessed "sur la base du dernier exercice clos au 1er novembre 2022 pour les entités créées avant le 1er janvier 2022". English: turnover, receipts or budget under EUR 2 million and fewer than 10 full-time equivalents, judged on the last financial year closed on 1 Nov 2022 (that is, the 2021 accounts for a commune). OPENED.
- Ministerial answer to written question n° 1763 (Assemblée nationale, 16th legislature; question in the JO 4 Oct 2022 p. 4324; answer in the JO 20 Dec 2022 p. 6453), PDF I converted to text. Verbatim: "un bouclier tarifaire limitant la hausse des tarifs réglementés de l'électricité à 4 % en moyenne pour les collectivités de moins de dix agents, dont les recettes réelles de fonctionnement sont inférieures à 2 millions d'euros et dont la puissance du site de raccordement est inférieure à 36 kVA". English: the shield limited the average rise to 4 percent for authorities with fewer than ten staff, operating receipts ("recettes réelles de fonctionnement") below EUR 2 million, and sites under 36 kVA. This is the only text I found that ties "recettes" to the communal accounting concept. OPENED.
- Consequences for the design: (i) the headcount test is "fewer than ten people / agents / FTE" with no commune-specific rule in the law; the administration's operational reading (FTE, Insee register, self-declaration) is what decided. (ii) The receipts test is applied to the legal entity (SIREN) and, per the ministry, to real operating receipts. The OFGL aggregate "Recettes de fonctionnement" (see C) is close but not identical: OFGL says it includes recurrent receipts plus financial and exceptional ones, excluding asset sales (defs.json, FILE); I did not find what DGFiP or the suppliers actually used. NOT VERIFIED. (iii) Eligibility was self-attested, so the actual treatment is unobserved without supplier or CRE data.

### A4. The 2022-2023 price-shield measures for local authorities

All OPENED from the dump unless marked.

1. 2022 regulated-tariff shield. Loi n° 2021-1900 du 30 décembre 2021 (LFI 2022), art. 181 VI: "En 2022, par dérogation aux articles L. 337-4 à L. 337-9 du code de l'énergie, si les propositions motivées de tarifs réglementés [...] conduisent à ce que les tarifs dits « bleus » [...] majorés des taxes applicables après application de l'article 29 de la présente loi, excèdent de plus de 4 % ceux applicables au 31 décembre 2021, majorés des taxes applicables à cette date, les ministres [...] peuvent s'opposer [...] et fixer, par arrêté conjoint, un niveau de tarifs inférieur". English: ministers may override the energy regulator (CRE) proposals so that the "bleu" tariff including taxes rises no more than 4 percent over 31 Dec 2021. The text speaks of "consommateurs résidentiels définis à l'article R. 337-18"; the ministry's answer (A3) applies the 4 percent to small authorities, which I take as the working rule but did not verify in the arrêté itself (arrêté du 28 janvier 2022, cited by L. 337-7's links; I did not obtain it). Compensation of suppliers in art. 181 VIII covers TRVE volumes and residential market offers only. Tax side: décret n° 2022-84 du 28 janvier 2022, art. 1, sets reduced electricity excise rates "pour la période du 1er février 2022 au 31 janvier 2023", annex rates 0.5 to 1 EUR/MWh for most categories, under art. 29 LFI 2022. Hence: price cap for TRVE customers from about 1 Feb 2022 (start date of the tax annex is verified; the date of the arrêté on the tariff itself is NOT VERIFIED). Market-offer customers who were not residential got the tax cut but no energy-price cap in 2022.
2. 2023 regulated-tariff shield ("bouclier", sites at or under 36 kVA). Loi n° 2022-1726 du 30 décembre 2022 (LFI 2023), art. 181 VIII A: in 2023 ministers may set tariffs so that they do not exceed "de 15 %" the tariffs "applicables au 31 décembre 2022, majorés des taxes". VIII B 3°: suppliers' lost revenue is also compensated for "offres de marché destinées aux consommateurs finals résidentiels [...] et aux consommateurs finals non résidentiels définis au 2° du même I [de L. 337-7]". English: in 2023 the cap is 15 percent, and small non-household customers (including small communes) on market offers were also covered, unlike in 2022. Decree 2022-1774 art. 1 gives the eligibility (A3). The realised rise on 1 Feb 2023 and later is NOT VERIFIED (I did not open the arrêté; the 15 percent is the legal ceiling).
3. 2023 "amortisseur électricité" (market contracts above the shield scope). LFI 2023 art. 181 IX: suppliers "réduisent leurs prix de fourniture pour l'année 2023 pour les clients finals autres que ceux mentionnés au VIII". Décret n° 2022-1774 art. 3 I, 4°: eligible are "Les collectivités territoriales et leurs groupements" (all of them, no size condition), plus 1° private firms under 250 staff with turnover up to EUR 50 million or balance sheet up to EUR 43 million, 2° public-law bodies under 250 staff with receipts up to EUR 50 million, 3° bodies with over 50 percent public funding; from 2023-02-05 also 1° bis (small entities above 36 kVA). Art. 5 / CRE délibération n° 2023-53 du 2 février 2023 (PDF converted to text): "La quotité, le prix d'exercice et le plafond [...] sont fixés respectivement à 50%, 180 €/MWh et 320 €/MWh"; the CRE computes: reduction of half of the volume (within 90 percent of historical consumption) times the gap between the contract's average variable price and 180 EUR/MWh, capped at 320, so maximum aid 160 EUR/MWh; applies "pour l'année 2023"; customer attestation due by 31 March 2023 (moved to 30 June 2023 in the later consolidated version of art. 2 and 4). Not cumulable with the shield for a given site; cumulable with the "filet de sécurité". The 325 EUR/MWh first announced by the Prime Minister is in the ministerial answer (OPENED) and was replaced by 180 in the decree. English: the amortisseur halves the part of the price above 180 EUR/MWh, in 2023 only. Dates: 1 Jan to 31 Dec 2023.
4. "Filet de sécurité" (budget support, not a price rule). Loi n° 2022-1157 du 16 août 2022 (LFR 2022), art. 14: a 2022 grant to communes and EPCI whose gross savings were below 22 percent of "recettes réelles de fonctionnement" at end 2021, which lost more than 25 percent of gross savings in 2022 mainly from the civil-service pay rise and energy and food inflation, with potential financial indicator below twice the average for their population group; amount = 50 percent of the pay-rise cost plus 70 percent of the 2022 rise in energy, electricity, urban heat and food purchases; décret n° 2022-1314 du 13 octobre 2022 implements it. 2023 version: LFI 2023 art. 113 (grant if gross savings fell by more than 15 percent in 2023; amount tied to 50 percent of the energy cost rise minus 50 percent of the receipts rise; the text covers "budget principal et budgets annexes"); the ministry's answer states the envelope as EUR 430 million for 2022 and EUR 1.5 billion for 2023. Both articles show "ABROGE 2025-02-16" in the dump (repealed after use). Whether a given commune was eligible depends on its own accounts, not on contract timing.
5. Other measure named in the ministerial answer: tax on final electricity consumption cut from EUR 22.5 to EUR 0.5 per MWh until 31 January 2024 (OPENED in the answer; the décret 2022-84 annex confirms 0.5 for one category).

What price rise each group faced (legal ceilings only; realised bills not verified): small communes on the regulated tariff: at most 4 percent (2022) and 15 percent (2023). Small communes on market offers: no energy-price cap in 2022, shield-equivalent coverage in 2023. Large communes and all groupings on market offers: exposed in 2022 (excise cut only), amortisseur from 1 Jan 2023. Large communes on the regulated tariff: none, because they lost eligibility on 31 Dec 2020 (A2). Realised price paths per group: NOT VERIFIED.

### A5. Rules on night-time switch-off itself

- Arrêté du 27 décembre 2018 relatif à la prévention, à la réduction et à la limitation des nuisances lumineuses (JORFTEXT000037864346), as amended by arrêtés of 29 May 2019 and 24 December 2019. OPENED. Art. 1 a covers outdoor lighting "destiné à favoriser la sécurité des déplacements [...] en particulier la voirie". Art. 2 (switch-off hours): I covers only lighting of type (a) "liés à une activité économique et situés dans un espace clos non couvert ou semi-couvert" (off at most 1 hour after the activity stops, back on at 7:00 at the earliest); II heritage lighting and parks off by 1:00; III non-residential buildings off by 1:00 (2019 version); IV car parks. There is no hour at which public road lighting must be switched off. English: the 2018 rule sets hours for private, heritage, building and car-park lighting, not for municipal street lighting. Art. 3 sets technical limits (for example under 1 percent of light above the horizontal for new luminaires). Art. 8: installations commissioned after 1 Jan 2020 are bound from that date; older installations: art. 2 (except III) from 1 Jan 2021, luminaires with over 50 percent upward light replaced by 1 Jan 2025. So street-lighting hours stayed a local decision (mayor's police power, which I did not check in the CGCT). NOT VERIFIED for the CGCT part.
- Autumn-2022 "plan de sobriété" (6 Oct 2022): SEARCH only. A search summary reports the plan targets a 10 percent drop in energy consumption over two years and promotes night switch-off (for example 23:00-5:30 outside main roads) and LED, with no obligation or sanction for communes. I could not open the press kit (the `dp-plan-sobriete.pdf` URL returned 404; the ecologie.gouv.fr page returned no text on lighting). Treat as a recommendation, NOT VERIFIED.

Data that follow from A: the legal eligibility variable is firm-level (SIREN) and per site (36 kVA); only the commune-level receipts (FILE, section C) and a headcount (not found) can be rebuilt from open data; contract start and end dates need DECP or supplier data (section D).

---

## B. Outcome file (Cerema "extinction de l'éclairage public")

### B1. Download attempt and what I obtained
- Dataset page (OPENED via WebFetch summary): "Cartographie nationale des pratiques d'éclairage nocturne", Cerema, Licence Ouverte 2.0, one file `carte_extinction_maille_communale_2026.gpkg` (GeoPackage, 113.7 MB, file dated 15 June 2026, dataset updated 12 August 2026), a technical report `Rapport_technique_cartographie_extinctions_2026.pdf` said to accompany it (not in the page's file list), a form for corrections, contact satellite@cerema.fr.
- Plain `curl` to the file URL: `curl: (35) Recv failure: Connection reset by peer`. Stopped on that host (see top).
- Other official host that worked without login: Cerema's own public ArcGIS service. I found it from the public dashboard JSON (`cartagene.cerema.fr/portal/sharing/rest/content/items/e811c1f42ea846a68dedcf94946dc5a3/data?f=json` -> web map `1f4b7512c9464eaea1da23a63b7ac3df` -> feature service `COUCHE_FRANCE_ENTIERE_MAJ_2026`, layer 1 `vecteur_extinction_communes`, layer 0 `vecteur_extinction_clusters`). I queried layer 1 without geometry, 18 pages of 2,000. FILE: `/home/user/zdata/fr_lighting/cerema/cerema_communes_attrs.json`, 34,875 rows, 34,875 distinct `code_insee`. Service item modified 2026-06-01; dashboard item 2026-06-15. I did not compare it with the .gpkg (not obtained). The class counts equal the published headline numbers (below), so it is almost certainly the same release. Layer 0 (infra-communal clusters, 211,548 features, count only) not downloaded.
- Technical report: not obtained. Searched; the PDF is only linked from data.gouv.fr. The dashboard's text widget says "Télécharger la carte et le rapport technique" with a link to the data.gouv.fr dataset. A GitHub README by a third party (OPENED via WebFetch summary) names the report: "Développement d'un outil de détection de l'extinction nocturne par données satellites VIIRS" (Cerema pôle satellite, DarkSkyLab, OFB).

### B2. What the file contains (FILE unless marked)
- Unit: commune (INSEE code, `code_dep`, `code_reg`, `population`), 34,875 rows, including 129 in overseas departments (`code_dep` starting 97). Join check (FILE): 34,862 of 34,875 match OFGL `insee` for 2019; 34,794 BANATIC member communes match OFGL SIREN for 2021; INSEE-code changes from commune mergers explain the rest (NOT VERIFIED).
- Fields: `changes_ep` (class code), four date-list strings `d_extinct`, `d_renov`, `d_abandon`, `d_extens` (format `YYYY-MM`, comma-separated if several, blank otherwise), and 144 monthly radiance values `f2014_01` ... `f2025_12` for every commune, also for unclassified ones. Units are nW cm-2 sr-1 per the third-party README (OPENED via summary); the service itself carries no unit label or metadata (its metadata XML is an empty stub).
- Class code (coded-value domain in the service, FILE, and legend text in the dashboard, FILE): E extinction "hautement probable" de l'EP; R rénovation du parc et/ou extinction partielle; D extension de l'EP; X pas de changement détecté; HT = "Zone non éclairée ou pas détectée par satellite (radiance nocturne trop faible)"; combinations AE, ER, DR, ADE, DE, AER, DER, ADER mean several changes in sequence (A = abandon of the switch-off; legend says an "abandon" can also be read with "extension").
- How detection works (what I could open): an algorithm on monthly VIIRS night-time radiance 2014-2025 detects changes "en cœur de nuit" (data.gouv page via WebFetch summary; Cerema news page). The same pages say the satellite sees the core of the night, "entre 2h et 4h", so later or partial schedules are not captured (OPENED via WebFetch summary). Third-party 2022 slides (OPENED, PDF text): VIIRS-DNB pixel 375-750 m, passage "vers 2h", unit nW cm-2 sr-1 (generic, not the Cerema method).
- Minimum brightness needed to classify: NOT FOUND in any document I opened. The only statement is the HT legend ("radiance nocturne trop faible"). Descriptive facts from the file: HT communes have a median of the 144 monthly values of 0.048 (99th percentile 0.395) and a median of their maximum month of 0.675 (99th percentile 1.19); classified communes have a median monthly mean of 1.61 (1st percentile 0.25). These are distributions, not the threshold.
- Known limitations as stated by Cerema (OPENED via WebFetch summaries of Cerema, Banque des Territoires, maire-info pages): satellite cannot separate public from private lighting; a detected "total switch-off" does not guarantee all lamps are off, especially after LED renovation; "extinction partielle" and "rénovation d'ampleur" are not separated; the algorithm may flag false changes in communes with strong private lighting (industry, greenhouses); many small communes are not studied because too dim ("trop peu lumineuses pour être détectées par satellite à cette échelle"); in Mayotte detected "extinctions" after cyclone Chido are destroyed infrastructure; data stop at mid-2025 (events up to 2025-07 in the file).

### B3. Counts (FILE)

Communes by class `changes_ep` (34,875): HT 12,102; E 10,319; X 7,248; R 2,396; ER 1,511; D 554; AE 386; DE 220; AER 57; DR 36; DER 30; ADE 15; ADER 1. Classified (not HT): 22,773. Communes with at least one extinction event date: 12,539. These equal the figures in the Cerema news (22,773 analysed; 12,539 total extinctions since 2014; OPENED via summary). Summary files: `cerema/summary_class_counts.csv`, `cerema/summary_events_by_quarter.csv`.

Events by year of the estimated date (an event is one date in a list; a commune can have several):

| Year | extinction (d_extinct) | renovation/partial (d_renov) | abandon (d_abandon) | extension (d_extens) |
|---|---|---|---|---|
| 2014 | 285 | 118 | 0 | 101 |
| 2015 | 1,079 | 412 | 2 | 82 |
| 2016 | 875 | 328 | 2 | 63 |
| 2017 | 865 | 467 | 7 | 54 |
| 2018 | 987 | 555 | 11 | 74 |
| 2019 | 796 | 493 | 18 | 71 |
| 2020 | 634 | 309 | 15 | 43 |
| 2021 | 829 | 307 | 23 | 99 |
| 2022 | 4,543 | 927 | 33 | 124 |
| 2023 | 2,389 | 938 | 44 | 39 |
| 2024 | 364 | 160 | 146 | 81 |
| 2025 (to July) | 73 | 30 | 165 | 76 |
| Total events | 13,719 | 5,044 | 466 | 907 |

Extinction events by quarter around the price spike (FILE): 2021Q1 203, Q2 142, Q3 231, Q4 253; 2022Q1 116, Q2 312, Q3 765, Q4 3,350; 2023Q1 1,166, Q2 373, Q3 412, Q4 438; 2024Q1 140, Q2 138, Q3 24, Q4 62; 2025Q1 33, Q2 15, Q3 25. Full quarterly table for all four event types: `cerema/summary_events_by_quarter.csv`. Number of communes whose first extinction date falls in 2022: 4,077; in 2023: 2,076.

---

## C. Exposure data (commune level)

### C1. Annual operating receipts
- Source: OFGL open data portal (`data.ofgl.fr`, Explore API v2.1, no key), dataset `ofgl-base-communes-consolidee` ("Comptes consolidés des communes 2018-2025"), aggregate "Recettes de fonctionnement". FILE: `ofgl/ofgl_communes_consolidee_recettes_fonct_2018_2025.csv`, 279,865 rows (communes per year: 2018 35,356; 2019 34,966; 2020 34,968; 2021 34,965; 2022 34,955; 2023 34,945; 2024 34,932; 2025 34,778). Columns include INSEE code, SIREN, `montant_bp` (principal budget), `montant_ba` (annexes), `montant_flux` (flows between budgets), `montant` = `montant_bp + montant_ba - montant_flux` (checked on every row), population `ptot`. 7 rows are category "PARIS". Also `ofgl/ofgl_communes_consolidee_frais_personnel_2018_2025.csv` (personnel expense; a proxy, not a headcount).
- DGFiP accounting data: the dataset family `balances-comptables-des-communes-en-YYYY` exists on `data.economie.gouv.fr` (about 7 million rows per year, 2010-2025; FILE listing). I downloaded only account 60612 (electricity expense in the M14 chart; label from my knowledge) for 2018-2023 into `dgfip_balances/` (30,635 to 31,180 rows in each of 2018-2021 and 2020, 27,417 in 2022, 34,777 in 2023; exact counts in `dgfip_balances/SOURCES.md`); not analysed. This is an exposure-intensity measure that could be used later. Full 2019/2021 balances not downloaded (not needed for receipts).

Communes by operating receipts (EUR) from the file, all rows `categ` Commune or PARIS, cutoffs inclusive at the lower bound:

| Year | Measure | 1.0-1.5 M | 1.5-2.0 M | 2.0-2.5 M | 2.5-3.0 M | below 2 M | 2 M or more |
|---|---|---|---|---|---|---|---|
| 2019 | consolidated (`montant`) | 2,249 | 1,238 | 780 | 561 | 29,935 | 5,031 |
| 2019 | principal budget (`montant_bp`) | 2,187 | 1,109 | 750 | 518 | 30,166 | 4,800 |
| 2021 | consolidated | 2,289 | 1,239 | 823 | 551 | 29,843 | 5,122 |
| 2021 | principal budget | 2,239 | 1,154 | 749 | 528 | 30,097 | 4,868 |

Other years in `ofgl/receipts_band_counts_2018_2023.csv` (2022 consolidated: 2,376 / 1,389 / 825 / 562; 2023: 2,434 / 1,456 / 819 / 576). Of communes with 2019 receipts below EUR 2 million, 176 are at or above it in 2021; of those at or above in 2019, 85 are below in 2021 (FILE, consolidated measure), so the threshold is crossed by a few hundred communes between years. In the EUR 1.5-2.5 million band 1,931 (2019), 1,972 (2021) and 2,141 (2023) communes are classified by Cerema (not HT) after matching on INSEE code (matching: 2,016 / 2,059 / 2,273 communes in the band, of which 85 / 87 / 132 are HT; FILE). Caveat: whether the legal test used consolidated, principal-budget or "recettes réelles" is NOT VERIFIED (see A3).

### C2. Employees per commune
- Result: no open commune-level headcount file located or downloaded. Cross-tabulation (receipts above or below EUR 2 million by 10 employees) NOT PRODUCED.
- What I tried: SEARCH (two searches): DGCL and Insee publish territorial-civil-service headcounts from SIASP only at national, regional and departmental level; commune-level SIASP needs secure access (CASD) according to a CNFPT report (SEARCH); no open "rapport social unique" by commune found (SEARCH). Sirene (Insee business register) holds a headcount bracket per legal unit for communes (legal category 7210) but the stock files sit on data.gouv.fr (blocked; `files.data.gouv.fr` paths I tried returned 404; `recherche-entreprises.api.gouv.fr` closed the tunnel; `api.insee.fr` needs registration, which I did not do). A search summary says Sirene headcounts are brackets, only filled where surveys exist since 2020 (SEARCH); public-sector coverage NOT VERIFIED.
- The legal operational source of headcount was the Sirene-based transition rule (A3), so Sirene is the natural file; supplier or CRE SIREN-level eligibility lists also exist by law (décret 2022-1774, art. 4: suppliers send CRE a SIREN-level list; CRE sends DGFiP a summary file; OPENED) but are not public as far as I know (NOT VERIFIED).

### C3. Energy syndicate and purchasing-group membership (BANATIC)
- Source: BANATIC (Ministry of the Interior). The site's export page links a national pre-generated file; I downloaded it (public link, no login): `banatic/banatic_france.bin` (xlsx, 80 MB; export date not stated in the file; site API says "budget_commune 2026"). I parsed it by streaming: `banatic/banatic_members_selected.csv`, 147,483 rows (one row per groupement and member). The competence list (127 entries, `referentiel_competences.json`) includes code 1005 "Concession de la distribution publique d'électricité" and 1030 "Eclairage public" as columns (value OUI / NON, and for 1030 also "délégué" and "avec intérêt communautaire").
- Counts (FILE; 34,875 communes are members of at least one groupement): communes in a groupement with competence 1005: 32,608 (282 groupements); with competence 1030: 27,493 (275 groupements); in groupements with both: 26,250 (153 groupements); with either: 33,406. Restricting to syndicate types (SMF, SMO, SIVU, SIVOM): 29,597 communes in 154 syndicates with 1005; 25,423 communes in 125 syndicates with 1030. Main groupement types for 1030: SMF 16,076 member rows, SIVOM 4,279, SMO 4,051, CC 1,968, SIVU 1,198, CA 1,125, METRO 791, CU 625 (rows, a commune can appear in more than one type).
- What it does not record (FILE: no column): which commune joined a syndicate's purchasing group for the supply of electricity (a group purchase is a different thing from the concession competence 1005 or the lighting competence 1030) and the contract dates. Those need the syndicates' own documents. NOT VERIFIED whether syndicates with 1005 run purchasing groups; I did not open any syndicate document (a search summary noted that many energy syndicates also hold the optional lighting competence; SEARCH).
- Interpretation for the design: 1030 tells who runs the lighting network (commune, syndicate or EPCI), which matters for who decides to switch off; it is not a purchasing-group indicator.

---

## D. Who buys the electricity (French awards for CPV 0931xxxx)

Deviation from the brief: the two named parquet files cannot select CPV 0931. `procurement_awards_2012_2023.parquet` has only the 2-digit CPV division; its French TED rows contain no division 9 at all (lowest division is 14; FILE), so energy and fuel awards are absent. `eforms_can.parquet` has `cpv2` and `buyer_name` but no 8-digit CPV (77 rows with division 9 for France, all 2024). I therefore used the raw files on disk: `/home/user/zdata/tedcsv/can_2012..2023.parquet` (TED contract award notices, 8-digit CPV, buyer name, buyer town, national ID) and `/home/user/zdata/eforms_api/` and `/home/user/zdata/eforms_2026/` (eForms notices, 2024-01 to 2026-11). A notice is selected if its main CPV, or any additional CPV, starts with 0931. Year = dispatch date. Derived files in `ted_electricity/`.

### D1. Counts by year (notices, FILE)

| Year | Notices with any CPV 0931 | of which main CPV 0931 | Award rows (lot x winner) |
|---|---|---|---|
| 2017 | 282 | 95 | 593 |
| 2018 | 358 | 131 | 744 |
| 2019 | 461 | 195 | 984 |
| 2020 | 357 | 177 | 818 |
| 2021 | 362 | 189 | 887 |
| 2022 | 324 | 155 | 736 |
| 2023 | 368 | 208 | 675 |
| 2024 (eForms) | 203 | | |
| 2025 (eForms) | 243 | | |
| 2026 to Nov (eForms) | 137 | | |

Not all of these are electricity-only: any CPV can include CPV 0931 as an extra line. The eForms files lack an award-row field, so I give notices only. The EU thresholds mean a commune that buys alone below about EUR 215,000 (supplies) does not appear (NOT VERIFIED threshold value).

### D2. Buyer type by name pattern (notices, FILE; pattern rules are mine and rough)

Buyer classes use regex rules on the buyer name (commune or ville or mairie; métropole, communauté or agglomération; syndicat with énergie or électricité or SDE-type acronyms; département; région; purchasing bodies such as UGAP; other public bodies such as hospitals, housing offices, ministries; other). Check: the "other" class still contains energy syndicates with unusual names and some firms (EDF, Enedis). Any-CPV notices:

| Year | commune | metropole / communauté | energy syndicate | département | région | purchasing body | other syndicate | other public body | other | total |
|---|---|---|---|---|---|---|---|---|---|---|
| 2017 | 56 | 34 | 17 | 13 | 5 | 2 | 0 | 60 | 95 | 282 |
| 2018 | 89 | 52 | 15 | 17 | 8 | 14 | 3 | 67 | 93 | 358 |
| 2019 | 99 | 64 | 24 | 25 | 23 | 2 | 10 | 79 | 135 | 461 |
| 2020 | 79 | 40 | 24 | 16 | 9 | 4 | 5 | 77 | 103 | 357 |
| 2021 | 102 | 55 | 15 | 14 | 6 | 8 | 4 | 72 | 86 | 362 |
| 2022 | 71 | 48 | 14 | 12 | 3 | 21 | 6 | 48 | 101 | 324 |
| 2023 | 82 | 53 | 15 | 13 | 7 | 15 | 13 | 68 | 102 | 368 |
| 2024 | 55 | 30 | 15 | 6 | 7 | 2 | 6 | 41 | 41 | 203 |
| 2025 | 72 | 35 | 12 | 7 | 3 | 8 | 5 | 40 | 61 | 243 |

(2017-2023 from TED notices, 2024-2025 from eForms.) The main-CPV subset gives the same pattern (2017-2023 totals: commune 241, metropole/communauté 160, energy syndicate 104, purchasing body 64, département 36, région 13, other syndicate 31, other public body 177, other 324; total 1,150).
About 23 percent of notices come from commune-type names directly (2017-2023: 578 of 2,512). Energy syndicates are a small share of notices (124 of 2,512), though a syndicate's group purchase can serve many communes (NOT VERIFIED which communes).

### D3. Distinct communes as direct buyers
- TED 2017-2023: 578 notices from commune-type names; 384 distinct name keys (after stripping "commune de", "ville de" and so on); of 268 notices with a national ID, 168 distinct SIREN. eForms 2024-2025: 127 commune-type notices, 106 distinct name keys. Union of name keys 2017-2025: 444. These are upper bounds on identity (spelling variants) and the TED figure covers only above-threshold buying. FILE.
- DECP (see D5): 1,355 distinct communes (matched to the OFGL commune SIREN list) as buyers of CPV 0931 contracts notified 2019-2025 (FILE).

### D4. Contract start dates and duration
- TED CAN files on disk (2012-2023): no start date and no duration field in the columns I read (columns listed in `ted_electricity/SOURCES.md`; I did not check the unread columns of the raw TED XML). FILE.
- eForms 2024-2026: duration (`BT-36-Lot`) present in 219 of 583 French electricity notices (38 percent); values such as 48 months (39 notices), 24 months (16), 36 months (15), 12 months (13), 4 years (10); no start-date field in the extract. FILE.
- DECP gives a notification date and a duration in months (D5), but not the date supply starts.

### D5. French national award data (DECP) on disk
Files `/home/user/zdata/fr_decp/decp-2019.json` (803,487 contract records) and `decp-global.json` (731,223 records). The folder also holds `decp_food_catering.parquet` (food catering only; not used). I extracted CPV 0931 rows into `decp_electricity/` (24,686 rows incl. lighting CPV prefixes and duplicates; 8,213 electricity rows after dropping 1,600 duplicate keys across all CPVs; the two files overlap).

Electricity contracts by year of notification and buyer class (buyer SIREN matched to OFGL commune SIRENs and to BANATIC groupement SIRENs; FILE):

| Year | commune | EPCI (CC / CA / CU / METRO) | energy syndicate | other syndicate | département (SIREN 22) | other / unknown | total |
|---|---|---|---|---|---|---|---|
| 2018 | 38 | 9 | 0 | 2 | 1 | 32 | 82 |
| 2019 | 261 | 91 | 24 | 56 | 44 | 210 | 686 |
| 2020 | 328 | 117 | 8 | 44 | 33 | 197 | 727 |
| 2021 | 450 | 131 | 4 | 90 | 46 | 164 | 885 |
| 2022 | 590 | 195 | 14 | 75 | 37 | 175 | 1,086 |
| 2023 | 751 | 238 | 11 | 190 | 24 | 172 | 1,386 |
| 2024 | 849 | 244 | 17 | 164 | 44 | 258 | 1,576 |
| 2025 | 688 | 242 | 18 | 162 | 30 | 224 | 1,364 |
| 2026 (partial) | 180 | 71 | 3 | 66 | 21 | 71 | 412 |

The growth over time mostly reflects more reporting, not more purchases (NOT VERIFIED); DECP also includes subsequent contracts under framework agreements (commune rows by nature: contrat 3,464; accord-cadre 395; marché subséquent 262; marché de partenariat 16).
What DECP adds over TED: (i) many more commune buyers, including below EU thresholds (1,355 distinct communes against 444 name keys); (ii) a buyer SIRET that links exactly to commune SIREN and so to Cerema through OFGL; (iii) notification date and duration: for 4,125 commune contracts with a usable date and duration of 1 to 120 months, median duration 24 months, 36 percent last 12 months or less, 1,413 distinct communes; 241 of them hold a contract notified before 2022-01-01 and ending after it (notification date plus duration; not supply start), 295 hold a contract ending in 2022 or 2023, 556 hold a contract notified in 2022 or 2023; (iv) amounts and procedure. Weaknesses: duration has gross errors (12 commune rows above 120 months, one of 44,700); the amount field has a value of 1e14; no supply start date; no price formula (fixed or indexed to the market); coverage depends on communes publishing (small communes are often exempt below EUR 40,000, NOT VERIFIED).

---

## E. LED arm (street-lighting awards, EU data)

CPV list: 34928500, 34928510, 34928530, 34993000, 50232100, 50232110, 45316110, 31527200, 31527260 (main or additional CPV). FILE: `ted_electricity/ted_streetlight_cpv_all_countries_2012_2023.parquet` (TED notices) and `eforms_streetlight_cpv_all_countries_2024_2026.parquet`. Same deviation as in D: `procurement_awards_2012_2023.parquet` and `eforms_can.parquet` do not carry 8-digit CPV, so I used the raw TED and eForms files.

TED notices 2012-2023: 11,256 notices (22,876 award rows), 32 countries; 7,650 notices in 2017-2023. Notices by country and year (any CPV), top countries (FILE):

| Country | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2012-2023 total |
|---|---|---|---|---|---|---|---|---|
| FR | 370 | 354 | 410 | 285 | 295 | 303 | 313 | 3,855 |
| PL | 144 | 183 | 155 | 185 | 199 | 293 | 262 | 1,885 |
| ES | 67 | 97 | 131 | 137 | 135 | 146 | 111 | 1,007 |
| DE | 51 | 68 | 70 | 68 | 79 | 60 | 76 | 744 |
| NL | 34 | 38 | 48 | 38 | 43 | 57 | 48 | 437 |
| IT | 33 | 50 | 48 | 49 | 53 | 32 | 40 | 428 |
| UK | 43 | 37 | 41 | 29 | 11 | 8 | 8 | 377 |
| SE | 18 | 28 | 30 | 25 | 21 | 33 | 32 | 282 |
| RO | 9 | 10 | 30 | 33 | 42 | 54 | 41 | 273 |
| CZ | 8 | 12 | 4 | 11 | 17 | 22 | 48 | 201 |

Further countries with 90 or more notices in 2012-2023: HU 198, GR 185, BG 170, DK 157, NO 143, BE 102, LT 97, SI 96, LV 94, HR 93. Main-CPV only: 5,982 notices (FR 1,679; PL 780; ES 698; DE 428; IT 390; NL 349). Counts by CPV code (award rows): 50232100 4,547; 34928500 1,626; 45316110 1,557; 34993000 1,275; 31527200 687; 31527260 521; 34928530 501; 34928510 371; 50232110 239.
eForms notices 2024 to Nov 2026 (all countries, by buyer country, three-letter code): 3,803 in total across 30 countries; 2024: 1,220 (plus 5 dispatched in late 2023); 2025: 1,357; 2026 to Nov: 1,221. Top: FRA 827 (281 / 318 / 228 for 2024 / 2025 / 2026), POL 775, ESP 406, CZE 342, DEU 275, ROU 155, NLD 146, LVA 115.

Can a notice be mapped to a municipality? FILE results:
- TED 2012-2023: buyer town (`CAE_TOWN`) is filled for 100 percent of the 11,256 notices; national ID (`CAE_NATIONALID`) for 42.3 percent (FR 30 percent, PL 29 percent, DE 5 percent, IT 6 percent, UK 3 percent, ES 81 percent, NL 86 percent, CZ 98 percent). The extract has no postal code and no NUTS-3 column (not among the 45 columns of `can_20xx.parquet`; whether the raw TED XML had them I did not check). A town string is a name, not a code: it can be the head office of a regional body, a central agency or a utility, so name-matching to a municipality list is needed and unverified. In France 2017-2023: 2,330 notices, of which about 881 from commune-type names, 602 from metropoles and communautés, 157 from energy syndicates.
- eForms 2024-2026: `buyer-identifier` is present for 99.4 percent of street-lighting notices, buyer name for 100 percent; no town, postal code or NUTS field in the extract on disk (I listed the JSON keys of a sample of 8 monthly files from `eforms_api`, `eforms_2026` and `eforms_pivot`: only buyer name, buyer identifier, buyer legal type and country are present). So an exact buyer location needs a re-pull from the TED API (fields for buyer town, postcode, NUTS) or the identifier registers of each country.
- Radiance side: not examined (no VIIRS file on disk).

---

## F. Prior work (three searches; only what I opened)

1. Beaudet (author page `chloebeaudet.github.io/research`, OPENED via WebFetch summary, no dates given on the page; both are "work in progress"):
   - "Identifying public lighting switch-offs from space: A breakpoint detection approach using VIIRS data" (Beaudet, Kyba, Castets): VIIRS monthly radiance 2012-2023, breakpoint algorithm plus a random-forest classifier, 88.6 percent accuracy, mainland municipalities with over 1,500 inhabitants; 64.4 percent of them switched off lighting in the period, 53.5 percent after July 2022 (the summary's wording is ambiguous on the denominator); smaller, less dense and left-leaning municipalities more likely to switch off.
   - "The Dark Night Rises: the impact of switch-off policies on crime" (Beaudet): municipality-year crime data 2017-2023, staggered difference-in-differences, no significant effect on most crime types, a small rise in burglaries (about 0.35 per 1,000 dwellings), concentrated in dense municipalities.
   Finding for the gate: the satellite outcome and its timing around 2022 are already used in a working paper; the crime paper uses a "novel national database of public lighting switch-offs" (not named). The pages do not mention tariff eligibility or contract timing as an explanatory variable (not stated, therefore NOT VERIFIED either way).
2. Cerema, Banque des Territoires and maire-info articles (OPENED via WebFetch summaries): about 30 percent of total extinctions were introduced in September to December 2022; Cerema ties the slowdown in new switch-offs in 2024-2025 to somewhat lower energy costs and to smart-lighting systems; the 2026 update says nothing quantitative on causes. Descriptive only, no estimate.
3. Not opened, therefore SEARCH only: SSRN 7403127, "Satellite-based detection of street lighting policies changes over twelve years in France" (Castets, Deverchère, Bousquet Borrut, Mure, Buhler, Vauclair, Busson; the fetch returned 403). The search snippet reports 73 percent of studied municipalities with complete or partial switch-off and ties the timing to autumn 2022. Also SEARCH only: Enedis observatory pieces reporting an "historic" drop of about 20 percent in public-lighting consumption in the first half of December 2022 (descriptive, not a study); an MDPI paper on Polish communes using VIIRS (switch-off lowers radiance; unopened); a PSE working paper by Astier on French market design in the 2022 crisis (SEARCH; households and national system, not municipalities).
4. Municipal exposure to electricity prices: my search found no empirical study of French communes' contract exposure to the 2022 spike (SEARCH only; negative result, not proof of absence). The government answer (A3) and OFGL give the descriptive background (filet de sécurité of EUR 430 million for 2022 and EUR 1.5 billion for 2023).

---

## What a person must do

1. Open `https://www.data.gouv.fr/datasets/683ef7d1be0f78757411a7fd` in a normal browser and save the GeoPackage and the technical report PDF (`Rapport_technique_cartographie_extinctions_2026.pdf`) into `/home/user/zdata/fr_lighting/cerema/`; then check that the GeoPackage attribute table equals `cerema_communes_attrs.json` (34,875 rows) and read the report for the detection threshold, the overpass handling, the minimum radiance, the validation accuracy and how the dates are chosen. This host is unreachable from this machine (connection reset).
2. Obtain commune headcounts: download the Sirene stock "StockUniteLegale" from data.gouv.fr (in a browser) and keep legal category 7210 with `trancheEffectifsUniteLegale` and `anneeEffectifsUniteLegale`; judge how often the field is empty for communes. If it is mostly empty, ask DGCL or DGAFP whether a commune-level headcount (SIASP or the "rapport social unique") exists, or use personnel expense as a proxy and say so. Without it, the 2 x 2 table (receipts x headcount) cannot be built.
3. Decide with a lawyer or the administration what "recettes" meant in practice (consolidated receipts, principal budget, or "recettes réelles de fonctionnement") and the reference year (the form says last financial year closed at 1 Nov 2022); consider asking CRE or DGFiP for the SIREN-level file of shield-eligible clients (décret 2022-1774, art. 4) or the supplier declarations.
4. Contract timing: ask the energy syndicates and the main purchasing groups (and UGAP) for member lists and contract start and end dates; BANATIC does not hold purchasing-group membership. Check the DECP rows (the 2022 notifications) against the contract start date, since DECP has only the notification date and noisy durations.
5. Check the legal quotes against Légifrance in a browser (my copy is the DILA dump of 8 Nov 2026); in particular the arrêté of 28 January 2022 and the arrêtés fixing the February and August 2023 regulated tariffs, to confirm the realised rises (4 percent and 15 percent were only the legal ceilings), and art. 51 of the 2008 LME law for the headcount definition.
6. LED arm: re-pull buyer town, postcode and NUTS-3 for street-lighting notices from TED (API or full XML); the files on disk lack postcode and NUTS. Obtain VIIRS monthly radiance for the EU if the arm is kept.
7. Open the Cerema infra-communal layer (layer 0, 211,548 clusters) only if sub-commune analysis is wanted; it was not downloaded.
8. Read the SSRN paper 7403127 and the two Beaudet working papers in full before deciding novelty: they already use the same outcome and the same period.

---

# Gate run (2026-12-05)

Script `scripts/revival/r49_street_light_gate.py`; numbers in `results/revival/r49_street_light_gate.json`. Plan: `results/revival/R49_STREET_LIGHT_PLAN.md`. Pre-2022 outcome data only: the script drops every radiance month and every switch-off date from 2022-01 onward when it loads the Cerema file (asserted in code). The one post-2021-derived item kept is the boolean "classifiable" (Cerema class not HT); the other class letters encode post-2021 events and are not tabulated by band. Nothing dated 2022-01 or later was compared across exposure groups. Estimators were checked against explicit dummy-variable regressions on simulated panels (point estimates identical; clustered SE identical up to the degrees-of-freedom factor). Labels: FILE = computed from files on disk.

## 1. Headcount band
- recherche-entreprises.api.gouv.fr: connection reset twice (proxy log: ws_closed_mid_exchange); not bypassed. Files on data.gouv.fr unreachable (as before).
- Source used (FILE): the Insee Sirene base as mirrored on the OpenDataSoft public portal (`economicref-france-sirene-v3`, no key or login), legal units of category 7210, siege rows: 37,775 rows, raw export in `/home/user/zdata/fr_lighting/sirene_bands/` with SOURCES.md. Field `trancheeffectifsunitelegale` (legal unit, not establishment).
- Reference year of the band: 2024 for every filled band (34,759 rows); NOT 2021. No historical band values exist in the file. So a commune's band may differ from the one the administration saw in 2021-22 (measurement error of unknown size). No personnel-spending proxy was needed for the band itself.
- Match: of 34,965 OFGL commune records for 2021, 34,964 have a Sirene row with a band (matched on SIREN only, no INSEE-code fallback, so merged communes are not given the new entity's band). 171 of the 34,965 SIRENs are marked ceased in Sirene (13 + 21 in the 6-9 and 10-19 frames).

## 2. Sample frame (bands 6-9 and 10-19, OFGL 2021 consolidated operating receipts <= EUR 2 million)
| | 6-9 | 10-19 |
|---|---|---|
| communes in band (any receipts) | 5,155 | 5,661 |
| receipts > EUR 2M | 2 | 37 (0.65%) |
| frame N (receipts <= 2M) | 5,153 | 5,624 |
| median population | 439 | 775 |
| median 2021 receipts (EUR) | 337,504 | 607,574 |
| in Cerema file | 5,145 | 5,616 |
| too dim (HT) | 1,833 (35.6%) | 1,109 (19.7%) |
| classifiable | 3,312 | 4,507 |
Binding condition: the headcount test. Among all communes with a band, headcount < 10 and receipts > 2M: 11; headcount >= 10 and receipts <= 2M: 9,661; both fail: 5,110. Among communes with 2021 receipts between 1.5 and 2.5 million (2,062), 99.4% are in a band of 10 or more employees. Receipts measure = consolidated; with principal-budget receipts the 10-19 count above EUR 2M is 20 instead of 37.

## 3. Who pays (account 60612, principal budget, joined on SIREN; no row counted as zero; 60612 covers buildings as well as lighting)
| | 6-9 frame | 10-19 frame | 6-9 within +/-30% of c* | 10-19 within +/-30% of c* |
|---|---|---|---|---|
| positive in all of 2019, 2020, 2021 | 81.6% | 96.0% | 86.8% | 94.0% |
| positive in 2021 | 82.1% | 96.4% | 87.2% | 94.5% |
| median EUR per inhabitant (mean 2019-21, positives) | 23.9 | 25.4 | 24.6 | 23.2 |
| in a grouping with lighting competence (BANATIC, "OUI") | 75.7% | 75.4% | 77.0% | 73.7% |
| positive all 3 years and not in such a grouping | 20.2% | 23.6% | 20.3% | 25.4% |
Both bands together within +/-30% of c*: 89.7% positive in all three years. BANATIC is the 2026 export, and membership of a grouping that holds the competence does not say who pays the electricity bill.

## 4. Pre-period outcome checks (events <= 2021-12, radiance <= 2021-12, classifiable communes of the frame)
- 4a. Share with a detected switch-off dated before 2022: 30.2% (6-9, N 3,312) and 29.7% (10-19, N 4,507). Cumulative by end of year 2015..2021: 6-9: 6.8, 10.6, 14.6, 20.0, 24.4, 26.8, 30.2%; 10-19: 6.9, 11.0, 14.9, 19.6, 23.4, 26.3, 29.7%. Annual tables in the JSON.
- 4b. Placebo 2019-09 (outcome: extinction dated 2019-07..2020-12 among communes with none before 2019-07; N 6,143, 93 départements, 3,548 in band 10-19): estimate -0.03 pp, clustered SE 0.65 pp, randomisation interval [-1.07, +1.22] pp, half-width 1.15 pp (bar 2.5 pp). Clustered 1.96 x SE = 1.28 pp. Sensitivity with HT communes included (N 9,085): +0.90 pp, RI half-width 0.84 pp, RI p 0.03 (mechanical: HT communes carry no events and the share of HT differs by band).
- 4c. Event study, log radiance 2014-01..2021-12, commune and département-by-month FE, band 10-19 x year, reference 2018 (communes with any non-positive monthly value dropped: 1,557 of 7,819; N 6,262): 2014 +0.022 (SE 0.010), 2015 +0.017 (0.009), 2016 +0.009 (0.007), 2017 -0.001 (0.005), 2019 -0.007 (0.006), 2020 +0.001 (0.008), 2021 -0.016 (0.011). Placebo post (>= 2019-09): -0.017 (SE 0.010), RI half-width 0.017 (RI p 0.048). Sensitivity with arcsinh radiance keeping all 7,819 communes: 2014 -0.005, 2015 -0.004, 2016 -0.001, 2017 -0.004, 2019 -0.002, 2020 +0.004, 2021 -0.005 (SEs 0.004-0.010); post -0.0003 (SE 0.008, RI half-width 0.014). The log result depends on dropping the dimmest 20% of classifiable communes.
- 4d. Fake line, band 20-49 (N 3,613 classifiable, receipts <= 2M) minus band 10-19 (4,507): placebo switch-off estimate -0.53 pp, SE 0.61, RI half-width 1.17 pp, RI p 0.37 (any receipts: -0.95 pp, half-width 1.13 pp, RI p 0.10). Event-study placebo: yearly coefficients 2014 +0.015, 2015 +0.023 (RI p 0.006), 2016 +0.011, 2017 +0.003, 2019 +0.007, 2020 +0.016 (RI p 0.04), 2021 +0.004; post -0.002 (SE 0.009, RI half-width 0.017).

## 5. Local version (personnel spending 2021 as running variable)
Logistic fit of P(band 10-19 | band in 6-9 or 10-19) on log personnel spending (10,762 frame communes with positive spending): crossing at c* = EUR 137,516 (empirical, from the 2024 band; not a payroll rule; the median spending is EUR 100,472 in band 6-9 and EUR 209,529 in band 10-19). Slope 3.12 per log point: the fitted probability goes from 25% to 75% between 0.70 and 1.42 times c*, and 10% to 90% between 0.49 and 2.02 times c*. Share in band 10-19 by ratio to c*: below 0.4: 10%; 0.4-0.5: 14%; 0.5-0.6: 14%; 0.6-0.7: 17%; 0.7-0.8: 24%; 0.8-0.9: 27%; 0.9-1.0: 33%; 1.0-1.1: 45%; 1.1-1.2: 60%; 1.2-1.3: 62%; 1.3-1.5: 76%; 1.5-1.7: 88%; 1.7-2.0: 94%; 2.0-2.5: 98%. Within +/-30% of c*: N 3,902 (2,311 band 6-9; 1,591 band 10-19); classifiable 2,792 (1,553; 1,239). The picture is a gradual, fuzzy rise, not a jump; 24% of band 6-9 communes lie above c* and 17% of band 10-19 below.

## Limits of this run
Band is 2024, not 2021. Receipts measure and legal entity not verified. "Classifiable" uses a post-2021-derived flag. Cerema dates are detected, not observed; no threshold or validation report was available. The own-spending measure (60612) mixes buildings and lighting and cannot tell who pays the lighting bill. No effect estimate beyond the pre-2022 placebo contrasts was computed.
