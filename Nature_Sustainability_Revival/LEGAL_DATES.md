# Legal treatment dates used in R7 (green-procurement mandates)

Compiled 2026-12-04 from primary sources: Gazzetta Ufficiale, Normattiva, the MASE "CAM vigenti" page, EUR-Lex, and the
national legal databases listed below. Confidence: **H** = read in the primary text; **M** = derived from a statutory rule
or a secondary official source; **L** = not verified. L countries are excluded from the "high-confidence" specification.

## A. Italy — mandatory Criteri Ambientali Minimi (CAM)

| Measure | In force | Content | Source |
|---|---|---|---|
| L. 221/2015 art. 18 (art. 68-bis D.Lgs 163/2006) | 2 Feb 2016 | **100%:** lighting, office IT, building energy services. **≥50%:** waste, cartridges, green space, paper, catering, cleaning, textiles, furniture. Later CAMs covered automatically. | gazzettaufficiale.it/eli/id/2016/01/18/16G00006/sg (H) |
| D.Lgs 50/2016 art. 34 | 19 Apr 2016 | ≥50% of tender value; 100% for energy-efficiency categories | normattiva …2016-04-18;50~art34 (H) |
| D.Lgs 56/2017 art. 23 | 20 May 2017 | All CAM categories, any contract value (100%) | normattiva …2017-04-19;56~art23 (H) |
| D.Lgs 36/2023 art. 57(2) | effective 1 Jul 2023 | Obligation maintained | normattiva …2023-03-31;36~art57 (H) |

**CAM categories in force by 2017** (adopting decree): furniture and textiles (DM 22/2/2011); lighting and office IT (DM 22/2/2011,
revised 2013 and 2017); catering and windows (DM 25/7/2011); building energy services (DM 7/3/2012); road vehicles (DM 8/5/2012);
cleaning (DM 24/5/2012); paper (DM 4/4/2013); green space (DM 13/12/2013); urban waste and cartridges (DM 13/2/2014); street
furniture (DM 5/2/2015); construction and incontinence aids (DM 24/12/2015); healthcare sanitisation (DM 18/10/2016).

**Not in force by 2017:** printing/printers (2019), laundry (2020), work footwear (2018).

**CPV codes:** decrees before 2017 list no CPV codes. The mapping in `scripts/revival/r7_green_mandates.py` uses codes printed in
later CAM decrees for the same category where available, and CPV nomenclature otherwise. ANAC/MASE treat the CPV codes in CAM
decrees as indicative only.

## B. Clean Vehicles Directive (EU) 2019/1161

The Directive applies to procedures whose call for competition is sent after 2 Aug 2021.

**Covered contracts:**
- purchase, lease or hire of M1/M2/N1 and N2/N3/M3 road vehicles;
- public service obligation passenger transport contracts;
- the Annex Table 1 services: 60112000, 60130000, 60140000, 90511000, 60160000, 60161000, 64121100, 64121200.

**Application date used** (month; in force / applicable to new procedures):

| MS | Date | Conf. | MS | Date | Conf. | MS | Date | Conf. |
|---|---|---|---|---|---|---|---|---|
| AT | 2021-08 | H | FR | 2021-11 | H | NL | 2021-11 (retroactive to 2 Aug) | H |
| BE (fed.) | 2022-06 | H | HR | 2021-08 (in force May; Directive date) | M | PL | 2022-01 (24 Dec 2021) | H |
| BG | 2024-01 | L | HU | 2022-10 | H | PT | 2021-11 | M |
| CY | 2022-06 | L | IE | 2021-08 | H | RO | 2021-08 | L |
| CZ | 2022-12 | H | IT | 2021-12 | H | SE | 2022-06 | H |
| DE | 2021-08 (in force Jun; procedures after 2 Aug) | H | LU | 2021-11 | M | SI | 2021-08 | M |
| DK | 2021-09 | H | LV | 2021-09 | M | SK | 2021-08 | H |
| EE | 2023-04 | M | MT | 2022-02 | M | ES | 2021-11 | H |

**Excluded:** EL and LT (entry-into-force date not verified); NO, IS and LI (EEA incorporation 1 Apr 2024, with no national
transposition found).

Primary sources consulted (the exact act per country is named in the national database for that country):
- the EUR-Lex NIM page for 32019L1161;
- ris.bka.gv.at (AT), gesetze-im-internet.de (DE), retsinformation.dk (DK), boe.es (ES), finlex.fi (FI), and legifrance via
  aida.ineris.fr (FR);
- normattiva (IT), api.sejm.gov.pl (PL), zakonyprolidi.cz (CZ), njt.jog.gov.hu (HU), irishstatutebook.ie (IE);
- officielebekendmakingen.nl (NL), svenskforfattningssamling.se (SE), slov-lex.sk (SK);
- legilux (LU), likumi.lv (LV), legislation.mt (MT), riigiteataja.ee (EE), amt-autoridade.pt (PT).
