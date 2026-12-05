# France pesticide ban gate (loi Labbe): notes for steps A-F, pre-rule data only

Retrieved 2026-12-05. Script `scripts/revival/r48_fr_pesticide_gate.py`; results `results/revival/r48_fr_pesticide_gate.json`; data and provenance `/home/user/zdata/fr_pesticides/` (`SOURCES.md`).
Evidence labels: FILE = I saw rows; OPENED = I read the document; SEARCH = search summary only; NOT VERIFIED.
No outcome was compared across 2017. Class-level sales are read for 2008-2015 only and concentration values / quantification remarks for 2008-2015 only (both enforced in code: `guard_sales_year`, `guard_value_year`; tested: 2016 requests raise `RuntimeError`). Station and analysis counts and limits of quantification (LQ) are produced for 2008-2024. For 2016+ the Hub'Eau request does not ask for `resultat` or `code_remarque`.

## A) The rule (OPENED: DILA LEGI open-data dump of 2026-11-08, consolidated texts with article histories; Legifrance itself returns a Cloudflare challenge, HTTP 403, not bypassed)

1. **Who is bound.** Code rural et de la peche maritime (CRPM) art. L253-7 II (version in force 2017-01-01, LEGIARTI000031090867; same wording today): "Il est interdit aux personnes publiques mentionnees a l'article L. 1 du code general de la propriete des personnes publiques d'utiliser ou de faire utiliser les produits phytopharmaceutiques mentionnes au premier alinea de l'article L. 253-1 [...], a l'exception de ceux mentionnes au IV du present article, pour l'entretien des espaces verts, des forets, des voiries ou des promenades accessibles ou ouverts au public et relevant de leur domaine public ou prive." (EN: public persons under CG3P L.1, i.e. State, local authorities, their groupings and public establishments, may not use or have used plant-protection products to maintain green spaces, forests, roads or promenades open or accessible to the public, on their public or private estate.) "Voiries" was added by the energy-transition law (loi 2015-992, art. 68); the never-applied 2014 wording (LEGIARTI000028573637) read "espaces verts, des forets ou des promenades".
2. **Exempt.** L253-7 IV: "Les II et III ne s'appliquent pas aux produits de bio-controle figurant sur une liste etablie par l'autorite administrative, aux produits qualifies a faible risque [...], ni aux produits dont l'usage est autorise dans le cadre de l'agriculture biologique." (EN: biocontrol list, low-risk, organic-approved products.) L253-7 II, second and third sentences (version since 2019-12-14): not applicable to treatments ordered against regulated pests, nor to treatments needed against "un danger sanitaire grave menacant la perennite du patrimoine historique ou biologique". L253-7 II bis: roads may still be treated "dans les zones etroites ou difficiles d'acces, telles que les bretelles, echangeurs, terre-pleins centraux et ouvrages" where a ban is not possible for safety reasons or imposes disproportionate burdens. Cemeteries and sports grounds are not named in L253-7 II; the ministry guide (OPENED, "Guide 0 pesticides", 2018, section Q&A) says they are covered "que s'ils font l'objet d'un usage de promenade ou d'espace vert avere", case by case (EN: only where a promenade or green-space use is established).
3. **Dates.** Loi 2014-110, art. 4 as amended by loi 2015-992 art. 68 (in force 2015-08-19, LEGIARTI000031127060): "I. L'article 1er entre en vigueur a compter du 1er janvier 2017. II. L'article 2 entre en vigueur a compter du 1er janvier 2019, a l'exception du IV de l'article L. 253-7 [...] qui entre en vigueur le 1er janvier 2017." The original art. 4 said 1 Jan 2020 and 1 Jan 2022 (LEGIARTI000028572701). So: public bodies 1 Jan 2017 (art. 1 = L253-7 II). Households: L253-7 III, "La mise sur le marche, la delivrance, l'utilisation et la detention [...] pour un usage non professionnel sont interdites", 1 Jan 2019 (art. 2). Self-service sale to households ended 2017-01-01 (loi 2015-992 art. 68 VI, OPENED fragment; ministry guide OPENED: "2017: fin de la vente en libre service"). Agriculture is not covered (L253-7 II and III target public persons and non-professional use).
4. **2021-2022 extension.** Arrete du 15 janvier 2021 (LEGI articles 1-4 OPENED; in force 2022-07-01 by its art. 3) created arts. 14-3 and 14-4 of the arrete du 4 mai 2017: same exemptions (biocontrol, low-risk, organic), use banned in private residential grounds, hotels and campsites, cemeteries and columbaria (3 degrees), family gardens, amusement parks, public areas in commercial zones, workplace green spaces, school collective areas, health and social establishments, childminders, sports facilities (12 degrees and 13 degrees; the ban on the item 12 degrees applies from 2025-01-01 per art. 3) and some aerodromes. The derogation article 14-4 was not retrieved: NOT VERIFIED.
5. **Penalties.** CRPM L253-17 I 3 degrees (version 2019-12-14, identical amount in the 2015-06-06 version): using products "en meconnaissance des dispositions des articles L. 253-7, L. 253-7-1 ou L. 253-8" is punished by "six mois d'emprisonnement et [...] une amende de 150 000 euros", which may be raised to 10 percent of mean turnover (EN: six months and EUR 150,000). Actual enforcement intensity NOT VERIFIED.

Not read in the Journal officiel itself: LEGI shows only "A modifie L253-7" for loi 2014-110 arts. 1-2; I did not download the 1.6 GB JORF dump.

Design implications from the text: the 2017 date is national and simultaneous for all public bodies (no staggered adoption in the law); the 2015 law moved the date from 2020 to 2017 (announced 2015-08-19); exemptions for biocontrol and organic products mean "professional non-agricultural sales" should fall only for chemical products.

## B) Sales data

- **BNV-D** (OFB, data.gouv.fr dataset `ventes-de-pesticides-par-departement`; page OPENED, years 2008-2024). Unit: department of the point of sale (100 units), by product (AMM) or substance; quantities in kg of substance. Buyer postcode exists only in the "registre" format from 2013 ("achats" files). FILE: only the 2015 department-product file (columns annee, code_departement, departement, amm, quantite_produit, conditionnement, eaj) was downloadable from the data.gouv.fr mirror, plus a community merge 2008-2019 (P. Vincourt: annee, departement, amm, substance, cas, quantite_substance, classification) of which only 2008-2015 was extracted (989,345 rows, 4,605 AMM numbers).
- **Blocked**: all `data.ofb.fr/catalogue/...` files, including every `ACHAT_CP_*` postcode file and the metadata PDF, answer an HTML "Requete non autorisee" page to scripted requests (evidence in `bnvd/blocked_html/`). Not bypassed. So postcode-level data and the 2008-2014 official files were not obtained; the community merge (derived from the same department files, extraction about 2020) stands in.
- **E-Phy** (ANSES, open CSV snapshot 2026-11-24, FILE): 15,182 products (13,772 PPP and mixed) authorised or withdrawn; one row per usage (about 81,800 usage rows); mentions such as "Emploi autorise dans les jardins" (EAJ); 82 percent of products withdrawn.
- **Classes** (product level, my rule): amateur = EAJ mention in E-Phy or `eaj == Oui` in the official 2015 file; professional non-agricultural only (`pro_nonag_only`) = not EAJ and every usage is in the E-Phy culture "JEVI" (jardins, espaces vegetalises et infrastructures: parks, paths, pavements, cemeteries, tracks); `pro_nonag_and_ag` = JEVI plus a crop usage (upper bound adds these); `pro_ag_only`. This matches the INRAE AVI-NODU segment "ZNA = produit professionnel ayant uniquement des usages en JEVI" and "ZNAA = amateur (EAJ)" (OPENED, hal-03503369, Table 1.1.1). Cross-check: E-Phy EAJ mention alone covers 72.7 percent of the 609 AMM flagged EAJ in the official 2015 file, so the union is used.
- **Tonnes of active substance, FILE, 2008-2015 only** (rounded):

| year | amateur (EAJ) | pro non-ag only | pro non-ag + ag | pro ag only | AMM not in E-Phy, not EAJ | total |
|---|---|---|---|---|---|---|
| 2008 | 7,468 | 830 | 24 | 55,435 | 1,885 | 65,644 |
| 2009 | 7,033 | 778 | 26 | 54,713 | 1,868 | 64,424 |
| 2010 | 5,282 | 512 | 26 | 54,691 | 1,518 | 62,066 |
| 2011 | 6,301 | 530 | 40 | 54,436 | 1,503 | 62,817 |
| 2012 | 5,899 | 480 | 50 | 57,274 | 1,542 | 65,246 |
| 2013 | 5,586 | 422 | 125 | 60,299 | 1,564 | 67,997 |
| 2014 | 5,999 | 311 | 156 | 68,267 | 1,617 | 76,387 |
| 2015 | 5,299 | 268 | 186 | 60,903 | 1,376 | 68,032 |

  Amateur using the E-Phy EAJ mention only: 4,650 (2008) to 3,148 (2015). A broad "no crop usage" upper bound (JEVI or "Traitements generaux" only, not EAJ) is 2,900-4,000 t a year but is dominated by metaldehyde, metam-sodium and glyphosate general-purpose products, i.e. mostly agricultural use. The strict professional non-agricultural class is therefore a lower bound (about 0.4-1.3 percent of tonnes); the true amenity share of glyphosate is unknown (glyphosate: 225 t in `pro_nonag_only` in 2013 against 6,726 t `pro_ag_only`).
- **Top five substances, professional non-agricultural, annual mean 2008-2015 (t)**: glyphosate 216.5, amitrole (incl. "aminotriazole") 86.1, sodium chlorate 82.8, ammonium thiocyanate 61.2, oxyfluorfen 10.4 (strict class). Mean 2013-2015 (strict class): glyphosate 163.6, amitrole 69.0, ammonium thiocyanate 48.1, oxyfluorfen 13.0, 2,4-MCPA 7.2. With the mixed products added (upper bound, 2013-2015): glyphosate 265.1, amitrole 70.3, ammonium thiocyanate 49.3, triclopyr 42.1, oxyfluorfen 13.0. 2,4-D enters at 6.1.
- **Pre-trend and caveats.** The strict class falls from 830 t to 268 t between 2008 and 2015 before any rule; part of this is real withdrawals (sodium chlorate, aminotriazole products) and part is the E-Phy snapshot (usage lists of withdrawn products are as at withdrawal). 2.0-2.9 percent of tonnes have AMM numbers absent from E-Phy. Sales are by department of the point of sale and buyer type is not recorded; EAJ products can be bought by professionals.

## C) Water data (Hub'Eau "qualite des cours d'eau" analyses, FILE; download complete: 9 parameters x 17 years, 153 files)

Parameters (Sandre codes verified against the Sandre referential and Hub'Eau labels): glyphosate 1506, AMPA 1907, aminotriazole 1105, 2,4-D 1141, chlorates 1752, sodium chlorate 5551, thiocyanates 1087, ammonium thiocyanate 5672, triclopyr 1288. Stations with at least one analysis, 2008 / 2012 / 2015 / 2016 / 2020 / 2024:

| parameter | 2008 | 2012 | 2015 | 2016 | 2020 | 2024 |
|---|---|---|---|---|---|---|
| glyphosate | 1,358 | 2,218 | 3,192 | 4,290 | 4,129 | 4,241 |
| AMPA | 1,366 | 2,205 | 3,191 | 4,257 | 4,118 | 4,234 |
| aminotriazole | 1,226 | 1,840 | 2,976 | 3,729 | 3,782 | 3,820 |
| 2,4-D | 1,677 | 2,886 | 3,302 | 4,085 | 3,903 | 4,246 |
| triclopyr | 1,699 | 2,511 | 3,029 | 3,719 | 3,762 | 4,155 |
| chlorates | 145 | 175 | 174 | 251 | 309 | 285 |
| thiocyanates | 145 | 200 | 196 | 1 | 0 | 22 |

Sodium chlorate (5551, 2016-2019 only) and ammonium thiocyanate (5672, 2021-2022 only) are coded under different Sandre numbers and have no pre-2016 rows; thiocyanates 1087 stop being measured after 2015. The analysis counts per year are in the JSON (glyphosate: 7,635 in 2008, 22,707 in 2015, 26,103 in 2016, 29,323 in 2024). Station coverage roughly doubles from 2008 to 2016 and the panel is unbalanced. Glyphosate LQ (median over analyses with an LQ): 0.10 ug/L (2008), 0.05 (2009-2012), 0.02 (2013-2019), 0.025-0.03 (2020-2024); LQ is missing on about 2,000-8,400 glyphosate rows a year. Share of analyses above the LQ (remark code 1), 2008-2015 only: glyphosate 0.26, 0.23, 0.23, 0.30, 0.35, 0.37, 0.36, 0.41; AMPA 0.48 to 0.67; aminotriazole 0.05-0.10; 2,4-D 0.21 falling to 0.06; triclopyr 0.05-0.11; chlorates 0.00-0.22 (jump in 2012); thiocyanates about 0. The rise in glyphosate quantification follows the LQ falling from 0.05 to 0.02, so quantification frequency is not comparable across years without LQ control.

**Noise in the sample** (all national glyphosate analyses 2010-2015: 70,013 analyses, 4,370 stations; "mean log concentration" uses LQ/2 for non-quantified results): SD across stations of the year-to-year change, stations with at least 4 analyses in both years (5,693 station-year pairs): quantification frequency 0.265 (by year pair 0.18-0.32); mean log concentration 0.735 (0.45-0.87). Without the 4-analysis rule: 0.272 and 0.897. The mean change in log concentration swings between -0.45 and +0.26 by year pair, driven by LQ changes.

## D) Exposure data

- Station list and coordinates: FILE, 25,607 stations, all with latitude, longitude and commune code (`hubeau/stations_pc.parquet`); 25,159 match a CLC 2012 commune code.
- Urban land cover: FILE, SDES CORINE Land Cover by commune (5 classes, 1990-2012; COG 2010 codes, 71,512 communes in 2012); urban share = artificial surface share of commune area. No 5 km buffers (no GIS libraries installed, no CLC polygons downloaded).
- Pre-2017 voluntary adopters: FILE only for Ile-de-France, "Objectif zero pesticide" regional survey (data.gouv.fr datasets of 2014 and 2015, 1,300 communes). There is no per-commune adoption year, only the practice level at the snapshot. 2014: zero pesticide total 125, zero except constrained spaces 160, reduction under way 500, usual use 39, not stated 476. 2015: 157, 202, 512, 66, 363. So 285 (2014) and 359 (2015) communes at zero or near zero. Terre Saine and Bretagne charter lists: SEARCH only. The search summaries mention 317 labelled collectivites at the 2018 ceremony and 534 "zero phyto" Breton communes in 2022 (the Region's 2022 prize release), neither an open list, neither pre-2017 by year; no open CSV found on data.gouv.fr (queries "terre-saine", "zero phyto", "FREDON", "Phyt'Eaux" returned nothing). FREDON, Phyt'Eaux Cites, Alsace Commune Nature: NOT VERIFIED (nothing found). geo.api.gouv.fr unreachable (connection reset).

## E) Placebo (2010-12 to 2013-15, glyphosate, pre-rule only)

Stations with at least 4 analyses in both periods: 3,531; with CLC match 3,508. Urban = top quartile of commune urban share (cut 0.1405; mean 0.354), rural = bottom half (cut 0.0591; mean 0.022): 877 urban and 1,754 rural stations, 90 departements, 2,631 stations. Model: first difference (= station FE plus period FE), SE clustered by departement; permutation of the urban label across stations, 500 draws, seed 45.

| outcome | coef (urban minus rural change) | clustered SE | 95% CI | permutation SD | permutation p | SD of station change |
|---|---|---|---|---|---|---|
| quantification frequency | +0.023 | 0.022 | -0.021, 0.067 | 0.012 | 0.064 | 0.297 |
| mean log concentration | +0.051 | 0.039 | -0.027, 0.129 | 0.025 | 0.042 | 0.620 |

The label permutation ignores departement clustering, so its SD is about half the clustered SE; the clustered SE is the one to use. 80 percent power minimum detectable effect (2.8 SE): 0.062 in quantification frequency (about 13 percent of the 2010-12 mean of 0.466) and 0.110 in mean log concentration (about 11 percent in level). The two-period 2013-15 values include the LQ shift from 0.05 to 0.02, which affects all stations in the same way but not necessarily urban and rural stations equally.

## F) Prior work (only documents I opened)

Four searches (two French, one English, one French on sales) found no published evaluation of the Labbe law or of "zero phyto" in towns on water concentrations with a comparison group.
- EEA, "Banning pesticide use in French cemeteries" (web page, OPENED): cites the French Ministry of Agriculture for a 92 percent fall in non-agricultural pesticide use between 2009 and 2020 and says the law "has played an important role". No comparison group; before-after; sales indicator.
- DRAAF Pays de la Loire, BNV-D work note, 2025 (slides, OPENED): sales of EAJ products "divisees par plus de 6 entre 2008 et 2023", main explanation "reglementation -> loi Labbe (2017 et 2019)". Regional, no comparison group, no test.
- INRAE, Collard et al., "Analyse des variations interannuelles des ventes de produits phytosanitaires et du NODU", 2020 (hal-03503369, OPENED in part: segment definitions): splits sales into agricultural, ZNA (professional, JEVI only) and ZNAA (amateur) segments for 2008-2017; it decomposes year-to-year variation but is not a causal evaluation of the Labbe law. No comparison group for the law.
- Tubingen (Huhn) group, Water Research 2024, via press article (phys.org PDF, OPENED the press text, not the paper): glyphosate in European rivers (including French authorities' data) shows summer peaks and may come largely from wastewater (detergent phosphonates), not herbicides; "European reduction measures have not led to any noticeable reduction". Not a Labbe evaluation. Relevant threat: urban stream glyphosate and AMPA may not respond to public-body spraying bans.
- Search snippets not opened: Assemblee nationale reports claiming uses "reduits de plus de 95 %" (ambiguous), Senate briefing on diffuse pollution (June 2025).

## Blocked or uncertain (summary)
Legifrance (Cloudflare 403); data.ofb.fr files (WAF "Requete non autorisee"): no postcode purchases, no official 2008-2014 sales files; geo.api.gouv.fr (reset); original JO text of loi 2014-110 and arrete art. 14-4 not read; no open Terre Saine, Bretagne, FREDON or Alsace commune lists; no per-commune adoption years anywhere; no buyer-type field in BNV-D.
