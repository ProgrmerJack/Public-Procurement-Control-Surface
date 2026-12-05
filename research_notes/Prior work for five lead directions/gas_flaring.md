# Prior work: Zero Routine Flaring pledge, leakage, and what reduces flaring (searched 2026-12-05)

Claim checked: endorsers of the World Bank 2015 ZRF pledge (governments and companies) cut satellite-measured flaring by X% relative to non-endorsers; Y% of it reappeared at non-endorser sites (asset sales / production shifts); regulation, sanctions and asset transfers explain Z% of global flaring change 2012-2025; using the World Bank/Payne site-level VIIRS file.

## Verdict: PARTLY TAKEN (see end)

## Works found (OPENED = read text myself; SEARCH-only = seen in search snippet or metadata only, not verified)

1. Chang, Christensen, McKinley. "Beyond Greenwashing: Environmental Commitments and Gas Flaring in the African Oil Sector" (earlier: "Filling the Governance Gap..." Aug 2024, SSRN 4937655; "Environmental Commitments in the African Oil Sector: Sustainability or Greenwashing?" Apr 2025). Chicago Booth BFI WP 2024-103. Latest version: Nov 2025 (BFI header "updated December 2025"). OPENED all three PDFs (bfi.uchicago.edu/wp-content/uploads/2024/08/ssrn-4937655.pdf; ..CCM_Oil_Paper_04012025_SSRN3.pdf; ..CCM_Oil_Paper_11272025_SSRN4.pdf). SSRN page itself: BLOCKED (403).
   - Unit: (a) global field-year from World Bank GFMR file, current-operator snapshot, onshore, staggered DiD around company commitment date; 524 committed fields in 73 countries (Apr 2025 version), 2012-2022; (b) Africa block-year from Enverus (non-public, with transaction history), N and W Africa, 22 countries, VIIRS Nightfire 2012-2023 (Cedigaz constant 0.0281), block ownership panel; methane (Sentinel-5P) used to test venting substitution.
   - Treatment: company ZRF commitment (60 companies; dates hand-matched from the WB ZRF dashboard); awards forfeited; divestments committed-to-uncommitted.
   - Estimates: Aug 2024: global reported flaring -37% by yr 3 (Africa -55%, ROW -24%); continuously operated African blocks -35% to -41%; committed-to-uncommitted divestment +70% (Aug 2024) / +153% (Apr 2025) flaring within 3 yrs; only 11 such divestitures / ~6% of committed blocks; net -58 Mt CO2e/yr (Apr 2025). Nov 2025 version: world reported -22% by yr 3 (Africa -45%, ROW -16%); conservatively 11% net reduction in African flaring.
   - Leakage: finds it real but small; "largely immaterial".
   - Governments: does NOT study government endorsers; footnote says Liu et al. 2023 and Wen et al. 2023 do country endorsements and that their own improvements after corporate commitment are stronger in countries that have NOT endorsed.
   - Pitfall they flag: WB GFMR file carries current operator only; footnote says the version downloaded 29 Mar 2024 had operator identities and "the current version no longer does".
   - Differs from claim: company-level, Africa for leakage, no government endorsers, no regulation/sanction comparison, no 2022-2025 rise, no global site-level leakage.

2. Ghosh, Jean, Saha. "Voice Until the Last Exit: Ownership Structure and the Limits of Voluntary Environmental Commitments". Draft 16 Apr 2026 (has "XXX" editing notes). Kellogg / PSE / Geneva. https://www.sanjanaghosh.com/files/Ownership_Structure_and_Environmental_Outcomes_in_Oil_and_Gas__Draft.pdf OPENED (PDF text).
   - Unit: asset-year; Rystad UCube ownership (equity shares, operator, transactions) matched to VIIRS Nightfire flares (5-step spatial match; 95.3% of flared volume matched); ~20,000 assets, >120 countries, 2012-2024 (a 25,242-asset universe).
   - Treatment: staggered company ZRF endorsement (dates from first appearance on WB endorsers page via Wayback Machine snapshots) and exit of committed owners.
   - Estimates: at least one committed equity owner -> flaring ~45% lower after 9 yrs; when the last committed owner divests, flaring +40% in 2 yrs and >90% in 6 yrs ("last good owner effect"); no rise if another committed partner stays.
   - Differs: global asset-level leakage is covered (for companies), but no government endorsers, no regulation/sanctions, no aggregate global decomposition, no share-of-global-change estimate. Closest rival to the intended paper. Not yet in SSRN as far as I could see.

3. Wen, Xiao, Peng (2023). "The effects of the 'Zero Routine Flaring by 2030' initiative: International comparisons based on generalized synthetic control method". Environmental Impact Assessment Review 100, 107095. doi 10.1016/j.eiar.2023.107095. SEARCH-only (ScienceDirect blocked 403; Crossref lists no abstract). Per search snippets: 45 oil-producing countries 1994-2021, generalized synthetic control + multiphase DiD; significant flaring reduction in endorsing countries, larger in developing countries; moderated by oil asset income. Country-level, government endorsers; no site data, no leakage, no regulations/sanctions. Note: Ghosh et al. cite it as SSRN 4552385, but that SSRN number is a different paper (Crossref) - ignore.

4. World Bank GFMR Global Gas Flaring Tracker Report, June 2026 (doi 10.1596/45260; Payne data). OPENED full PDF. Descriptive comparison, country level: 2012-2025 flare volume +10% in ZRF-endorsing countries vs +24% in non-endorsers; 2025 global flaring 167 bcm (new methodology), third annual rise; endorsers cover ~55% of flaring; top 9 countries = 83%; increase driven by Russia, Mexico, Iran (2024-25). Notes endorsement dates vary 2015-2025, government self-reports <45%. No causal design, no company transfer analysis. July 2025 edition (opened): endorsers' volume -1% 2012-2024 (92 to 91 bcm), intensity -12%; non-endorsers +16% volume, +25% intensity; top 5 endorsing flarers (Iraq, Nigeria, Mexico, Russia, US) = 75% of endorsers' flaring. This is the "X%" of the claim in descriptive form for governments.

5. Fioretti, FitzPatrick, Iaria (2026). "The Environmental Costs of Sanctions: Flaring and Venting in Venezuela". NBER WP 35512, July 2026; forthcoming Environmental and Energy Policy and the Economy vol 8. OPENED abstract page. Six Latin American countries 2012-2024, field-level, VIIRS flaring + methane; Venezuela per-barrel flaring x2.5 while output fell two-thirds; comparison to unsanctioned neighbours; Chevron licence Nov 2022; abstract also notes Iran after 2018. Covers strand (d) for Venezuela; not Russia 2022; not global.

6. Xu, Huson (2026). "Passing the Torch: Climate Activism, Asset Sales, and Natural Gas Flaring". SSRN 7448958. Abstract read via Crossref API (SSRN page BLOCKED 403), full text not read. Well-level (precise coordinates) VIIRS flaring; wells sold by public firms to private operators show higher flaring intensity than adjacent non-sold wells; selection-of-dirty-wells not supported. Country not stated in abstract (likely US; unverified). Strand (c) evidence on divestment leakage; no pledge, no governments.

7. Ho, Najjar, Schaufele (2026). "Co-Product Pollution: Theory and Evidence from Oil and Gas Flaring". SSRN 7537999. Abstract via Crossref only. Canadian flaring regulation caused a 55% fall in oil production and "substantial leakage" (likely Alberta/Canada). Regulation strand; production-shift leakage, not pledge. Not verified beyond abstract.

8. CATF (Feldman, Patel, Turitto), "Flaring Accountability", 12 Nov 2024. OPENED (first 100k chars). Rystad UCube + WB VIIRS 2023 flares matched to operators and equity owners for 10 IOCs; ~7% of global flaring on equity basis; ~61% of attributed flaring at non-operated assets; only ~30% of 2022 reported flaring is "routine"; ownership changes (Chevron Iraq 2023, Eni Congo/Nigeria) complicate attribution. Descriptive, single year.

9. The Examination / Bloomberg (Evans, Elgin), 5 Oct 2026. OPENED. Journalism: ~2,000 flares lit >50% of clear observations in 2024, hundreds operated by endorsers; some companies cut reported numbers by selling high-flaring operations; BP/Eni Angola moved into Azule Energy (2022), flares 561 million m3 in 2025. Descriptive.

10. EDF (Malek et al.), "Transferred Emissions", 2022 (and CNBC summary). SEARCH-only. 3,000+ deals 2017-2021, case studies of flaring after transfers, 298 deals worth $144.9bn moved assets from companies with flaring commitments to those without (per search snippet). Advocacy, not econometric.

11. UT Austin LBJ/Cockrell (Sept 2024) activism and flaring intensity simulation. SEARCH-only. Agent-based style; not an evaluation of the pledge.

12. Liu et al. (2023) "Global declines of offshore gas flaring inadequate to meet the 2030 goal", Nature Sustainability 6:1095. SEARCH-only. Offshore flares from Sentinel-2; "five years behind" ZRF; cited by Chang et al. as doing country endorsements (as per their footnote).

13. Dubey, Davis, Balcombe (2026-06-22, ChemRxiv) "How much are we really flaring? A new gas flare tracker..." Crossref abstract only: 158 bcm in 2025, 43% more data by handling cloud; 6.7 bcm above WB 2024. Measurement.

14. Si et al. (2026-10, EarthArXiv doi 10.31223/x59519) "Satellite-based Assessment of Continuous and Episodic Flaring Regimes..."; Crossref abstract only; per search snippet says ZRF endorsers do better than non-endorsing countries (ResearchGate page BLOCKED 403).

15. Reviews of regulation: Agerton/Gilbert/Upton; Kellogg/Gilbert/Upton/Lade "Costs of inefficient regulation: Evidence from the Bakken" (JEEM 2020, SEARCH-only: ND capture rule, 44% cheaper via tax); Blundell et al. health (J Public Econ, SEARCH-only); Rice and Mines working papers on Texas vs ND (SEARCH-only). Single-state, not global, no satellite panel of rules.

16. Nigeria: World Bank blog on child health (SEARCH-only; reported flaring >30% below satellite after 2018 fines); CGD super-emitter paper (SEARCH-only); OPML. No causal evaluation found.

17. Russia: World Bank regulations page "Russian Federation" (SEARCH-only; Decree 1148 2012, 95% target); S&P Global decade review, Crowley-Vigneau et al. (SEARCH-only). Descriptive; no causal sanctions-on-flaring study for Russia 2022 found.

18. Zhou (Hanken) "Shareholder pressure and GHG emissions leakage: Evidence from divested plants" (SEARCH-only): industrial plants, not flaring. Duchin, Gao, Xu (J Finance, "Sustainability or greenwashing", SEARCH/cited) plants not flaring.

19. Measurement: ACS ES&T 2025 "Gas flaring is likely underestimated by satellites due to undetected small flares" (SEARCH-only; W Canada VIIRS detects ~7% of sites, industry reports ~2.2x); Zhizhin et al. multiyear catalog; Remote Sensing 18(22):3909 "From site-level detections to monthly/annual national totals" (BLOCKED 403, snippet only); WB Jan 2026 methodology brief (opened, little content).

20. OIES NG 204 (May 2026) "Flaring from Oil and Gas Upstream Operations: Is it a lost cause?" BLOCKED 403; snippet-only: methodology revision, 36 governments/60 companies.

## Specifics for the ZRF working paper (SSRN 4937655)
Authors Samuel Chang (PhD, Chicago Booth), Hans B. Christensen (Booth), Andrew McKinley (Booth; Stanford Law). Versions: Aug 2024; Apr 2025; Nov 2025 (BFI "updated December 2025"). Site-level satellite analysis only for N and W Africa blocks (22 countries) from Enverus; global part uses WB reported fields with current-operator snapshot. Outcome: reported (WB) for global, VIIRS for Africa. Design: staggered DiD with country-year FE; awards/divestment event studies; aggregation of net effect. Conclusion: leakage exists but small; commitments are fulfilled mainly through operational change, stronger in weak-governance Africa. No government endorser analysis. ECGI blog summary (18 Nov 2025, Chang) OPENED.

## Access status of sources needed for design
- WB site-level and country flare files (Excel, 2012-2025): page loads; page lists no operator field; Chang et al. say operator names were removed from the public file after March 2024. Operator-to-site matching now needs Rystad/Enverus (commercial) or own matching.
- ZRF endorsers list (37 governments, 60 companies): loads, NO dates. Dates require the WB ZRF reporting dashboard (subset) or archived page snapshots (Ghosh et al. used Wayback; I did not).
- WB Global Flaring and Venting Regulations database (flaringventingregulations.worldbank.org): BLOCKED to my fetch (403) - dates of national rules not verified.
- OpenAlex API: rate-limited (429) via fetch tool; Crossref worked.
- SSRN, ScienceDirect, ResearchGate, MDPI, OIES, preprints.org: BLOCKED (403).

## What remains open
- Government endorsers with a causal design and global site-level data (only Wen et al. country synthetic control exists, 2023, up to 2021).
- Global site/operator-level leakage to non-endorsers outside Africa with an endorsement design (Ghosh et al. cover global assets but via owner exit, not government or aggregate leakage share).
- Horse race: pledge vs national regulation vs sanctions vs asset transfers, and a share-of-global-change (Z%) decomposition. Not found anywhere.
- 2022-2025 rise decomposed (WB tracker is descriptive).
- Russia 2022 sanctions and flaring; Iran beyond a mention.

## Groups likely to publish soon
Chang/Christensen/McKinley (Booth; in revision, editor named in Nov 2025 acknowledgements); Ghosh/Jean/Saha (draft Apr 2026); Xu/Huson; Fioretti/FitzPatrick/Iaria (NBER); Ho/Najjar/Schaufele; WB GFMR + Payne/Colorado Mines (owns the file); Capterio/CATF (Rystad-based attribution).

## Pitfalls reported
- Operator names are a current snapshot (Chang et al.), and removed from the public file.
- Reported company flaring counts only operated sites (CATF: 61% of IOC-attributed flaring is non-operated).
- VIIRS misses small flares (Canada ~7% of sites), cloud cover; new 2026 WB methodology doubled flare count and changed country series (US and Canada lower, Iran/Iraq higher); pre-2012 not recalibrated; enclosed combustors can lower detections after regulation.
- Flaring per barrel vs volume; oil output as confounder (Algeria, Libya declines due to output; Venezuela).
- Endorsement dates vary 2015-2025; country endorsement dates unavailable on the WB page; selection of low-flaring firms into pledge (Examination: Diamondback non-signer behaves like signer; Chang et al. use country-year FE).
- Joint ventures/partial ownership (Azule, Rystad equity shares).
