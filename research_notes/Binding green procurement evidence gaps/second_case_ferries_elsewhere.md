# Second case: binding zero/low-emission requirements in public ferry and waterborne transport procurement outside Norway

Research date 2026-12-04. Tags: [read] = I opened the page or document (or downloaded and parsed it). [snippet] = known only from a search-result summary, not opened. [data] = I downloaded and inspected the dataset. All local files are under `/home/user/zdata/second_case/ferries_<country>/`. Each folder has a README.md describing its files.

Bottom line up front. No country outside Norway has the full Norwegian design: about 130 tendered connections, a binding zero/low-emission requirement after a political decision, staggered re-tendering 2015–2024, and an AIS-based municipal outcome panel with 5+ post years. Denmark comes closest on the procurement side. Finland comes closest on the outcome-data side: it has a metered-fuel-based municipal ferry emission panel 1990/2005–2024. But in Finland the binding or strongly scored tenders only take effect from 2026–2029, so as of today it is a pre-period plus a placebo/control country. Sweden (regional authority Västtrafik) has a binding minimum electric share in 2023 tenders, but treatment starts Dec 2025 / 2027–28. The remaining countries (Scotland, Netherlands, Germany, BC, Washington State, Istanbul) are owner-operator fleet purchases or future concessions, not binding requirements in a competitive re-tendering cycle.

---

## Q1. Which jurisdictions have binding zero/low-emission requirements in public ferry procurement, how many connections, and when?

### Takeaway
Binding (minimum-requirement or contract-clause) zero-emission requirements in competitively tendered ferry contracts outside Norway are few and recent:
- Denmark: two state routes tendered in 2022, electric from 2024–26. Copenhagen harbour bus, tendered in 2017, electric from 2020.
- Sweden: Västtrafik boat tenders decided 2023, with a minimum electric share from Dec 2025 and 2027–28.
- Netherlands: Wadden concessions from 2029. Zeeland after 2027.
- Finland: the 2024–26 road-ferry and connection-vessel tenders mostly score emissions (30 of 100 points) rather than mandate them. The winning Lake Finland bid electrifies 12 sites from 2026–27.

Denmark's larger municipal electrification (about 20 ferries) was subsidy-driven (EU RRF-backed pools 2021–22), not procurement-mandated. Most municipal ferries are run in-house.

### Cited findings

**Denmark (rank 1 for procurement analogue; weak outcome data)**
- State-tendered routes, binding clause. The Transport Ministry's 2024–2034 contract with Molslinjen for Bøjden–Fynshav (Alslinjen) states in clause 4.3: "Operatøren er forpligtet til i hele Kontraktperioden af anvende el som drivmiddel til færgedriften. Elektriciteten skal … produceres på følgende måde: Vedvarende energikilder." Fuel may only be changed with prior written ministry approval. The annual subsidy is 13 mDKK (2022 prices), with a 20 mDKK performance guarantee. Quarterly meetings must report fuel use and emissions (CO2, NOx, SOx, PM2.5). The tender Q&A shows bids were evaluated on emissions, using EnergiNet's 200%-method grid factor for 2020 — [Contract PDF, trm.dk](https://www.trm.dk/media/cq5j4isk/faergekontrakt-for-boejden-fynshav-2024-2034ny.pdf) [read; local `ferries_denmark/boejden_fynshav_2024_2034.pdf`]
- The same EU tender covered Kalundborg–Ballen (Samsø), with service from 1 Jan 2025 for 10 years. It got 1 tender (TED award notice dated 14 Sep 2022) and Molslinjen won — [search summary of TED 549731-2022 and maritimedanmark](https://ted.europa.eu/en/notice/549731-2022/pdf) [snippet]. A separate contract file "faergekontrakt for samsoe kalundborg 2024 2035" exists on trm.dk — [trm.dk](https://www.trm.dk/media/rpchpvqy/faergekontrakt-for-samsoe-kalundborg-2024-2035ny.pdf) [snippet]
- Delivery: e-ferry Tyrfing went into service on Samsølinjen in early 2026, about a year late because of the Cemre yard. Sister ship Nerthus first covered Ballen–Kalundborg, then moved to Alslinjen — [maritimedanmark / Danfoss case study](https://www.danfoss.com/da-dk/service-and-support/case-studies/dds/danfoss-ic7-series-powers-molslinjen-s-all-electric-ferries/) [snippet]. Nerthus (MMSI 219033781) appears in my AIS sample on 2026-04-20 in the South Funen box [data].
- The ministry's zero-emission analysis lists ferries excluded because "Molslinjen har vundet udbud og introducerer en elfærge": M/F Frigg Sydfyen, M/F Fynshav and M/F Samsø (3 vessels, 2 routes). It lists 19 ferries excluded because they "Har fået tilskud" (got a subsidy), and E/F Ellen as "Allerede omstillet" (already converted). The remaining 39 diesel ferries are listed with a conversion year and 2023 investment cost (total 5,163 mDKK) — [Transportministeriet, Bilag 1 tabel 1–2](https://www.trm.dk/media/2kof0sac/bilag-1-tabel-1-og-tabel-2v2.pdf) [read; local `trm_nulemission_bilag1_tabel1_2.pdf`]
- Subsidy pool, not a mandate. The "Pulje til grøn omstilling af indenrigsfærger" was set up by Aktstykke 365 (23 Sep 2021) with 233 mDKK in 2021: 148 mDKK for municipally operated ferries and 85 mDKK for municipal or commercial ferries. Applicants had to co-finance at least 75%. Ranking was by CO2 reduction per subsidy krone. There were 32 applications seeking 851.5 mDKK, with a total project sum of 3,579.4 mDKK. 230.7 mDKK was recommended:
  - retrofit-to-electric: Udbyhøj cable ferry, Stigsnæs–Agersø, Kleppen–Venø, Rudkøbing–Marstal
  - new standard e-ferries: Faaborg–Avernakø–Lyø, Stigsnæs–Omø, Svendborg–Skarø–Drejø, Kragenæs–Femø
  - partial grants: Havnsø–Sejerø 36.1 mDKK, Ærøskøbing–Svendborg 71.6 mDKK

  The memo notes that for "kommercielle ruter omfattet af udbudte kontrakter" (commercial routes covered by tendered contracts), project maturity was hard to judge because future tender terms were unknown — [Trafikstyrelsen indstillingsnotat 17-12-2021](https://www.trm.dk/media/wdmei0xt/2021-12-17-indstillingsnotat-pulje-til-groen-omstilling-af-indenrigsfaerger.pdf) [read; local `.pdf/.txt`]
- A second round (Pulje II, BEK 993 of 27/06/2022) had 50 mDKK, funded by the EU Recovery Facility. The RRF measure "Subsidy scheme for green ferries" has EUR 27m and a target of 15 ferries converted by end-2025, based on a 2021 study of about 50 domestic routes — [Commission RRF page](https://reforms-investments.ec.europa.eu/projects/subsidy-scheme-green-ferries_en) [snippet; page returned 403 when fetched]; [retsinformation BEK 993/2022](https://www.retsinformation.dk/eli/lta/2022/993/pdf) [snippet]
- Færgesekretariatet covers 18 municipalities with island ferries, set up after a 2013 political agreement — [Trafikstyrelsen memo, footnote 5](https://www.trm.dk/media/wdmei0xt/2021-12-17-indstillingsnotat-pulje-til-groen-omstilling-af-indenrigsfaerger.pdf) [read]. The joint "standard ferry" procurement (5 ferries) was delayed by price increases, municipal budget limits and a change of owner and lender; delivery is expected in 2027 — [Folketing bilag, Sep 2024](https://www.ft.dk/samling/20241/almdel/ULØ/bilag/11/2917519.pdf) [snippet]
- Ærø "Ellen" (E-ferry, H2020 project 636027) ran 1 Jun 2015 – 31 May 2020. Total cost EUR 21.3m, EU contribution EUR 15.1m, coordinator Ærø Kommune. Routes: Søby–Fynshav (10.7 nm) and Søby–Faaborg. Only projected impacts are given (about 2,000 t CO2/yr, up to 50% energy saving). I found no measured results on the page — [CORDIS](https://cordis.europa.eu/project/id/636027) [read]
- Copenhagen harbour bus (Movia), the clearest binding Danish tender before 2020. In the October 2017 tender documents the vessels had to meet low NOx, zero sulphur and "no net CO2" as functional requirements. The contract runs 10+2 years. Arriva + Damen won with 5 battery-only ferries (delivered 2020) — [IVL/KTH Lighthouse 2020 report, Fallstudie 1](https://diffusivesampling.ivl.se/download/18.7b0d6088187fc7471be26b7/1683803633540/Slutrapport_fossilfrikollektiv_pa_vatten.pdf) [read; local `ferries_sweden/ivl.txt`]. Movia required at least 55% of propulsion energy from electricity. Its tender material projected −10% CO2 and −2.5% NOx for Copenhagen public transport — [Dansk Industri 2019](https://www.danskindustri.dk/offentlig-privatsamarbejde/gode-eksempler/gode-eksempler-arkiv/gode-eksempler-nyhedsarkiv/2018/8/gronne-eldrevne-havnebusser-lagger-fra-kaj/) [snippet]; [Marine Log](https://www.marinelog.com/passenger/ferries/damen-delivers-five-e-ferries-to-copenhagen-operator/) [snippet]
- Bornholm (Rønne–Køge/Ystad): the current Molslinjen contract runs 2018 to 31 Aug 2028. A re-tender is under way, and the 2023 "Bornholmeranalysen" has a section on "et fremtidigt grønt færgeudbud" (a future green ferry tender) — [Trafikstyrelsen Bornholmeranalysen](https://trafikstyrelsen.dk/Media/638325479417458963/Bornholmeranalysen.pdf) [snippet]
- Commercial e-ferries with state investment support (not procurement): Molslinjen got 180 mDKK from the 2025 Investment Support Scheme for 3 electric fast ferries on Kattegat — [Shippax](https://www.shippax.com/en/news/molslinjen-awarded-dkk-180-million-funding-for-fully-electric-ferries.aspx) [snippet]
- Cost of full conversion: the Nulemissionsanalysen puts fast conversion before 2030 at 5.4 bnDKK, about 60% above baseline. A ferry pool from 2028, with 100 mDKK in Infrastrukturplan 2035, will co-finance local ferry investments — [Folketing answer Feb 2025](https://www.ft.dk/samling/20241/almdel/KEF/bilag/257/3022756.pdf) [snippet]

**Sweden (rank 3; Västtrafik is the binding analogue, the state road ferries are in-house)**
- Trafikverket Färjerederiet is an in-house state operator: 68–70 ferries, 40 routes, about 23m passengers/yr, about 120 mEUR turnover, 800 staff. Vision 45 (decided 2018) targets net-zero by 2045. Average vessel age is 39 years. Its newbuild/retrofit schedule runs 2025–2031: Ljusterö, Vaxholm, Bolmsö, Isö, Blidö, Bohus-Malmön, Gullmarsleden (Neptunus retrofit), Björkö, Hönö (3 NB), Aspö, Fårö, Furusund, Gräsö — [Färjerederiet presentation, Central Baltic FROSTE, Mar 2025](https://centralbaltic.eu/wp-content/uploads/2025/04/3-FROSTE_Farjerederiet_Swedish-Road-Ferries_March-2025.pdf) [read; local `ferries_sweden/f.txt`]
- Current status: seven cable ferries converted to electric drive and one to battery drive (no dates given). Tellus on Gullmarsleden is the first free-running ferry to run fully electric in regular service, with a 3,000 kW charger since April 2026. Neptunus is to be converted by end-2026. New e-ferries Alvaret (at Ljusterö, not yet in service) and Abisko (left the Netherlands 11 Aug 2026). 54 mSEK was added for HVO in the rest of 2026, expected to cut "knappt 9 000 ton" CO2 — [Trafikverket Vision 45 page](https://www.trafikverket.se/om-oss/skydda-klimat-miljo-och-halsa-i-vart-arbete/farjerederiets-klimat--och-miljoarbete--vision-45) [read]. Boverket (2024): 7 fully electric ferries, 50 more to be electrified by 2045 — [Boverket](https://www.boverket.se/globalassets/publikationer/dokument/2024/rapport-goda-exempel-pa-elektrifiering-av-sjofart.pdf) [snippet]
- Because this is ship procurement by an owner-operator, there is no binding requirement on competing operators. In 2022 four autonomy-ready e-ferries were ordered from Holland Shipyards for Ljusteröleden and Vaxholmsleden — [TT press release](https://via.tt.se/pressmeddelande/3332048/fyra-nya-automatiserade-elfarjor-till-farjerederiet) [snippet]
- Västtrafik (regional PTA), the binding tender. On 22 Sep 2023 the board recommended public-service obligations for "Båt 2025" (Älvtrafiken, Göteborg river ferries) and "Båt 2027" (Södra skärgården, Koster). Key points:
  - The regional strategy says vessel traffic "bör elektrifieras till 100 procent på korta sträckor" (should be fully electrified on short routes), with at least 80% zero-emission by 2030.
  - "Västtrafik kommer att sätta upp ett minimikrav för andel som ska drivas med el, inom respektive trafikområde, resterande andelar ska drivas med biodrivmedel senast till 2030." (Västtrafik will set a minimum electric share in each traffic area; the rest must run on biofuels by 2030 at the latest.)
  - Västtrafik's 4 own vessels in Älvtrafiken are to run 100% electric from traffic start.
  - Electrification and biofuel requirements are named as cost drivers.
  - Ridership in 2019: Södra skärgården 2.4m trips, Älvtrafiken 3.4m.
  - The Koster contract (Koster Marin) currently runs on 30% renewable and 70% diesel.

  — [Västtrafik styrelse 2023-09-22, nr 09.10](https://www.vasttrafik.se/globalassets/media/dokument/styrelsehandlingar-och-protokoll/moten-2023/22-september/nr-09.10-rekommendation-for-beslut-om-allman-trafikplikt-upphandling-bat-2025-samt-2027.pdf) [read; local `ferries_sweden/v.txt`]
- Outcome of those tenders: river ferry service fully electric from Dec 2025 under a 15-year contract to Styrsöbolaget (incumbent). Southern archipelago: new contract from Dec 2028 for 15 years, with 3 fully electric fast catamarans ordered from Gondán — [Västtrafik press release](https://via.tt.se/pressmeddelande/3426420/vasttrafik-elektrifierar-all-battrafik-over-alven?publisherId=3072694) [snippet]; [Baird Maritime](https://www.bairdmaritime.com/passenger/ferry/gothenburg-electric-catamarans-gondan-order) [snippet]. Earlier: hybrid Elvy (line 286, from Nov 2019) and Eloise (2022) are owned by Västtrafik, and line 847 Lysekil–Skaftö was planned electric in 2024 — [Västtrafik electrification page](https://www.vasttrafik.se/en/about-vasttrafik/Sustainable-travel-with-Vasttrafik/electrification/) [read]. About 35 ferries are in VGR public transport — [IVL 2020](https://diffusivesampling.ivl.se/download/18.7b0d6088187fc7471be26b7/1683803633540/Slutrapport_fossilfrikollektiv_pa_vatten.pdf) [read]
- Region Stockholm (Waxholmsbolaget/sjötrafik): 21 own vessels and 40 procured, about 10m litres fuel. Its 2017 sustainable-ship procurement criteria required MK1 diesel with at least 5% (later 20%) renewable blend. This is a low-carbon fuel-blend requirement, not zero-emission — [search summary of Region Stockholm and Transportstyrelsen 2017 documents](https://www.transportstyrelsen.se/globalassets/global/sjofart/fartyg/sjofartsseminarium-2017/11-asa-tivelius.pdf) [snippet]

**Finland (rank 2 overall because of outcome data; procurement mostly scores emissions rather than mandating them; treatment arrives 2026+)**
- Varsinais-Suomi ELY (now KEHA) runs all mainland road-ferry and connection-vessel procurement. On 11 Oct 2024 it awarded "Maantielauttaliikennepalvelu Järvi-Suomi 2026–2046": 12 cable-ferry sites, 20 years, two bids. Suomen Lauttaliikenne (Finferries) bid a comparison price of EUR 234.78m; Torghatten Nord bid EUR 350.07m. The award promises CO2 −98% versus the 2010–2015 average (more than 2,000 t/yr) using hybrid technology. The procurement started in 2021 and had to restart several times. It is the first of four 20-year packages:
  - Saaristomeri I: 2028–2048, tendered 2025
  - Saaristomeri II: 2031–2051, tendered 2026
  - Scattered sites: 2033–2053, tendered 2027

  Together they cover "all 40 public road ferry sites" — [ELY press release, STT](https://www.sttinfo.fi/tiedote/70580086/ely-keskus-parantaa-lauttaliikenteen-ymparistoystavallisyytta-ja-palvelutasoa-jarvi-suomessa?lang=fi) [read]; [Finferries release](https://finferries.fi/en/news/suomen-lauttaliikenne-oy-won-the-lake-finland-tender.html) [read]. The 14 new ferries reuse existing hulls, with the new fleet by summer 2028 — [Baird Maritime](https://www.bairdmaritime.com/passenger/ro-pax/finferries-signs-20-year-deal-to-electrify-lake-finland-ferry-services) [snippet]
- Archipelago Sea road ferries: KEHA tender for 13 crossings, EUR 260m, 276 months from 1 Jan 2029, bids due 29 Dec 2026. Award criteria are 70 points price and 30 points local emissions (annual emission factors). No electric mandate is stated. An earlier tender closed in Oct 2026 with no submissions — [Baird Maritime, 9 Nov 2026](https://www.bairdmaritime.com/passenger/ferry/finland-archipelago-sea-ferry-tender) [read]
- TED eForms check [data; local `ferries_ted/ted_eforms_ferry_award_criteria.json`]:
  - Finnish ELY/KEHA ferry notices 281866-2024, 276556-2026, 675263-2026 and 779007-2026 list award criterion "Laatuvertailuun vaikuttavat tiedot päästöistä" (emission data feeding the quality score), scored by a formula on annual emission factors.
  - Helsinki city water-bus notices 822994/823434/824302-2026 award quality points "sähköisen aluksen käyttöönottovuoden perusteella" (by the year an electric vessel is introduced).
  - Åland 386491/814415-2026 score "Utsläpp bränsle" (fuel emissions).

  These are award-scoring designs (a dose-response analogue), not the Norwegian minimum requirement.
- Earlier Finnish electrification was by contract negotiation. Finferries' battery-hybrid Elektra (Parainen–Nauvo, about 2017) followed a contract with the ELY Centre to improve the route. CO2 was "more than halved" compared with diesel alone — [Finferries press release](https://www.finferries.fi/en/news/press-releases/new-technology-takes-finferries-hybrid-vessel-to-international-forefront-of-environmentally-friendly-ferries.html) [snippet]. Later came Altera and cable ferry L-317 on Nauvo–Korppoo — [Finferries](https://www.finferries.fi/en/news/finferries-environmentally-friendly-cable-ferry-started-operating-in-the-turku-archipelago.html) [snippet]
- Connection-vessel (yhteysalus) routes: a market of about EUR 17m with 4 main competitors, 15 vessels plus 6 reserve (Sept 2023). Contracts are about 6 years, e.g. Houtskär–Iniö 2022–2027 — [Univ. of Turku, Ojala 2023](https://research.utu.fi/converis/portal/detail/Publication/182051696) [snippet]; [lawinsider listing of Houtskär–Iniö 2022–2027 service description](https://www.lawinsider.com/fi/contracts/jpZ86u4OPtD) [snippet]
- FRS Finland won a 15-year contract for Kalkkiranta–Bodö–Pörtö with a battery-electric Callboats vessel from 1 Sep 2027 — [Baird Maritime](https://www.bairdmaritime.com/passenger/ferry/frs-to-introduce-electric-ferry-on-island-connection-route-in-finland) [snippet]
- Åland (autonomous): a 2018 decision authorised a total-contract tender for a hybrid ferry with electric propulsion on the Föglö line. A 2023 roadmap to fossil-free archipelago traffic was sent to the Lagting. The 2024 tender for archipelago traffic 2025–2026 (+2027 option) went to Ålands skärgårdsrederi with Finlands Färjetrafik. Electrification of cable ferries F123 and the Töftö line followed in 2024–25 — [regeringen.ax protocols](https://regeringen.ax/sites/default/files/attachments/protocol/nr03-2023-pleni-I2_1.pdf) [snippet]

**Netherlands (rank 5; designs set for 2027–2029, no post-period)**
- Friese Waddenveren: the West and Oost concessions were awarded directly in 2014 for 15 years and expire in 2029. The new concessions will be tendered by competitive dialogue (programme of requirements mid-2025, award in the second half of 2026). The ministry is considering a minimum emission-reduction percentage rising over the concession, and/or mandatory electric propulsion from a set year — [CMS Law](https://cms.law/en/nld/publication/nieuwe-concessies-voor-de-friese-waddenveren-wie-biedt) [read]. The working-group overview (v1.2, 3-2025) says Green Shipping Waddenzee aims for 60% of the Wadden fleet CO2-free by 2030 and zero-emission before 2040. Without electrification at most −80% CO2 is possible (biofuels). Shore-side charging financing currently "valt tussen wal en schip" (falls between the cracks) — [IenW working group PDF](https://waddenzee.nl/publish/pages/319/elektrificatie_friese_waddenveren_overzicht_per_verbinding_v1-2.pdf) [read; local]. One summary says the concession includes an obligation to switch one ship a year to battery-electric once infrastructure exists — [search summary](https://waddenzee.nl/publish/pages/319/elektrificatie_friese_waddenveren_overzicht_per_verbinding_v1-2.pdf) [snippet; not confirmed in the text I read]
- Vlissingen–Breskens (Zeeland): the concession with Westerschelde Ferry BV was continued to end-2027. The current 2 swath vessels burn about 1.6m litres of diesel a year. The consultants propose 4 battery-electric vessels (−75% energy, −100% emissions, at least EUR 21.1m investment). The province will explore whether a market party could run the post-2027 concession — [GS Zeeland letter, 11 Jul 2023](https://www.zeeland.nl/sites/default/files/digitaalarchief/IB23_08d38a20.pdf) [read; local]
- Rotterdam–Drechtsteden Waterbus: the first concession tender (about 2019) drew no bidders. The re-tender required new diesel-electric hybrids easily convertible to full electric. Aqualiner/Swets won and has operated since 2022 — [Binnenlands Bestuur / Zuid-Holland](https://www.binnenlandsbestuur.nl/ruimte-en-milieu/gemeente-en-provinciefonds/definitief-nieuwe-exploitant-waterbus) [snippet]. Zuid-Holland is preparing a tender for an electric car ferry on Maassluis–Rozenburg (market consultation 14 May 2026) — [zuid-holland.nl](https://www.zuid-holland.nl/publish/besluitenattachments/voorbereiding-aanbesteding-exploitatie-en-aanschaf-elektrische-veerpont-veerdien/verslag-marktconsultatie-veerdienst-maassluis-rozenburg-14-05-2026.pdf) [snippet]

**Scotland (rank 6; owner procurement, no operator mandate)**
- On 28 Mar 2025 CMAL signed a GBP 147.5m contract with Remontowa (Gdańsk) for 7 fully electric small vessels (Small Vessel Replacement Programme phase 1, GBP 160m Scottish Government funding). The first vessel is due in 2027, and 3 more go to a phase-2 tender — [CMAL](https://www.cmassets.co.uk/svrp-contract-signed-for-small-vessels/) [read]. Routes include Colintraive–Rhubodach, Sconser–Raasay and Tobermory–Kilchoan. Phase 1 including shore power costs about GBP 175m — [Transport Scotland](https://www.transport.gov.scot/news/new-ferries-for-the-clyde-and-hebrides-network/) [snippet]. This is state asset procurement for the CalMac network, not a binding term in a competitive operating tender.

**Germany (rank 7)**
- Public operators buy hybrid or electric vessels directly: HADAG (Hamburg, 3 hybrids plus 3 electric planned), Kiel SFK (battery ferries such as Wellingdorf, with about 15% federal Clean Air co-funding), and WSV Kiel Canal hybrid ferries from Baltic Workboats — [Baird / Marine Log](https://www.bairdmaritime.com/amp/story/passenger/ferry/vessel-review-wellingdorf-second-electric-ferry-in-series-for-germanys-sfk) [snippet]. A 2026 TED notice for a small passenger ferry lists emission-free propulsion as a core requirement — [TED 154922-2026, Grün Berlin, in my eForms extract] [data]. There is no programme-level binding rule across many contracts.

**Canada – BC Ferries (rank 8)**
- 10 Island Class battery-equipped diesel-hybrids (Routes 19, 23, 24; Route 6 planned for 2027). The four newest can run fully electric once shore charging exists. The page gives no charging dates or emission figures — [BC Ferries Island Class page](https://www.bcferries.com/in-the-community/projects/island-class-ferries) [read]. BC Ferries is a single contracted operator (Coastal Ferry Services Contract) buying its own fleet, so this is not a tender requirement.

**USA – Washington State Ferries (rank 9; NYC Ferry: no electric requirement found)**
- WSF plans hybrid-electric operation by 2040: up to 16 new hybrids, 16 terminals electrified, and its largest vessels converted. Eastern Shipbuilding won USD 714.5m for 3 × 160-auto hybrid-electric ferries, with the first delivery in summer 2030 — [WSDOT electrification](https://wsdot.wa.gov/projects/system-electrification/home) [snippet]; [KUOW Aug 2026](https://www.kuow.org/governing/2026-08-05/ferry-construction-begins-in-florida-on-washington-states-new-hybrid-electric-vessels) [snippet]. Owner-operator, no post-period.

**Turkey – Istanbul Şehir Hatları (rank 10)**
- In 2022 management announced a plan for an electric fleet built at Haliç shipyard and "zero" sea-route carbon within about 3 years — [Cumhuriyet](https://www.cumhuriyet.com.tr/turkiye/sehir-hatlari-genel-muduru-sinem-dedetas-projelerini-cumhuriyete-anlatti-hedef-cevreci-gemiler-1971671) [snippet]. I found no confirmation of electric vessels in service. An IMO GreenVoyage2050 study (2025–26) found battery or hybrid ferries feasible across Marmara Ro-Pax/Ro-Ro routes, with −63% emissions by 2050 under its scenario — [IMO GreenVoyage2050](https://greenvoyage2050.imo.org/advancing-ferry-electrification-in-the-sea-of-marmara-turkiye/) [snippet]

**Others found**
- Estonia: TS Laevad retained the major-island ferry contract for 2026–2033. "More environmentally friendly vessels" are due from 2033, and the state fleet is procuring an electric-hydrogen ferry (about EUR 40m) — [ERR](https://news.err.ee/1609301409/no-route-changes-expected-as-ts-laevad-retains-major-islands-service-tender) [snippet]
- Tender market size: from the TED API, CPV 60610000 (ferry transport services) notices Dec 2016 – Dec 2026, shown as contract notices / award notices / distinct buyers:

  | Country | CN | CAN | Buyers |
  |---|---|---|---|
  | Norway | 158 | 57 | 40 |
  | Finland | 57 | 50 | 10 |
  | Ireland | 45 | 12 | 13 |
  | Sweden | 34 | 22 | 23 |
  | Belgium | 30 | 14 | 4 |
  | Estonia | 27 | 8 | 3 |
  | UK | 10 | 26 | 11 |
  | Germany | 23 | 16 | 16 |
  | Netherlands | 15 | 20 | 15 |
  | Poland | 14 | 12 | 10 |
  | Croatia | 9 | 13 | 3 |
  | Denmark | 8 | 9 | 11 |

  [data; local `ferries_ted/ted_ferry_cpv_notices_2016_2026.csv`, 2,235 notices across 3 CPVs]. Norway's tendering volume is roughly 3× that of the next country.

### Inferences
- Denmark is the only country with a binding contract clause (electric from renewables for the whole contract term) in competitively tendered state ferry contracts. But that is only 2 routes and 3 vessels, tendered in one 2022 round with a single bidder, so there is no staggering. The roughly 20 municipal conversions were subsidy-selected (rationed by CO2 per krone), which is the confound the Norwegian paper must handle, not a replication of a mandate.
- Västtrafik's 2023 design (minimum electric share per traffic area, biofuel for the remainder by 2030) is the closest institutional copy of the Norwegian mandate. It has 2–3 treated traffic areas, starting Dec 2025 and Dec 2028, so outcome evaluation is only possible from 2026–2029 onward.
- Finland offers a clean dose-response or award-scoring design (30/100 points on local emissions), not a binding floor. That is useful as a contrast case for the editors' "mandate vs scoring" question.
- The Netherlands (Wadden 2029, Zeeland 2028) and Scotland (SVRP 2027–29) give future, pre-registrable replications, not current evidence.

### Gaps
- I could not open the Danish RRF Commission page (403), the Folketing table of grant recipients (403), or the Samsø–Kalundborg contract. Exact in-service dates for most Danish subsidised e-ferries (Agersø, Venø, Udbyhøj, Femø, Sejerø, Omø, Faaborg III etc.) were not verified.
- Västtrafik's tender documents (the actual minimum electric shares per area) were not obtained. Only the board decision and press releases were.
- I could not read the award criteria and minimum requirements of Finnish 2017–2023 yhteysalus tenders. TED XML fetches returned HTTP 202 empty, and pre-eForms notices lack structured award-criteria fields in the API.
- I did not verify the Copenhagen harbour bus measured outcomes, or Åland's Föglö hybrid ferry delivery status.
- I found no Turkish or Istanbul primary source on electric vessels in service.

---

## Q2. Delivered-outcome data: AIS-based or metered emission inventories by route or municipality (access tested)

### Takeaway
Finland is the standout. Syke's ALas municipal GHG inventory has an explicit "lautat ja lossit" (ferries) subsector for 308 municipalities, years 1990 and 2005–2024, built from route-level fuel consumption supplied by the procuring ELY centre. I downloaded it in full. It is flat through 2024 (no binding treatment yet), so it serves as a long pre-period and placebo panel, with Lake Finland as a treatment from 2026–27.

Sweden's SMHI national emissions database gives municipal domestic shipping (AIS/Shipair-distributed), also downloaded in full. But it has no ferry subsector, includes leisure boats, and is gapped in years. Denmark has no open route or municipal ferry emission series, but its full raw AIS archive (2006–2026) is openly downloadable, so a MarU-style activity model could be rebuilt (tested).

### Cited findings

**Finland – Syke ALas (tested, full download) [data]**
- Method: waterborne emissions follow the national GHG inventory, allocated to municipalities. "Lautat ja lossit jaetaan kunnille yhteysalus- ja maantielauttareittien polttoaineidenkulutuksen pohjalta. Manner-Suomen kulutustiedot on saatu Varsinais-Suomen ELY-keskukselta ja Ahvenanmaan kulutustiedot on estimoitu maantielauttojen aktiivisuus- ja kalustotietojen perusteella." In other words, ferries are allocated using connection-vessel and road-ferry route fuel consumption from Varsinais-Suomi ELY on the mainland, while Åland is estimated from activity and fleet data. Passenger ships are allocated with Portnet/MEERI port calls — [ALas 1.6 laskentaperusteet, Syke 20.5.2025](https://hiilineutraalisuomi.syke.fi/wp-content/uploads/sites/8/2025/05/Alas_1.6_laskentaperusteet.pdf) [read; local `ferries_finland/alas_1.6_laskentaperusteet.pdf`]
- Access: the public web app [paastot.hiilineutraalisuomi.fi](https://paastot.hiilineutraalisuomi.fi/) serves semicolon CSVs at `Tulokset_taso_5/kunta_<kuntanro>.csv`, with the municipality list in `asukasluvut_2025.csv`. Fields: vuosi, taso_3, taso_4, taso_5, hinku_laskenta, päästökauppa, kt (kt CO2e), kt_tuuli, GWh. Ferry rows have taso_3=Ves, taso_4=TyV, taso_5=Lau.
- Downloaded files: all 308 municipality files (`raw_kunta/`) and the extract `alas_waterborne_muni_year.csv` (38,808 rows). Years 1990 and 2005–2024 (21 years). 38 municipalities have ferry emissions above zero.
- Size and trend: national ferry total is about 19–25 kt CO2e/yr (2010: 20.3; 2015: 22.5; 2019: 20.0; 2024: 20.0) and 76–85 GWh fuel energy.
- Largest municipalities, ferry kt CO2e in 2015 → 2024:

  | Municipality | 2015 | 2024 |
  |---|---|---|
  | Parainen | 5.92 | 4.57 |
  | Föglö | 2.38 | 2.25 |
  | Brändö | 2.00 | 1.77 |
  | Hailuoto | 1.83 | 1.82 |
  | Lumparland | 1.67 | 1.63 |

- Visible discrete changes:
  - Parainen: drops from about 5.8 (2016) to 4.9 (2018), consistent in timing with the hybrid Elektra on Parainen–Nauvo.
  - Sulkava: falls to 0 from 2021.
  - Puumala: 0.39 → 0.13 between 2017 and 2021.
  - Liperi: rises in 2020–21.

  These are probably route closures, bridges or vessel changes. They are possible confounders I have not verified.
- Data-quality notes: Åland values are modelled rather than metered. A few identical consecutive-year values exist (1 pair 2021/22, 2 pairs 2022/23), suggesting occasional carry-forward.

**Sweden – SMHI Nationella emissionsdatabasen (tested, full download) [data]**
- Method: the domestic civil shipping total (CRF 1A3d) comes from fuel statistics and is distributed geographically with Shipair. Shipair is the SMHI/Sjöfartsverket AIS bottom-up model; Shipair 2 has been used since late 2022. Only routes that start and end in a Swedish port count. Leisure boats are handled separately and mapped with low inland accuracy. "Den geografiska fördelningen bedöms hålla mycket god kvalitet även inom kommungränserna" (the geographic distribution is judged to be of very good quality even within municipal boundaries) — [SMED Rapport nr 3 2026](https://www.smhi.se/download/18.66465e7819dddf637731231/1777988087193/SMED%20Rapport%20nr%203%202026%20Metod-%20och%20kvalitetsbeskrivning%20f%C3%B6r%20geografiskt%20f%C3%B6rdelade%20emissioner%20till%20luft%20(submission%202026).pdf) [read; local `ferries_sweden/smed.txt` §9.9]. Years 1990, 2000, 2005, 2010, 2015, 2020–2024 — [SMHI database page](https://www.smhi.se/data/luftkvalitet/nationella-emissionsdatabasen) [read]
- Access: the web app's JSON API, `https://nationellaemissionsdatabasen.smhi.se/api/getdata/?county=CC&municipality=KKKK&hsektor=4&usektor=4.9&sub=GGT` (or `sub=NOx`).
- Downloaded file: `se_ned_domestic_shipping_muni_year.csv`, 5,800 rows = 290 municipalities × 2 substances × 10 years, in tonnes/yr.
- Size: national API total is 655,662 t CO2e in 2024, while the municipal sum is 527,719 t. The difference is presumably emissions not assigned to any municipality.
- Examples, t CO2e 2015 → 2024: Göteborg 35,126 → 41,943; Vaxholm 9,096 → 8,490; Lysekil 11,364 → 11,518; Öckerö 8,902 → 8,572.
- Limitations: no ferry-only subsector; it includes leisure boats and Gotland ferries; levels are scaled to the national fuel total; years 2016–2019 are missing.

**Denmark – no open route-level emission series; open raw AIS (tested) [data]**
- DCE's national inventory calculates ferry fuel as round trips × sailing time × engine size × load factor × emission factor, for regional ferries in its ship model. Small island ferries are fuel-based from surveys. There is no public route or municipal series — [DCE Scientific Report 504](https://dce2.au.dk/pub/SR504.pdf) [snippet]; [SR624](https://dce.au.dk/fileadmin/dce.au.dk/Udgivelser/Videnskabelige_rapporter_600-699/SR624.pdf) [snippet]
- The Danish Maritime Authority's open AIS archive is a public S3 bucket: `https://s3.eu-central-1.amazonaws.com/aisdata.ais.dk/`. It has monthly zips from 2006-03 (0.9–9 GB each) and daily zips up to 2026-04 (about 0.6–0.8 GB each), with 26 columns per the README. Test of the file for 2026-04-20:
  - 18,246,960 AIS rows (3.3 GB csv).
  - Extract of Passenger-type rows in the South Funen box (lat 54.70–55.25, lon 9.60–10.95): 251,302 rows.
  - Vessels found include ELLEN (MMSI 219023531, IMO 9805374), NERTHUS (219033781), ÆRØSKØBING, MARSTAL, FAABORG III, HØJESTENE, ÆRØEXPRESSEN, LANGELAND, LOLLAND, STRYNØ, SKJOLDNÆS, BITTEN CLAUSEN, HJORTØBOEN (Class B) and FEMØSUND.

  Local files `ferries_denmark/dma_ais_2026-04-20_southfunen_passenger.csv` and `dma_ais_README.txt`; the full daily zip was deleted after extraction. This allows a MarU/STEAM-style vessel-activity model, but someone must build it. Emissions need vessel power and fuel attributes, plus treatment status (electric vessels emit 0 at sea).
- Contract reporting: the state contract obliges quarterly reporting of fuel and emissions to the ministry, but this is not published — [Bøjden–Fynshav contract §7.3–7.4](https://www.trm.dk/media/cq5j4isk/faergekontrakt-for-boejden-fynshav-2024-2034ny.pdf) [read]
- Subsidy-ranking memo: the per-project expected CO2 reduction (g per subsidy krone, lifetime and annual) is available for all 32 applications. It is an ex-ante quantity, usable as a "predicted dose" — [Trafikstyrelsen memo](https://www.trm.dk/media/wdmei0xt/2021-12-17-indstillingsnotat-pulje-til-groen-omstilling-af-indenrigsfaerger.pdf) [read]

**Other jurisdictions**
- US: NOAA MarineCadastre daily AIS zip files for 2024 are listed openly (`https://coast.noaa.gov/htdata/CMSP/AISDataHandler/2024/`, 367 links). This makes it possible to rebuild WSF or NYC Ferry activity. A HEAD request on one guessed filename returned 404, so the naming must be taken from the index [data, partial test].
- Netherlands, Scotland, BC, Istanbul: no open route or municipal ferry emission series found. Zeeland gives route fuel use only in a memo (1.6m litres diesel/yr for Vlissingen–Breskens) — [GS Zeeland 2023](https://www.zeeland.nl/sites/default/files/digitaalarchief/IB23_08d38a20.pdf) [read]
- Metered or operator outcomes for Ærø Ellen, the Copenhagen harbour bus and BC Island Class: only projections were found (E-ferry about 2,000 t CO2/yr; Movia −10% CO2 for Copenhagen public transport; Västtrafik "about one third" lower emissions from battery operation) — [CORDIS](https://cordis.europa.eu/project/id/636027) [read]; [Västtrafik](https://www.vasttrafik.se/en/about-vasttrafik/Sustainable-travel-with-Vasttrafik/electrification/) [read]

### Inferences
- The best replication-grade panel outside Norway is Finland ALas "Lau": metered-fuel-based, municipal, annual, 20 years, and openly downloadable. Its 2005–2024 flatness, given no binding mandates before 2026, is itself informative as a "no-mandate counterfactual" for a Nordic neighbour with similar geography and tendering. It is also a placebo country for the Norwegian 2015 decision. The Lake Finland treatment (12 sites, −98% promised) shows up from 2026–27, with Saaristomeri I in 2028–29. A pre-registered evaluation is feasible once 2027–2029 data are published (ALas updates yearly, about a 1-year lag).
- Sweden's NED can detect large shifts only. Göteborg's river ferries going electric in Dec 2025 are likely to be swamped by other Göteborg shipping. It is not suitable for a route-level evaluation without the raw Shipair output (not public).
- Denmark needs a self-built AIS activity model to quantify the state-tender and subsidy conversions. That is feasible (open AIS from 2006), but it is a new research build, not a download.

### Gaps
- FMI STEAM municipal or port-level outputs for Finland, Denmark and Sweden are not public. I did not find an FMI data portal with small-vessel ferry emissions by municipality.
- I did not check whether ALas "Lau" includes privately operated tendered connection vessels for every route, or how missing ELY fuel data are imputed.
- I did not request IVL/SMHI Shipair route outputs or DCE ferry-model inputs; both would need direct contact.

---

## Q3. Is there a multi-country AIS emission source enabling a cross-country municipal or port panel for small passenger vessels?

### Takeaway
No open multi-country source currently gives small-ferry emissions at municipal or port resolution. HELCOM/FMI STEAM gives country-level domestic totals only. EMSA THETIS-MRV covers only ships of 5,000 GT or more, and its public download is behind reCAPTCHA. Climate TRACE/OceanMind vessel-level AIS emissions exist but I found no public download confirmed. The practical cross-country route is raw open AIS: Denmark (full archive) and the US (NOAA). Combined with national inventories (Finland ALas, Sweden NED), that means a heterogeneous, not harmonised, panel.

### Cited findings
- HELCOM 2024 (FMI STEAM v4.3.x) reports Baltic totals for IMO-registered and non-IMO vessels, and country-level domestic CO2eq in 2024 (thousand tonnes): Finland 643, Denmark 916, Sweden 934, Germany 2,014. Non-IMO vessels were 3.4% of CO2. STEAM's shore-power module uses EU Alternative Fuel Observatory terminal data and assumes connection whenever both ship and terminal are equipped. No municipal or port breakdown is published — [HELCOM BSEFS 2024](https://helcom.fi/wp-content/uploads/2025/11/Emissions-from-Baltic-Sea-Shipping-in-2024-BSEFS.pdf) [read; local `ferries_multicountry/h.txt`]. Gridded STEAM rasters exist for 2018 plus projections (EMERGE) per the HELCOM metadata catalogue — [HELCOM metadata](https://metadata.helcom.fi/geonetwork/srv/api/records/df0b81ff-824a-4550-8948-fb71221baacd/formatters/xml) [snippet]
- EMSA THETIS-MRV: a test call to a guessed public-report API path returned 404. The MRV site loads Google reCAPTCHA, so I did not attempt automated download (an access control). Coverage is ships of 5,000 GT or more, so it misses almost all municipal ferries but includes large Ro-Pax vessels (e.g., Bornholm, Gotland, Molslinjen Kattegat) [data, failed test; local `ferries_multicountry/README.md`].
- Climate TRACE/OceanMind (UCSB emLab) produce monthly vessel-level AIS emissions (IMO 4th GHG Study method) for domestic and international activity. The documentation describes storage in an internal GCS bucket — [emLab ocean-ghg data delivery](https://emlab-ucsb.github.io/ocean-ghg/data_delivery.html) [snippet]. I did not verify public access for small passenger vessels.
- Global Fishing Watch, EMEP or CAMS shipping grids, and EDGAR: not checked in depth. They are gridded or fishing-focused and lack a ferry or route identity [no source opened; gap].

### Inferences
- A cross-country design that is credible to editors would be: Norway (MarU AIS, municipal) + Finland (ALas, metered fuel, municipal) + Sweden (NED, municipal, coarse) as outcome panels, plus Denmark through a self-built AIS model on the open DMA archive. Treatment would be coded from contract-level documents and TED. The harmonised outcome would have to be relative change within each country's series, not levels.

### Gaps
- No harmonised small-vessel (non-IMO) emission dataset across countries was found. THETIS-MRV manual download and Climate TRACE access terms remain untested.

---

## Q4. Ranking of candidate second cases (replication of the Norwegian design)

### Takeaway
1. Finland: best outcome data, with treatment from 2026+. Useful now as a placebo or control country and for a pre-registered future replication; the tenders score emissions rather than mandate them.
2. Denmark: a real binding clause in state tenders plus large subsidy-driven municipal conversion. There is no open outcome series, but open AIS allows a rebuild.
3. Sweden (Västtrafik): a binding minimum electric share, treated Dec 2025 / 2028. NED data are coarse.
4. Netherlands (Wadden 2029, Zeeland 2028): future and pre-registrable.
5. Scotland (SVRP): owner purchase.
6. Germany: owner purchases.
7. BC Ferries.
8. Washington State Ferries: 2030+.
9. Istanbul: unverified.

### Cited findings
- Comparison table (all facts as cited above):

| Rank | Jurisdiction | Requirement type and date | Treated connections and timing | Pre-existing electric share (does it bind?) | Outcome data and access | Cost data | Main confounders |
|---|---|---|---|---|---|---|---|
| 1 | Finland (KEHA/ELY road ferries; yhteysalus; Helsinki) | Award scoring of local emissions (30/100 in the Archipelago tender); Lake Finland winning bid −98% CO2 | 12 sites in 2026–27; 13 crossings from 2029; more from 2031/2033 | Low: Elektra/Altera hybrids in Parainen only | ALas "Lau" municipal kt CO2e and GWh, 1990 and 2005–24, open CSV [data] | Lake Finland EUR 234.8m vs 350.1m (20 yr); Archipelago EUR 260m est. | Bridges replacing ferries (8 crossings anticipated), capacity increases, Åland modelled |
| 2 | Denmark state routes | Contract clause: electric from renewables for the whole term (2022 tender) | 2 routes, 3 vessels; electric 2024/25–26 (delays) | Ellen (Ærø) from 2019; Movia harbour bus from 2020 | No open series; DMA open AIS 2006–2026 [data]; contract quarterly fuel reports (not public) | Alslinjen subsidy 13 mDKK/yr (2022 prices); single bidder | Yard delays, vessel swaps between routes |
| 2b | Denmark municipal | Subsidy pools 2021–22 (CO2 per krone ranking) | About 20 ferries; staggered by delivery | — | as above | Grants 230.7 mDKK (round 1); 5.4 bnDKK fast-conversion estimate | Selection on CO2 per krone; standard-ferry delays |
| 3 | Sweden Västtrafik | Minimum electric share per area plus biofuel for the rest by 2030 (board decision 2023) | Älvtrafiken Dec 2025; Södra skärgården Dec 2028; Koster | Elvy (2019) and Eloise (2022) hybrids | NED municipal domestic shipping, 1990–2024 gapped [data]; no ferry split | not obtained | Leisure boats, Gotland ferries in totals |
| 3b | Sweden Trafikverket | In-house Vision 45 (2018), HVO, newbuilds | 40 routes; electrification 2025–2031 | 7 cable plus 1 battery ferry | NED (coarse) | 54 mSEK extra HVO in 2026 | HVO shifts (not visible in AIS models) |
| 4 | Netherlands | Concession terms under consideration (Wadden 2029); Zeeland ZE study 2023 | 4 Wadden links in 2029; Vlissingen–Breskens after 2027 | Waterbus hybrids from 2022 | none open | Zeeland ≥ EUR 21.1m capex | grid capacity |
| 5 | Scotland | CMAL owner purchase | 7 e-vessels 2027–29 | Hallaig-class hybrids (not verified here) | none found | GBP 147.5m build / about 175m phase 1 | CalMac direct award |
| 6–9 | Germany / BC / WSF / Istanbul | Owner purchases or plans | — | — | NOAA AIS (WSF); none for the others | WSF USD 714.5m for 3 vessels | — |

### Inferences
- To answer "one unusual country" now, the strongest honest addition is a Nordic placebo/contrast panel: Finland ALas "Lau" 2005–2024, where there were no binding requirements, shows no trend break around 2015–2024 nationally. That supports the claim that the Norwegian decline is not a regional technology trend. Finland's 2024–26 scoring tenders and Denmark's 2022 binding clause then show the design spreading. They should be pre-registered as out-of-sample replications with outcomes in 2027–2030.
- A partial within-paper replication could code Denmark's 3 tender-electrified plus about 20 subsidy-electrified vessels and build AIS activity from the open DMA archive (2015–2026). The treatment there is mixed subsidy and tender, not a mandate, and that limitation must be stated.

### Gaps
- None of the non-Norwegian cases yet has 5+ post-treatment years of outcome data under a binding mandate.
- Cost per tonne for non-Norwegian cases cannot be computed without contract values for the municipal subsidy projects' operations, or outcome tonnes.
