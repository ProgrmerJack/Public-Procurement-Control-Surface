# Benefit values for electric school bus replacement: source extraction (R65)

Extracted 2026-12-05. Values are copied from the sources named; nothing is computed or interpreted here. Quotes are verbatim from the text layer of each file (hyphenation marks removed where the PDF text layer inserted soft hyphens).

Source classes: J = journal article text or figure/table labels, read by me. SI = supplement, read by me. P = public agency document, read by me. CODE = authors' public replication code deposit, read by me (not one of the J/SI/P classes; it is the authors' own code, not peer-reviewed text). SEARCH = seen only in a search summary (none used for values below).

## 0. What was and was not obtained

| Item | Result |
|---|---|
| Choma, Robinson, Nadeau, PNAS 121(22), e2320338121 (published 2024-05-20), main article PDF, 12 pages | Read in full text layer (J). Copy used: https://stnonline.com/wp-content/uploads/2024/06/choma-et-al-2024-adopting-electric-school-buses-in-the-united-states-health-and-climate-benefits.pdf (HTTP 200; the PNAS publisher PDF, header "Downloaded from https://www.pnas.org ... June 23, 2024", open access CC BY). Saved at /home/user/zdata/school_bus/choma_pnas/raw/choma2024.pdf |
| pnas.org article page and pnas.org SI link | **blocked**: HTTP 403 (curl). Not bypassed. |
| PubMed 38768355 | **blocked**: browser-verification page ("enable cookies and reload"); curl HTTP 203, WebFetch returned the verification page. Not bypassed. |
| PMC PMC11145267 article page | opens (HTTP 200); lists SI Appendix (pnas.2320338121.sapp.pdf) and Datasets S1 to S6 (sd01 to sd06.csv) |
| PMC links to the SI Appendix PDF and Datasets S1 to S6 | **blocked**: each link answered HTTP 200 but with a "Checking your browser ... reCAPTCHA" challenge page (sd05 and sd06: "Preparing to download ..."), not the file. Not bypassed; the challenge pages were deleted. **The SI Appendix was therefore not read** (no SI class values). |
| Authors' replication deposit, Harvard Dataverse doi:10.7910/DVN/SETWX7 (CC0) | Dataverse file API opened normally. Contains code and input .RData files, no results tables. I downloaded the ReadMe and Results_With_Emissions.R only (in /home/user/zdata/school_bus/choma_pnas/dataverse_code_raw/). The large RData inputs (1.5 GB each) were not downloaded and the model was not run. |
| EPA SC-GHG report, final, Nov 2023 | Read (P). PDF at /home/user/zdata/school_bus/epa_scghg_2023/raw/ |
| NCHS urban-rural file | Downloaded (P), see section 5. |

**Consequence for the main table (section 1):** the per-bus values by replaced-bus model year and county class sit in SI Appendix Fig. S10 (main text: "Benefits of replacing MY 2005 diesel buses ... (Fig. 3 and SI Appendix, Fig. S10)"; "$207,200 in health benefits (SI Appendix, Fig. S10)"). That figure and the datasets were blocked. The main article gives per-bus values only for the 2017 fleet average by county class (Fig. 1) plus a few single numbers, and gives per-mile values for every model year by county class (Fig. 3, Fig. 4). Those are tabulated below as read. The per-bus cells that are not in the main article are marked "not read".

## 1. Benefit tables

All values 2022 USD, "ESB replaces DSB" (benefit = diesel-bus health impact minus electric-bus health impact), health benefits for ambient PM2.5 only. Class labels as in the figures.

### 1a. Per bus (Fig. 1, page 3), replacing the average diesel bus in the 2017 fleet (J)

Fig. 1 caption: "(A) Health benefits of school bus electrification, when replacing the average diesel bus in the fleet in 2017, by driving location and outcome. (B) Health impacts of the school bus fleet in 2017, by driving location and pollutant species. Locations are classified using NCHS's Urban-Rural classifications (43)." Axis label: "2022 USD per bus".

| County class | Health benefit per bus (Fig. 1A) | Climate benefit per bus | Total per bus | Diesel bus health impact per bus (Fig. 1B, before subtracting electric bus) |
|---|---|---|---|---|
| Large central metro | $85,800 | $40,400 (single national value, not by class) | not stated by class | $87,800 |
| Large fringe metro | $43,200 | $40,400 | not stated | $45,200 |
| Medium metro | $39,600 | $40,400 | not stated | $41,600 |
| Small metro | $26,400 | $40,400 | not stated | $28,300 |
| Micropolitan | $20,400 | $40,400 | not stated | $22,400 |
| Non-core ("Rural") | $16,800 | $40,400 | not stated | $18,700 |
| U.S. average | $43,800 | $40,400 | $84,200 | $45,800 |
| Electric school bus health impact per bus (Fig. 1B) | | | | $2,000 |

Quotes. Abstract (p.1): "replacing the average diesel bus in the U.S. fleet in 2017 with an electric bus yields $84,200 in total benefits. Climate benefits amount to $40,400/bus, whereas health benefits amount to $43,800/bus due to 4.42*10-3 fewer PM2.5-attributable deaths ($40,000 of total) and 7.42*10-3 fewer PM2.5-attributable new childhood asthma cases ($3,700 of total)." Results (p.2): "We find that the benefit of replacing the average diesel bus in U.S. fleet in 2017 with an electric bus is $84,200 per bus, with $43,800 in health benefits and $40,400 in climate benefits due to a reduction in GHG emissions of 181 t of CO2-eq. per bus (Fig. 1)." Page 3: "health benefits of replacing the average bus in each area's fleet in 2017 vary from $85,800 in large central metropolitan counties to $16,800 in noncore ("rural") counties". The paper does not give a per-class total (health plus climate) in the text I read.

### 1b. Per bus, other single values stated in the main text (J)

| Case | Value | Page and quote |
|---|---|---|
| MY 2005 diesel replaced, large central metro, electric bus replaces all diesel miles | health $207,200 per bus | p.3: "An electric bus that entirely replaced MY 2005 diesel miles driven in central large metropolitan areas would achieve $207,200 in health benefits (SI Appendix, Fig. S10)." Also abstract: "Replacing old, MY 2005 diesel buses in large cities yields $207,200/bus in health benefits" |
| Large metropolitan (central plus large fringe), 2017 fleet | health $62,200 per bus | p.3: "health benefits of $62,200 per bus" |
| Hartford and New York City metro areas | $11,200 and $135,500 | p.3: "varying between $11,200 and $135,500 for electric buses driven in the Hartford and New York City metropolitan areas, respectively" |
| Counties, 2017 fleet | $822,000 (New York County, NY) to -$800 (Washington County, ME) | p.3, Fig. 2 (p.4) |
| School districts | $503,300 (New York City Department of Education) to -$800 | p.3 (Dataset S4, not read) |
| Sensitivity (carbonaceous PM 5 times more toxic by mass) | "electric bus benefits increase by roughly a factor of 3 when older buses in metropolitan areas are replaced, and by roughly a factor of 1.5 to 2 when diesel buses in rural areas or newer buses are replaced" | p.4 |
| Ratios between model years | "roughly 7 times larger than replacing MY 2010 diesel buses, 16 to 18 times larger than replacing MY 2020 diesel buses, and 1.7 to 2.4 times as large as replacing the average school bus in the fleet in 2017" (MY 2005 replaced) | p.3 |

### 1c. Per bus, model year by county class (SI Appendix Fig. S10): **not read** (blocked, see section 0)

| Replaced diesel bus | Large central | Large fringe | Medium | Small | Micropolitan | Non-core | U.S. avg |
|---|---|---|---|---|---|---|---|
| Fleet average 2017 | $85,800 health (Fig. 1A, J) | $43,200 | $39,600 | $26,400 | $20,400 | $16,800 | $43,800 |
| MY 2005 | $207,200 health (text, J); others not read | not read | not read | not read | not read | not read | not read |
| MY 2010 | not read | not read | not read | not read | not read | not read | not read |
| MY 2020 | not read | not read | not read | not read | not read | not read | not read |
| Climate benefit per bus, all cells | $40,400 for the 2017 fleet average (p.1); the paper states it does not capture climate variability between cases (p.4: "we do not capture variability in climate benefits of electric buses due to, e.g., variation in diesel bus fuel economy and electricity grid emissions"). Whether SI Fig. S10 uses the same climate value for MY 2005, 2010, 2020 buses is not read. |

The replication code (CODE, Results_With_Emissions.R lines 773 to 830, section "4.5.11. Results for Figure S10") builds Fig. S10 as "Benefits per bus, by outcome & urbanization" for "NEI","MY2005","MY2010","MY2020" and writes those per-bus numbers to a data frame, but the numbers are only produced by running the model on the 1.5 GB input files. Not run.

### 1d. Per mile (Fig. 3, p.5), base case, health benefit of replacing each diesel bus type with an electric bus (J)

Read exactly from the figure labels in the PDF text layer. Axis label: "2022 USD per mile". Fig. 3 caption: "(A) Per-mile health benefits of school bus electrification, by bus MY, driving location, and outcome. (B) Per-mile health impacts of school buses, by bus MY, driving location, and pollutant species. Locations are classified using NCHS's Urban-Rural classifications (43). DSB: Diesel School Bus. ESB: Electric School Bus."

Fig. 3A, health benefit per mile (USD):

| Replaced diesel bus | Large central | Large fringe | Medium | Small | Micropolitan | Non-core | U.S. avg |
|---|---|---|---|---|---|---|---|
| Fleet in 2017 | 0.55 | 0.28 | 0.25 | 0.17 | 0.13 | 0.11 | 0.28 |
| MY 2005 | 1.32 | 0.63 | 0.45 | 0.30 | 0.22 | 0.18 | 0.60 |
| MY 2010 | 0.18 | 0.088 | 0.067 | 0.045 | 0.035 | 0.028 | 0.084 |
| MY 2020 | 0.076 | 0.038 | 0.029 | 0.019 | 0.014 | 0.010 | 0.036 |

Climate benefits per mile (Fig. 3A, one bar): $0.24.

Fig. 3B, diesel bus health impact per mile (USD):

| Diesel bus | Large central | Large fringe | Medium | Small | Micropolitan | Non-core | U.S. avg |
|---|---|---|---|---|---|---|---|
| Fleet in 2017 | 0.56 | 0.29 | 0.27 | 0.18 | 0.14 | 0.12 | 0.29 |
| MY 2005 | 1.34 | 0.64 | 0.46 | 0.31 | 0.24 | 0.20 | 0.61 |
| MY 2010 | 0.19 | 0.10 | 0.079 | 0.058 | 0.047 | 0.040 | 0.097 |
| MY 2020 | 0.089 | 0.050 | 0.041 | 0.031 | 0.026 | 0.023 | 0.048 |

Electric school bus health impact per mile (Fig. 3B): $0.013. Text p.3: "Each mile driven by a MY 2005 diesel bus in large central metropolitan areas that is replaced with an electric mile results in a health benefit of $1.32 (Fig. 3), because MY 2005 diesel buses cause $1.34 in health impacts per mile driven whereas electric buses cause just $0.013."

### 1e. Per mile, sensitivity case "carbonaceous particles 5 times more toxic by mass" (Fig. 4, p.6) (J)

Fig. 4A, health benefit per mile (USD): climate benefit per mile $0.24; electric bus impact $0.013 (Fig. 4B).

| Replaced diesel bus | Large central | Large fringe | Medium | Small | Micropolitan | Non-core | U.S. avg |
|---|---|---|---|---|---|---|---|
| Fleet in 2017 | 1.73 | 0.75 | 0.60 | 0.34 | 0.23 | 0.17 | 0.75 |
| MY 2005 | 4.52 | 1.90 | 1.17 | 0.66 | 0.43 | 0.34 | 1.81 |
| MY 2010 | 0.44 | 0.19 | 0.13 | 0.075 | 0.052 | 0.040 | 0.18 |
| MY 2020 | 0.14 | 0.065 | 0.044 | 0.027 | 0.018 | 0.013 | 0.062 |

Fig. 4B, diesel bus health impact per mile (USD):

| Diesel bus | Large central | Large fringe | Medium | Small | Micropolitan | Non-core | U.S. avg |
|---|---|---|---|---|---|---|---|
| Fleet in 2017 | 1.74 | 0.76 | 0.61 | 0.36 | 0.24 | 0.19 | 0.76 |
| MY 2005 | 4.53 | 1.91 | 1.18 | 0.68 | 0.45 | 0.35 | 1.82 |
| MY 2010 | 0.45 | 0.20 | 0.14 | 0.088 | 0.064 | 0.053 | 0.20 |
| MY 2020 | 0.16 | 0.078 | 0.057 | 0.039 | 0.031 | 0.026 | 0.074 |

Note (not interpretation, a fact to avoid error): the paper's text says per-mile values reflect "the value per each mile driven at present time" and per-vehicle values use the lifetime assumption in section 2; the figure-to-figure link between per-mile and per-bus values is not given in the main text. The replication code (CODE) defines `School.Bus.LT.Miles` with a 3% discount factor on future miles (lines 87 to 91, quoted in section 2); the main article does not print that number.

## 2. Parameters used by the paper (all J unless marked)

| Parameter | Value | Page and verbatim quote |
|---|---|---|
| Miles and period per bus | 190,134 miles over 13.5 y; emissions uniform along the period | p.2: "We report per-mile results, reflecting the value per each mile driven at present time, as well as per-vehicle results, which assume school buses are driven a total of 190,134 miles over the next 13.5 y (30) and that emissions are uniformly distributed along the 13.5-y period, calculating the present value of impacts that occur in the future." Ref. 30 = Levinson et al., WRI TCO parameters. CODE lines 86 to 91: `Year.VMT <- 14084`; `Total.VMT <- 14084*13.5`; `aux.pv.mi <- (1/-0.03)*(exp(-0.03*13.5)-exp(0))`; `School.Bus.LT.Miles <- aux.pv.mi*(Total.VMT/13.5)` |
| Dollar year and income level | 2022 USD and income levels | p.9: "We report all monetized values in 2022 USD and income levels." |
| Social cost of CO2 | EPA estimates, 2% near-term discount rate; $228.10 (2022 USD) per metric ton for emissions in 2023 rising to $281.77 (2022 USD) (undiscounted) for emissions in 2036 | p.10: "We estimate the economic value of CO2 emissions applying EPA's estimates for the social cost of CO2 that use a near-term discount rate of 2% (97, 98). EPA's estimates increase over time, from $228.10 (2022 USD) per metric ton for emissions occurring in 2023 to $281.77 (2022 USD) (undiscounted) for emissions occurring in 2036. We apply these values to emissions occurring during the electric and diesel bus lifetimes. Consistent with EPA's recommendations, we discount the value of future emissions by 2% per year (97)." Also p.8: "We use EPA (97, 98) estimates of $228 per metric ton in 2023 (2022 USD)". Refs. 97, 98 are the EPA report and the EPA SC-GHG application workbook (2024). |
| Discount rate, health | 3% per year (all health economic benefits) | p.9: "we discount all health economic benefits applying the commonly used discount rate of 3% per year (111), consistent with the rate used to discount replacement costs." |
| Discount rate, climate | 2% per year | p.10 quote above. Benefits are discounted: yes, health at 3% and climate at 2% (per the quotes). |
| Cessation lag (mortality) | EPA preferred: 30% in year 1, 50% uniformly in years 2 to 5, 20% uniformly in years 6 to 20 | p.9: "This structure assumes that 30% of the benefits occur in the first year, 50% occur uniformly between years 2 and 5, and the remaining 20% occur uniformly between years 6 and 20." |
| Value of a statistical life | $12.4 million per attributable death (2022 dollars and income levels), from HHS $9.3M (2014) | p.9: "We start with the U.S. Department of Health and Human Services recommended VSL of $9.3M in 2014 (88, 89), adjusting for real income growth using median usual weekly earnings (108) and an income elasticity of 1.0, and adjusting for inflation using the U.S. GDP deflator (109). This results in a VSL of $12.4 million per attributable death (2022 dollars and income levels)." p.8: "that guidance recommends sensitivity analysis within roughly +/-50% of the mean" |
| Value per statistical case, childhood asthma onset | $610,000 (2022 USD) | p.9: "We estimate the economic value of attributable new childhood asthma cases using a VSC of $610,000 (2022 USD)" |
| Concentration-response | adults: GEMM; children asthma onset: 4.4% per 1 ug/m3 PM2.5 (Tetreault et al.); applied "to all children under 17 y old" | p.9 |
| Grid factor, electric bus CO2 | 492 lb of CO2 per MWh, EIA reference-case projection averaged over 13.5 y, 2023 to 2036; 381 g CO2 per mile | p.10: "reference-case projections by the U.S. EIA yield an average of 492 lb. of CO2 per MWh for the 13.5-y period between 2023 and 2036 (51, 118). This results in 381 grams of CO2 per mile, assuming a consumption of 1.54 kWh per mile (13, 30), 4.8% grid losses (115) and 10% charging losses (116)." |
| Diesel bus CO2 | 7.36 mpg fleet average; 1,383 g CO2 per mile; 10,180 g CO2 per gallon | p.10 |
| Battery | 59.5 kg CO2-eq per kWh; 9.9 t CO2 for a 166 kWh battery, allocated to first year (52 g CO2-eq per mile if spread over lifetime) | p.10 |
| Electric bus health impacts | U.S. grid average PM2.5 mortality per mass emitted in 2018, applied to EIA projected NOx and SO2 for 2023 to 2036; power plant primary PM2.5 not included | p.10; p.8: "We do not include primary PM2.5 emissions from power plants" |
| Diesel emission factors | fleet in 2017: county-level NEI 2017 school-bus factors (tire and brake wear removed); MY 2005, 2010, 2020: U.S. average lifetime factors from GREET applied in all locations | p.9: "For MYs 2005, 2010, and 2020, we use U.S. average lifetime average emission factors per mile from the GREET model (12), which we apply to diesel buses driving in all locations (SI Appendix, Table S1)." |
| Miles share by area (NEI 2017) | "46% of the school bus vehicle miles traveled occurred in large metropolitan areas (20% in large central counties)" | p.3 |

## 3. County classes: names, thresholds, file

Paper text (J):
- p.3, Fig. 1 caption: "Locations are classified using NCHS's Urban-Rural classifications (43)." Same sentence in Fig. 3 and Fig. 4 captions.
- p.3: "When we aggregate counties by degree of urbanization using the National Center for Health Statistics classification (43), health benefits of replacing the average bus in each area's fleet in 2017 vary from $85,800 in large central metropolitan counties to $16,800 in noncore ("rural") counties, which are the most rural counties, located outside metropolitan or micropolitan areas. Electrification of school buses in large metropolitan areas, which we define as those with population larger than 1 million, represented by central and large fringe metro counties, leads to health benefits of $62,200 per bus."
- p.2: "We estimate per-mile health benefits of replacing diesel school buses with electric school buses in each of the 3,108 counties in the contiguous United States".
- The paper's main text does not list the other population thresholds. Reference 43 (p.11): "U.S. Centers for Disease Control and Prevention, NCHS urban-rural classification scheme for Counties [dataset] (Centers for Disease Control and Prevention: National Center for Health Statistics). https://www.cdc.gov/nchs/data_access/urban_rural.htm. Accessed 15 June 2023."
- Which file: the paper does not name the vintage. The authors' deposit ReadMe (CODE) says: "U.S. Centers for Disease Control and Prevention, NCHS Urban-Rural Classification Scheme for Counties. ... The data file used can downloaded at: https://www.cdc.gov/nchs/data/data_acces_files/NCHSURCodes2013.xlsx. This file was downloaded on 04/20/24, opened in Excel and saved as .csv." The code reads column "2013 code" (`Urb <- subset(NCHS.Urb, select=c("FIPS.code","X2013.code"))`), codes 1 to 6, with "Large metro (central + fringe)" = codes 1 and 2 (`Urb.cou <- which(Urb$NCHS.Urb %in% c(1,2))`). Class names in code: "Large Central Metro","Large Fringe Metro","Medium Metro","Small Metro","Micropolitan","Non-core ('Rural')". Aggregation to class is VMT-weighted (`sum(aux.DSB.Mi[,j]*aux.VMT)/sum(aux.VMT)`), lines 317 to 335.

NCHS definitions (P), https://www.cdc.gov/nchs/data-analysis-tools/urban-rural.html, read 2026-12-05 (page updated 2026-09-30; it presents the 2023 scheme and says "For the 2023 scheme, NCHS used the same classification rules to assign counties to the six urban-rural categories as the 2013 and 2006 schemes."):
"Metropolitan counties 1. Large central metro counties in metropolitan areas of 1 million population or more that Contain the entire population of the largest principal city of the metropolitan area, or Are entirely contained in the largest principal city of the metropolitan area, or Contain at least 250,000 residents of any principal city in the metropolitan area 2. Large fringe metro counties in metropolitan areas of 1 million or more population that do not qualify as large central 3. Medium metro counties in metropolitan areas of 250,000 to 999,999 population 4. Small metro counties in metropolitan areas of 50,000 to 249,999 population Nonmetropolitan counties 5. Micropolitan counties in micropolitan statistical areas 6. Noncore counties that did not qualify as micropolitan".
The 2023 page counts: all 3,144; large central 67; large fringe 368; medium 395; small 356; micropolitan 658; noncore 1,300.

## 4. Pollutants, exposed population, limitations (J)

- Pollutants and exposure (p.2): "We estimate per-mile health benefits of replacing diesel school buses with electric school buses in each of the 3,108 counties in the contiguous United States, covering diesel school bus emissions of primary PM2.5, NOx, NH3, SO2, and VOCs, and power plant emissions of SO2 and NOx."
- Health outcomes (p.2): "We account for health benefits from reduced chronic exposure to ambient PM2.5, including its effects on mortality among adults and on new asthma cases among children aged 0 to 17 y."
- Abstract (p.1): "We assess the health benefits of electric school buses in the United States from reduced adult mortality and childhood asthma onset risks due to exposure to ambient fine particulate matter (PM2.5)." Also "Electric school buses driven in rural areas achieve small health benefits from reduced exposure to ambient PM2.5. Further research assessing benefits of reduced exposure to in-cabin air pollution among children riding buses would be valuable".
- Ambient population, not riders (p.7): "Although we assess total benefits for the entire population, the benefits of switching to electric school buses would likely be much higher in disadvantaged communities that are overburdened by pollution".
- Children riding the bus excluded (p.7): "An important limitation of our study is that we do not assess how electric buses might reduce children's exposure to in-cabin air pollution while riding buses. A better understanding of this additional health benefit is particularly important for policy decisions surrounding electric bus deployment in rural areas, where health benefits attributable to lower ambient PM2.5 exposure are small and insufficient to make electric buses cost-beneficial."
- p.4: "Our results capture only health benefits associated with reduced ambient PM2.5, but these benefits are large enough to suggest that replacing many old diesel buses driven in densely populated areas is cost-beneficial."
- Exposure geography (p.3): "85% of the health impacts of MY 2005 diesel buses driven in large metropolitan areas accrue to the population living in the same metropolitan area, although this varies between 56% and 97%". Method (p.9): "assumes that the within-county spatial distribution of school bus emissions follows that of population".
- Other stated limitations: life cycle (p.7) "Another important limitation is that we do not consider the impacts of emissions along the bus life cycle other than GHG emissions associated with the electric bus battery (69)."; grid (p.7) "A limitation of our future estimates is that we do not capture changes in demographics, in the spatial distribution of grid emissions, or other factors that may affect the impacts per mass emitted in the future" and "we use an average grid mix that likely overestimates electric bus impacts, since their charging could be managed"; toxicity (p.8) "these studies treat all ambient PM2.5 as equally toxic by mass"; uncertainty (p.7, 8): "Mortality risk reductions represent over 90% of our monetized impacts"; SCC uncertainty (p.8). Model resolution (p.7): disparities "occur on a much finer geographic scale than our model is able to capture".

## 5. Statements on costs and benefit-cost comparison (J)

- p.2: "At a cost of $300,000 to $400,000 per electric bus (30, 31), $5 billion can replace only around 15,000 buses".
- p.2: "a recent analysis including vehicle, fuel, maintenance, and insurance and fee costs suggests that, on average, the total cost of ownership is about $156,000 higher for electric buses in the absence of any subsidies, relative to purchasing a new diesel bus (30, 32). However, costs vary by school bus type and size, by the capacity of the battery required to drive the routes, the type of charging station and charging behavior, and fuel/electricity costs".
- p.4: "An electric school bus costs $156,000 more, on average, than a new diesel school bus in terms of lifetime costs, after accounting for fuel and maintenance savings of electric buses (32); supplementary materials SI Appendix suggest that this present value is in 2022 dollars (30), calculated using a 3% discount rate (48)."
- p.4: "Therefore, electric school buses would be beneficial if health and climate benefits—which are externalities not accounted for in these costs—are larger than this cost differential of $156,000 per bus. As we estimate average climate benefits of $40,400 per electric bus, they would require about $115,000 in additional health benefits to be cost-beneficial, which is more than the overall average estimate per bus but less than the estimate for urban areas."
- p.4: "However, due to potentially large variability in school bus costs ... and health benefits, our results should be combined with additional data specific to each school district on cost factors and fleet characteristics to assess where school bus adoption is cost-beneficial and which areas derive the most benefits."
- p.1 abstract: "Replacing old, MY 2005 diesel buses in large cities yields $207,200/bus in health benefits and is likely cost-beneficial". Significance: "These benefits likely exceed replacement costs."
- p.8: "even if climate benefits were twice as large, they would still account for only about half of the average $156,000 cost differential".
- p.4: "Replacing MY 2005 with MY 2020 diesel buses achieves 90% of the health benefits of replacing the same MY 2005 diesel buses with electric buses."
- Not read: any cost table in the SI.

## 6. EPA, Report on the Social Cost of Greenhouse Gases: Estimates Incorporating Recent Scientific Advances (final, Nov 2023) (P)

PDF (176 pages), https://www.epa.gov/system/files/documents/2023-12/epa_scghg_2023_report_final.pdf. Dollar year: **2020 dollars**. The three discount rates are **near-term Ramsey rates of 2.5%, 2.0% and 1.5%** (this report does not use 3% or 5%).

Table ES.1 (printed page 4, PDF page 10) title: "Estimates of the Social Cost of Greenhouse Gases (SC-GHG), 2020-2080 (2020 dollars)"; column header "SC-CO2 (2020 dollars per metric ton of CO2)"; footnote: "Values of SC-CO2, SC-CH4, and SC-N2O are rounded to two significant figures. The annual unrounded estimates are available in Appendix A.5". Table rows (SC-CO2, near-term rate 2.5% | 2.0% | 1.5%):
- 2020: 120 | 190 | 340
- 2030: 140 | 230 | 380
(ES.1 has rows for 2020, 2030, 2040, ... 2080 only; there is no 2025 row.)

Table A.5.1 "Unrounded SC-CO2, SC-CH4, and SC-N2O Values, 2020-2080" (printed page 154, PDF page 160), SC-CO2 in 2020 dollars per metric ton of CO2, near-term rate 2.5% | 2.0% | 1.5%:
- 2020: 117 | 193 | 337
- 2025: 130 | 212 | 360
- 2030: 144 | 230 | 384
- (also 2023: 125 | 204 | 351)

Averaging statement (printed text, section 4.1): "Table 4.1.1 presents the resulting SC-GHG estimates for each emissions year, gas, and near-term target discount rate after averaging across three damage module specifications." Table 3.1.1 (p.78) gives the same SC-CO2 by damage module (DSCIM, GIVE, Meta-analysis), e.g. 2020 at 2.0%: 190, 190, 200.

Comparison fact only (no reconciling): Choma et al. use a 2.0% rate and quote $228.10 per metric ton for 2023 in 2022 USD (section 2); the EPA report's unrounded 2023 value at 2.0% is 204 in 2020 dollars. The paper converts to 2022 USD and cites the EPA SC-GHG application workbook (2024), which I did not read.

## 7. Items not verified or blocked

1. SI Appendix and Datasets S1 to S6: blocked (PMC reCAPTCHA browser check; PNAS HTTP 403; PubMed verification page). Not read. All SI-dependent per-bus values by model year and class are therefore missing (section 1c).
2. Per-bus climate benefit for MY 2005, 2010, 2020 buses: not read.
3. The paper does not state per-class totals (health plus climate) in the main text; none were added.
4. The SCC values in the paper are 2022 USD for 2023 to 2036; the SI section 1.3 listing of annual values was not read.
5. No SEARCH-only values are used above.
6. Not confirmed from the paper itself: that the 3% discounting of lifetime miles is in the printed method (it is in the authors' code, class CODE, and the printed text says "calculating the present value of impacts that occur in the future").
