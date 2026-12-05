# France sanitation-portal yearly exports 2016-2024: outcome-blind inventory (R61)

Written 2026-12-05 by `scripts/revival/r61_france_export_inventory.py` (full numbers in `results/revival/r61_france_export_inventory.json`). Counts and field descriptions only. No river water-quality file was opened. Labels: FILE = computed from the nine supplied exports; NOT VERIFIED = not checked against the portal; "assumption" = analyst reading. No recommendation is made.

Files: `/home/user/zdata/wastewater/fr_portal_exports/raw/` (nine pipe-delimited, quoted, UTF-8 files; read with the csv module under `python3 -I`; nothing executed). One row = one plant (STEU); plant key = column 28 "Code du STEU" (first row kept when a code repeats). Size filter "2,000 PE and more" = the agglomeration size band ("Tranche obligation") is 2,000-10,000, 10,000-100,000 or 100,000+ in the EARLIER year of a pair; the same tables using plant nominal capacity (col 45) >= 2,000 are in the JSON (`ge2000_capacity`).

| year | rows | columns | unique plant codes | repeated-code rows | in both this and the next year |
|---|---|---|---|---|---|
| 2016 | 21,474 | 111 | 21,474 | 0 | 21,191 |
| 2017 | 21,702 | 111 | 21,702 | 0 | 21,435 |
| 2018 | 22,008 | 111 | 22,008 | 0 | 16,123 |
| 2019 | 16,655 | 111 | 16,654 | 1 | 16,479 |
| 2020 | 22,340 | 111 | 22,340 | 0 | 22,146 |
| 2021 | 22,622 | 111 | 22,622 | 0 | 22,454 |
| 2022 | 22,727 | 111 | 22,727 | 0 | 22,532 |
| 2023 | 22,842 | 169 | 22,842 | 0 | 22,627 |
| 2024 | 23,024 | 169 | 23,024 | 0 |  |

2018->2020 (skipping 2019): 21,110 plants in both.

## 1. Columns

Layouts: 111 columns (2016-2022) and 169 columns (2023-2024). Positions 0-110 are the same fields in all nine files; 2023-24 rename some of them (listed below) and add positions 111-168. English readings are the analyst's translation of the French header (NOT VERIFIED against the portal). `type`/`unit` come from the portal data dictionary (`fr_sandre_bulk/portal/dico.txt`, 2024 vintage, FILE). The dictionary gives no code list and no ordering of the treatment-level values.

Headers differing between the layouts at the same position (12): 19, 20, 21, 22, 27, 47, 63, 70, 71, 72, 73, 74.

### identifiers/administrative

| idx | header (111-layout, 2016 file; 169-layout header in brackets if different) | English reading | dictionary type / unit | layouts |
|---|---|---|---|---|
| 0 | "Libellé du bassin" | river basin label | string / Sans unité | both |
| 1 | Code du Bassin | basin code | string / Sans unité | both |
| 2 | Nom de la région | region name | string / Sans unité | both |
| 3 | Numéro département | department number | string / Sans unité | both |
| 4 | Direction du service gestionnaire | managing service directorate | string / Sans unité | both |
| 5 | Service gestionnaire de l'agglo | managing service of the agglomeration | string / Sans unité | both |
| 6 | Code SANDRE de l'agglomération | SANDRE code of the agglomeration | string / Sans unité | both |
| 7 | Nom de l'agglomération | agglomeration name | string / Sans unité | both |
| 8 | Nom de la commune principale | main commune name | string / Sans unité | both |
| 9 | Code INSEE commune principale | INSEE code of main commune | string / Sans unité | both |
| 10 | Etat de agglomération en 2016  [169: Etat de agglomération en 2024] | agglomeration status in the file year | string / Sans unité | both |
| 12 | Nombre de communes | number of communes | string / Sans unité | both |
| 13 | Nombre de STEU | number of plants (STEU) | integer / Sans unité | both |
| 14 | Nombre de STEU en service | number of plants in service | string / Sans unité | both |
| 28 | Code du STEU | plant code (STEU) | string / Sans unité | both |
| 29 | Nom du STEU | plant name | string / Sans unité | both |
| 30 | Nature du STEU | plant nature (urban, private, mixed...) | string / Sans unité | both |
| 31 | Code SANDRE nature STEU | SANDRE plant-nature code | string / Sans unité | both |
| 32 | Etat du STEU en 2016  [169: Etat du STEU en 2024] | plant status in the file year | string / Sans unité | both |
| 35 | Maître ouvrage | owner (contracting authority) | string / Sans unité | both |
| 36 | Exploitant | operator | string / Sans unité | both |
| 106 | Code SANDRE du système de collecte | SANDRE code of collection system | string / Sans unité | both |
| 107 | Nom du système de collecte | collection system name | string / Sans unité | both |

### location

| idx | header (111-layout, 2016 file; 169-layout header in brackets if different) | English reading | dictionary type / unit | layouts |
|---|---|---|---|---|
| 37 | Commune implantation | commune of location | string / Sans unité | both |
| 38 | Code INSEE commune implantation | INSEE code of commune of location | string / Sans unité | both |
| 39 | Coordonnée X du STEU | plant X coordinate (in the stated projection) | number / m | both |
| 40 | Coordonnée Y du STEU | plant Y coordinate | number / m | both |
| 41 | Système de projection | projection system of the plant X/Y | string / Sans unité | both |
| 42 | Code SANDRE système de projection | SANDRE code of projection system | string / Sans unité | both |
| 43 | Latitude du STEU (WGS84) | plant latitude (WGS84) | number / degré décimal | both |
| 44 | Longitude du STEU (WGS84) | plant longitude (WGS84) | number / degré décimal | both |
| 92 | Nom du milieu de rejet | name of receiving environment (water body receiving the discharge) | string / Sans unité | both |
| 93 | Type du milieu du rejet | type of receiving environment | string / Sans unité | both |
| 94 | Nom du bassin versant | name of river catchment | string / Sans unité | both |
| 95 | Coordonnée X du rejet | discharge-point X coordinate | number / m | both |
| 96 | Coordonnée Y du rejet | discharge-point Y coordinate | number / m | both |
| 97 | Latitude du rejet (WGS84) | discharge-point latitude (WGS84) | number / degré décimal | both |
| 98 | Longitude du rejet (WGS84) | discharge-point longitude (WGS84) | number / degré décimal | both |
| 99 | Rejet à plus de 1500m altitude | discharge above 1500 m altitude | string / Sans unité | both |
| 100 | Nom ZS | sensitive zone name | string / Sans unité | both |
| 101 | Code ZS | sensitive zone code | string / Sans unité | both |
| 102 | Sensibilité azote | nitrogen sensitivity (yes/no) | string / Sans unité | both |
| 104 | Sensibilité phosphore | phosphorus sensitivity (yes/no) | string / Sans unité | both |
| 108 | Code de masse eau | water-body code (WFD) | string / Sans unité | both |
| 109 | Nom de la masse eau | water-body name | string / Sans unité | both |
| 110 | Commune raccordée | connected commune | string / Sans unité | both |

### size

| idx | header (111-layout, 2016 file; 169-layout header in brackets if different) | English reading | dictionary type / unit | layouts |
|---|---|---|---|---|
| 15 | Taille agglomération (EH) | agglomeration size (PE/EH) | integer / EH | both |
| 16 | Tranche obligation | size band ("tranche obligation") of the agglomeration | string / Sans unité | both |
| 17 | Maximum de la somme des pollutions entrantes (EH) | maximum of summed incoming pollution (PE) | integer / EH | both |
| 18 | Somme des capacités nominales (EH) | sum of nominal capacities (PE) | integer / EH | both |
| 45 | Capacité nominale en EH | nominal capacity (PE/EH) | integer / EH | both |
| 46 | Capacité nominale en Kg de DBO5 | nominal capacity (kg BOD5/day) | number / kg DBO5 | both |
| 47 | Débit de référence en m3/j  [169: Percentile95 calculé en m3/j] | reference flow m3/d (2016-17) / computed 95th-percentile flow m3/d (2018+) | number / m³/j | both |
| 48 | Charge maximale entrante (EH) | maximum incoming load (PE) | integer / EH | both |
| 49 | Débit entrant en m3/j | incoming flow (m3/d) | number / m³/j | both |
| 111 | Percentile95 calculé en m3/j | 95th-percentile flow m3/d (repeat of col 47) | number / m³/j | 169 only |
| 112 | Nombre d’année MAX d’évaluation du percentile95 | maximum number of years used for the percentile | integer / année(s) | 169 only |

### treatment

| idx | header (111-layout, 2016 file; 169-layout header in brackets if different) | English reading | dictionary type / unit | layouts |
|---|---|---|---|---|
| 50 | Filière eau principale | main water treatment line (filiere eau) | string / Sans unité | both |
| 51 | Filière boues principale | main sludge line | string / Sans unité | both |
| 54 | Niveau traitement requis ERU : biologique | required UWWTD level: biological | string / Sans unité | both |
| 57 | Niveau traitement requis ERU : azote | required UWWTD level: nitrogen | string / Sans unité | both |
| 60 | Niveau traitement requis ERU : phosphore | required UWWTD level: phosphorus | string / Sans unité | both |
| 64 | Niveau traitement existant : biologique | existing treatment level: biological | string / Sans unité | both |
| 65 | Niveau traitement existant : azote | existing treatment level: nitrogen | string / Sans unité | both |
| 66 | Niveau traitement existant : phosphore | existing treatment level: phosphorus | string / Sans unité | both |
| 67 | Niveau traitement existant : désinfection | existing treatment level: disinfection | string / Sans unité | both |
| 68 | Existence manuel autosurveillance STEU | self-monitoring manual exists | string / Sans unité | both |
| 69 | Validation manuel autosurveillance STEU | self-monitoring manual validated | string / Sans unité | both |

### dates

| idx | header (111-layout, 2016 file; 169-layout header in brackets if different) | English reading | dictionary type / unit | layouts |
|---|---|---|---|---|
| 11 | Année de création | year of creation of the agglomeration | integer / Sans unité | both |
| 23 | Date de mise à jour agglo | agglomeration last update date | date / date | both |
| 33 | Date de mise en service du STEU | commissioning date of the plant | date / date | both |
| 34 | Date de mise hors serv du STEU | decommissioning (closure) date of the plant | date / date | both |
| 53 | Date de autorisation ou récépissé | date of authorisation or receipt | date / date | both |
| 91 | Date dernière modification STEU | date of last plant modification (record) | date / date | both |

### deadlines/zone and conformity dates

| idx | header (111-layout, 2016 file; 169-layout header in brackets if different) | English reading | dictionary type / unit | layouts |
|---|---|---|---|---|
| 27 | Date mise en conformité collecte temps sec  [169: Date mise en conformité collecte] | date collection brought into conformity | date / date | both |
| 55 | Date échéance du traitement requis ERU : biologique | deadline for required treatment: biological | date / date | both |
| 56 | Date de mise en conformité du traitement requis ERU : biologique | date of conformity with required treatment: biological | date / date | both |
| 58 | Date échéance du traitement requis ERU : azote | deadline for required treatment: nitrogen | date / date | both |
| 59 | Date de mise en conformité du traitement requis ERU : azote | date of conformity with required treatment: nitrogen | date / date | both |
| 61 | Date échéance du traitement requis ERU : phosphore | deadline for required treatment: phosphorus | date / date | both |
| 62 | Date de mise en conformité du traitement requis ERU : phosphore | date of conformity with required treatment: phosphorus | date / date | both |
| 103 | Date arrêté ZS azote | date of nitrogen sensitive-zone order | date / date | both |
| 105 | Date arrêté ZS phosphore | date of phosphorus sensitive-zone order | date / date | both |
| 149 | Date de validation du critère conformité temps de pluie | date the rain-time criterion was validated | date / date | 169 only |

### compliance

| idx | header (111-layout, 2016 file; 169-layout header in brackets if different) | English reading | dictionary type / unit | layouts |
|---|---|---|---|---|
| 19 | Conformité equipement agglo  [169: Conformité  agglo equipement réglementaire] | agglomeration equipment conformity (2023+: regulatory) | string / Sans unité | both |
| 20 | Conformité perf agglo  [169: Conformité agglo perf réglementaire] | agglomeration performance conformity (2023+: regulatory) | string / Sans unité | both |
| 21 | Conformité collecte agglo temps sec  [169: Conformité collecte réglementaire agglo] | agglomeration collection conformity (<=2022: dry-weather collection) | string / Sans unité | both |
| 22 | Conformité agglo globale  [169: Conformité agglo globale réglementaire] | agglomeration overall conformity | string / Sans unité | both |
| 63 | Conformité ERU équipement STEU  [169: Conformité réglementaire équipement STEU] | plant equipment conformity (UWWTD; 2023+: regulatory) | string / Sans unité | both |
| 70 | Conformité ERU STEU perf DBO  [169: Conformité réglementaire STEU perf DBO] | plant performance conformity: BOD5 | string / Sans unité | both |
| 71 | Conformité ERU STEU perf DCO  [169: Conformité réglementaire STEU perf DCO] | plant performance conformity: COD | string / Sans unité | both |
| 72 | Conformité ERU STEU perf NGL  [169: Conformité réglementaire STEU perf NGL] | plant performance conformity: total nitrogen (NGL) | string / Sans unité | both |
| 73 | Conformité ERU STEU perf PT  [169: Conformité réglementaire STEU perf PT] | plant performance conformity: total phosphorus (PT) | string / Sans unité | both |
| 74 | Conformité globale ERU performances  [169: Conformité globale STEU réglementaire performances] | plant overall performance conformity | string / Sans unité | both |
| 75 | Cause de non conformité | cause of non-conformity | string / Sans unité | both |
| 147 | Conformité réglementaire rejet approprié au milieu recepteur | regulatory conformity: discharge appropriate to receiving environment | string / Sans unité | 169 only |
| 148 | Critére temps pluie validé volume, flux ou nombre de jour de déversement (V,F,N) | rain-time criterion retained (V volume, F flux, N days) | string / Sans unité | 169 only |
| 150 | Conformité réglementaire temps pluie (TP) de la ZGC et non du SCL | rain-time conformity of the collection-zone (ZGC, not SCL) | string / Sans unité | 169 only |
| 151 | Conformité réglementaire temps pluie TP de la ZGC et non du SCL | rain-time conformity of the collection-zone (same label, near-duplicate) | string / Sans unité | 169 only |
| 152 | Conformité réglementaire temps pluie (TP) du SCL | rain-time conformity of the collection system (SCL) | string / Sans unité | 169 only |
| 153 | Conformité réglementaire STEU autres paramètres | conformity on other parameters (coded text) | string / Sans unité | 169 only |
| 154 | Nombre de TP ≥ 120 Kg de DBO5 | number of rain-time overflows >= 120 kg BOD5 | integer / kg DBO5 | 169 only |
| 155 | Nombre de TP < 120  Kg de DBO5 | number of rain-time overflows < 120 kg BOD5 | integer / kg DBO5 | 169 only |
| 156 | Conformité agglo equipement réglementaire | agglomeration regulatory equipment conformity (repeat) | string / Sans unité | 169 only |
| 157 | Conformité en performance agglo réglementaire | agglomeration regulatory performance conformity (repeat) | string / Sans unité | 169 only |
| 158 | Conformité collecte agglo réglementaire | agglomeration regulatory collection conformity (repeat) | string / Sans unité | 169 only |
| 159 | Conformité globale agglo réglementaire | agglomeration regulatory overall conformity (repeat) | string / Sans unité | 169 only |

### measured performance / flows / volumes

| idx | header (111-layout, 2016 file; 169-layout header in brackets if different) | English reading | dictionary type / unit | layouts |
|---|---|---|---|---|
| 113 | Flux moyen annuel DBO5 (kg de DBO5) | mean annual BOD5 flux (kg BOD5) | number / kg DBO5 | 169 only |
| 114 | % volume déversé (m³) sur 5 ans | % volume discharged over 5 years | number / m³ | 169 only |
| 115 | Conf. volume déversé (m³) sur 5 ans | conformity of volume discharged over 5 years | number / m³ | 169 only |
| 116 | % flux déversé (kg de DBO5) sur 5 ans | % BOD5 flux discharged over 5 years | number / kg DBO5 | 169 only |
| 117 | Conf. flux déversé (kg de DBO5) sur 5 ans | conformity of BOD5 flux discharged over 5 years | string / kg DBO5 | 169 only |
| 118 | Nb de DO avec un déversement ≥ 20 j/an | number of overflows with a discharge >= 20 days/yr | integer / Sans unité | 169 only |
| 119 | Conf. DO avec un déversement ≥ 20 j/an | conformity of overflows >= 20 days/yr | string / Sans unité | 169 only |
| 120 | Nombre d’année de mesure | number of years of measurement | integer / année(s) | 169 only |
| 121 | Volume déversé temps pluie séparatif (m³) | volume discharged in rain, separate system (header says m3; values are Oui/Non) | number / m³ | 169 only |
| 122 | temps de déversement pluie séparatif | discharge time in rain, separate system (values Oui/Non) | string / Sans unité | 169 only |
| 123 | Volume moyen annuel des eaux usées traitées (m³) | mean annual volume of treated wastewater (m3) | number / m³ | 169 only |
| 160 | % volume déversé (m³) sur 5 ans | repeat of col 114 | number / m³ | 169 only |
| 161 | Conf. volume déversé (m³) sur 5 ans | repeat of col 115 | number / m³ | 169 only |
| 162 | % flux déversé (kg de DBO5) sur 5 ans | repeat of col 116 | number / kg DBO5 | 169 only |
| 163 | Conf. flux déversé (kg de DBO5) sur 5 ans | repeat of col 117 | string / kg DBO5 | 169 only |
| 164 | Nb de DO avec un déversement ≥ 20 j/an | repeat of col 118 | integer / Sans unité | 169 only |
| 165 | Conf. DO avec un déversement ≥ 20 j/an | repeat of col 119 | string / Sans unité | 169 only |
| 166 | Nombre d’année de mesure | repeat of col 120 | integer / année(s) | 169 only |
| 167 | Volume déversé temps pluie séparatif (oui/non) | rain-time volume discharged, separate system (yes/no) | number / Sans unité | 169 only |
| 168 | temps de déversement pluie séparatif | rain-time discharge time, separate system (yes/no) | string / Sans unité | 169 only |

### reuse of treated water

| idx | header (111-layout, 2016 file; 169-layout header in brackets if different) | English reading | dictionary type / unit | layouts |
|---|---|---|---|---|
| 124 | Volume de réutilisation des eaux usées traitées au A8 (m³) | reuse volume at A8 (m3) | number / m³ | 169 only |
| 125 | Volume de réutilisation des eaux usées traitées par usage AGGRI (m³) | reuse volume, agriculture (m3) | number / m³ | 169 only |
| 126 | Volume de réutilisation des eaux usées traitées par usage ARRO (m³) | reuse volume, watering (m3) | number / m³ | 169 only |
| 127 | Volume de réutilisation des eaux usées traitées par usage GOLF (m³) | reuse volume, golf (m3) | number / m³ | 169 only |
| 128 | Volume de réutilisation des eaux usées traitées par usage INDU (m³) | reuse volume, industry (m3) | number / m³ | 169 only |
| 129 | Volume de réutilisation des eaux usées traitées par usage NAT (m³) | reuse volume, nature (m3) | number / m³ | 169 only |
| 130 | Volume de réutilisation des eaux usées traitées par usage AUTR (m³) | reuse volume, other (m3) | number / m³ | 169 only |
| 131 | % de réutilisation des eaux usées traitées par usage aggri | % reuse, agriculture | number / % | 169 only |
| 132 | % de réutilisation des eaux usées traitées par usage arro | % reuse, watering | number / % | 169 only |
| 133 | % de réutilisation des eaux usées traitées par usage golf | % reuse, golf | number / % | 169 only |
| 134 | % de réutilisation des eaux usées traitées par usage indu | % reuse, industry | number / % | 169 only |
| 135 | % de réutilisation des eaux usées traitées par usage nat | % reuse, nature | number / % | 169 only |
| 136 | % de réutilisation des eaux usées traitées par usage autr | % reuse, other | number / % | 169 only |

### collection-system actors

| idx | header (111-layout, 2016 file; 169-layout header in brackets if different) | English reading | dictionary type / unit | layouts |
|---|---|---|---|---|
| 137 | maître d’ouvrage système de collecte | collection-system owner | string / Sans unité | 169 only |
| 138 | Adresse maitre d’ouvrage système de colecte | collection-system owner address | string / Sans unité | 169 only |
| 139 | Code postal maître d’ouvrage système de collecte | collection-system owner postcode | string / Sans unité | 169 only |
| 140 | Ville maître d’ouvrage système de collecte | collection-system owner city | string / Sans unité | 169 only |
| 141 | Pays maître d’ouvrage système de collecte | collection-system owner country | string / Sans unité | 169 only |
| 142 | Exploitant système de collecte | collection-system operator | string / Sans unité | 169 only |
| 143 | Adresse de l'exploitant | operator address | string / Sans unité | 169 only |
| 144 | CP de l'exploitant | operator postcode | string / Sans unité | 169 only |
| 145 | Ville de l'exploitant | operator city | string / Sans unité | 169 only |
| 146 | Pays de l'exploitant | operator country | string / Sans unité | 169 only |

### sludge and by-products

| idx | header (111-layout, 2016 file; 169-layout header in brackets if different) | English reading | dictionary type / unit | layouts |
|---|---|---|---|---|
| 76 | Prod boues sans réactif (tMS/an) | sludge produced without reagent (t DM/yr) | number / tMS/an | both |
| 77 | Durée stockage (mois) | sludge storage duration (months) | integer / mois | both |
| 78 | Quantité réactifs utilisés (t/an) | reagent quantity used (t/yr) | number / t/an | both |
| 79 | Existence plan épandage règlement | spreading plan exists | string / Sans unité | both |
| 80 | Quantité épandage agricole (tMS/an) | agricultural spreading (t DM/yr) | number / tMS/an | both |
| 81 | Quantité incinérée (tMS/an) | incinerated (t DM/yr) | number / tMS/an | both |
| 82 | Quantité Compostage «produit» (tMS/an) | composted as product (t DM/yr) | number / tMS/an | both |
| 83 | Quantité mise en décharge (tMS/an) | landfilled (t DM/yr) | number / tMS/an | both |
| 84 | Quantité en valorisation industrielle (tMS/an) | industrial recovery (t DM/yr) | number / tMS/an | both |
| 85 | Qté envoyée sur autre STEU (tMS/an) | sent to another plant (t DM/yr) | integer / tMS/an | both |
| 86 | Compostage «Déchet» | composting as waste | integer / Sans unité | both |
| 87 | Transit | transit | integer / Sans unité | both |
| 88 | Unité de traitement de sous-produits | by-product treatment unit | integer / Sans unité | both |
| 89 | Centre de séchage (hors STEU) | drying centre outside plant | integer / Sans unité | both |
| 90 | Unité de méthanisation | methanisation unit | integer / Sans unité | both |

### network (dry weather)

| idx | header (111-layout, 2016 file; 169-layout header in brackets if different) | English reading | dictionary type / unit | layouts |
|---|---|---|---|---|
| 24 | Type de réseau majoritaire | majority network type | string / Sans unité | both |
| 25 | Existence de rejets par temps sec | existence of dry-weather discharges | string / Sans unité | both |
| 26 | Pourcentage rejet direct temps sec | percentage of direct dry-weather discharge | number / % | both |

### administrative regime

| idx | header (111-layout, 2016 file; 169-layout header in brackets if different) | English reading | dictionary type / unit | layouts |
|---|---|---|---|---|
| 52 | Arrêté concerné régime administratif | administrative-regime order | string / Sans unité | both |

Place of the requested items:

* Plant coordinates: cols 39-40 (X, Y) in the projection named in col 41 (Lambert 93 for most rows; UTM overseas; in 2019-2024 col 41 also holds the words Estimées/Mesurées/Relevées/Inconnu), WGS84 lat/long cols 43-44. Discharge-point coordinates: cols 95-96 (X, Y) and 97-98 (WGS84). Receiving water: col 92 name, col 93 type, col 94 catchment, cols 108-109 water-body code and name.

* Sensitive zone: col 100 name, 101 code, 102 nitrogen sensitivity (Oui/Non), 103 date of nitrogen zone order, 104 phosphorus sensitivity, 105 date of phosphorus zone order. Required UWWTD levels: cols 54, 57, 60, each with a deadline (55, 58, 61) and a conformity date (56, 59, 62).

* Size: col 15 agglomeration size, col 16 size band, col 17 maximum incoming pollution of agglomeration, col 18 sum of nominal capacities, col 45 plant capacity (PE), col 46 (kg BOD5/d), col 48 maximum incoming load (PE).

* Treatment: col 50 main water line (25 labels), col 51 sludge line, existing levels cols 64 (biological), 65 (nitrogen), 66 (phosphorus), 67 (disinfection).

* Dates: col 33 commissioning, col 34 closure, col 53 authorisation, col 91 last plant modification (a record date), col 23 agglomeration update date. No "date of last works" field.

* Compliance: agglomeration cols 19 (equipment), 20 (performance), 21 (collection), 22 (global); plant cols 63 (equipment), 70-73 (BOD5, COD, NGL, PT) and 74 (overall performance). 169 layout: also 147, 150-153, 156-159 (agglomeration repeats), 115/117/119/161/163/165 (rain-time conformity). No field holds a first non-compliance date.

* Fields that exist only in the 169 layout: columns 111-168 (58 columns; marked "169 only" in the tables above): percentile-flow repeat (111-112), mean annual BOD5 flux (113), rain-time overflow indicators and conformity (114-123, 148-155, 160-168), treated volume and reuse volumes/percentages (123-136), collection-system owner and operator addresses (137-146), appropriate-discharge conformity (147), and agglomeration regulatory conformity repeats (156-159). Several are repeats: col 111 = col 47; 160-166 repeat 114-120; 156-159 repeat the renamed 19-22; 167-168 repeat 121-122; 151 repeats 150 (equal-row counts in the JSON `duplicate_looking_columns_equal_rows`).

## 2. Treatment-level events (plants present in both years of a pair)

Codes (FILE): existing biological: "Traitement secondaire", "Traitement approprié"; existing nitrogen: "Nitrification", "Dénitrification", "Dénitrification plus poussée"; existing phosphorus: "Déphosphatation", "Déphosphatation plus poussée"; required nitrogen/phosphorus: only the non-"Nitrification" values; blank = no value recorded (meaning of blank NOT VERIFIED). **The portal dictionary and the files document no order of these codes**, so no transition below is ranked up or down: "changed value" means value A to value B, every combination is listed. Flag rule (analyst, descriptive): count >= 30 and >= 3x the median of the other seven consecutive pairs. The 2019 file is a short file (Q8), so pairs 2018->19 and 2019->20 cover only plants present in 2019.

### Existing nitrogen level (col 65), all plants

| pair | plants in both | blank->value | value->blank | value->other value | all changes | ratio to median of other pairs | flag |
|---|---|---|---|---|---|---|---|
| 2016->2017 | 21,191 | 44 | 10 | 10 | 64 | 0.52 |  |
| 2017->2018 | 21,435 | 19 | 29 | 105 | 153 | 1.32 |  |
| 2018->2019 | 16,123 | 120 | 134 | 144 | 398 | 3.43 | FLAG |
| 2019->2020 | 16,479 | 7 | 0 | 76 | 83 | 0.67 |  |
| 2020->2021 | 22,146 | 10 | 0 | 113 | 123 | 1.06 |  |
| 2021->2022 | 22,454 | 8 | 0 | 106 | 114 | 0.93 |  |
| 2022->2023 | 22,532 | 6 | 0 | 110 | 116 | 0.94 |  |
| 2023->2024 | 22,627 | 12 | 9 | 129 | 150 | 1.29 |  |
| 2018->2020 (skip) | 21,110 | 181 | 168 | 205 | 554 |  |  |

Pairs flagged by kind: blank_to_value: 2016->2017, 2018->2019; value_to_blank: 2018->2019; value_to_other_value: none

### Existing nitrogen level (col 65), size band 2,000 PE and more

| pair | plants in both | blank->value | value->blank | value->other value | all changes | ratio to median of other pairs | flag |
|---|---|---|---|---|---|---|---|
| 2016->2017 | 3,843 | 35 | 2 | 7 | 44 | 0.47 |  |
| 2017->2018 | 3,873 | 5 | 11 | 83 | 99 | 1.12 |  |
| 2018->2019 | 2,883 | 52 | 53 | 117 | 222 | 2.52 |  |
| 2019->2020 | 2,941 | 5 | 0 | 59 | 64 | 0.68 |  |
| 2020->2021 | 4,004 | 5 | 0 | 89 | 94 | 1.07 |  |
| 2021->2022 | 4,032 | 3 | 0 | 81 | 84 | 0.89 |  |
| 2022->2023 | 4,034 | 5 | 0 | 83 | 88 | 0.94 |  |
| 2023->2024 | 4,001 | 4 | 3 | 99 | 106 | 1.2 |  |
| 2018->2020 (skip) | 3,892 | 81 | 69 | 167 | 317 |  |  |

Pairs flagged by kind: blank_to_value: 2016->2017, 2018->2019; value_to_blank: 2018->2019; value_to_other_value: none

Single from->to combinations flagged (>= 30 plants and >= 3x the median of the other pairs), all plants: (blank)->Dénitrification in 2016->2017: 39 (median elsewhere 6); (blank)->Dénitrification in 2018->2019: 74 (median elsewhere 6); Dénitrification->(blank) in 2018->2019: 130 (median elsewhere 0); (blank)->Nitrification in 2018->2019: 39 (median elsewhere 3); Dénitrification->Dénitrification plus poussée in 2018->2019: 33 (median elsewhere 2)

Single from->to combinations flagged (>= 30 plants and >= 3x the median of the other pairs), 2,000 PE and more: (blank)->Dénitrification in 2016->2017: 31 (median elsewhere 3); (blank)->Dénitrification in 2018->2019: 41 (median elsewhere 3); Dénitrification->(blank) in 2018->2019: 51 (median elsewhere 0); Dénitrification->Dénitrification plus poussée in 2018->2019: 33 (median elsewhere 2)

Most frequent from->to changes, 2,000 PE and more, summed over the eight consecutive pairs: Nitrification->Dénitrification: 236; Dénitrification->Nitrification: 191; (blank)->Dénitrification: 89; Dénitrification->(blank): 65; Nitrification->Dénitrification plus poussée: 64; Dénitrification->Dénitrification plus poussée: 56; Dénitrification plus poussée->Nitrification: 50; Dénitrification plus poussée->Dénitrification: 21; (blank)->Nitrification: 17; (blank)->Dénitrification plus poussée: 8

All plants, top 10: Nitrification->Dénitrification: 318; Dénitrification->Nitrification: 261; Dénitrification->(blank): 176; (blank)->Dénitrification: 154; Nitrification->Dénitrification plus poussée: 78; (blank)->Nitrification: 61; Dénitrification plus poussée->Nitrification: 58; Dénitrification->Dénitrification plus poussée: 57; Dénitrification plus poussée->Dénitrification: 21; (blank)->Dénitrification plus poussée: 11

### Existing phosphorus level (col 66), all plants

| pair | plants in both | blank->value | value->blank | value->other value | all changes | ratio to median of other pairs | flag |
|---|---|---|---|---|---|---|---|
| 2016->2017 | 21,191 | 52 | 4 | 1 | 57 | 2.71 |  |
| 2017->2018 | 21,435 | 32 | 12 | 8 | 52 | 2.48 |  |
| 2018->2019 | 16,123 | 129 | 47 | 53 | 229 | 10.9 | FLAG |
| 2019->2020 | 16,479 | 11 | 0 | 9 | 20 | 0.61 |  |
| 2020->2021 | 22,146 | 14 | 0 | 7 | 21 | 0.64 |  |
| 2021->2022 | 22,454 | 11 | 0 | 8 | 19 | 0.58 |  |
| 2022->2023 | 22,532 | 5 | 0 | 10 | 15 | 0.45 |  |
| 2023->2024 | 22,627 | 17 | 4 | 12 | 33 | 1.57 |  |
| 2018->2020 (skip) | 21,110 | 184 | 52 | 61 | 297 |  |  |

Pairs flagged by kind: blank_to_value: 2016->2017, 2018->2019; value_to_blank: 2018->2019; value_to_other_value: 2018->2019

### Existing phosphorus level (col 66), size band 2,000 PE and more

| pair | plants in both | blank->value | value->blank | value->other value | all changes | ratio to median of other pairs | flag |
|---|---|---|---|---|---|---|---|
| 2016->2017 | 3,843 | 40 | 1 | 1 | 42 | 2.62 |  |
| 2017->2018 | 3,873 | 13 | 7 | 7 | 27 | 1.69 |  |
| 2018->2019 | 2,883 | 91 | 29 | 53 | 173 | 10.81 | FLAG |
| 2019->2020 | 2,941 | 7 | 0 | 9 | 16 | 0.7 |  |
| 2020->2021 | 4,004 | 6 | 0 | 7 | 13 | 0.57 |  |
| 2021->2022 | 4,032 | 8 | 0 | 8 | 16 | 0.7 |  |
| 2022->2023 | 4,034 | 3 | 0 | 10 | 13 | 0.57 |  |
| 2023->2024 | 4,001 | 9 | 2 | 12 | 23 | 1.44 |  |
| 2018->2020 (skip) | 3,892 | 132 | 33 | 61 | 226 |  |  |

Pairs flagged by kind: blank_to_value: 2016->2017, 2018->2019; value_to_blank: none; value_to_other_value: 2018->2019

Single from->to combinations flagged (>= 30 plants and >= 3x the median of the other pairs), all plants: (blank)->Déphosphatation in 2016->2017: 45 (median elsewhere 11); (blank)->Déphosphatation in 2018->2019: 124 (median elsewhere 11); Déphosphatation->(blank) in 2018->2019: 47 (median elsewhere 0); Déphosphatation->Déphosphatation plus poussée in 2018->2019: 48 (median elsewhere 5)

Single from->to combinations flagged (>= 30 plants and >= 3x the median of the other pairs), 2,000 PE and more: (blank)->Déphosphatation in 2016->2017: 37 (median elsewhere 7); (blank)->Déphosphatation in 2018->2019: 87 (median elsewhere 7); Déphosphatation->Déphosphatation plus poussée in 2018->2019: 48 (median elsewhere 5)

Most frequent from->to changes, 2,000 PE and more, summed over the eight consecutive pairs: (blank)->Déphosphatation: 163; Déphosphatation->Déphosphatation plus poussée: 79; Déphosphatation->(blank): 39; Déphosphatation plus poussée->Déphosphatation: 28; (blank)->Déphosphatation plus poussée: 14

All plants, top 10: (blank)->Déphosphatation: 247; Déphosphatation->Déphosphatation plus poussée: 79; Déphosphatation->(blank): 67; Déphosphatation plus poussée->Déphosphatation: 29; (blank)->Déphosphatation plus poussée: 24

### Existing biological level (col 64), all plants

| pair | plants in both | blank->value | value->blank | value->other value | all changes | ratio to median of other pairs | flag |
|---|---|---|---|---|---|---|---|
| 2016->2017 | 21,191 | 129 | 27 | 65 | 221 | 0.5 |  |
| 2017->2018 | 21,435 | 183 | 43 | 401 | 627 | 1.45 |  |
| 2018->2019 | 16,123 | 743 | 57 | 680 | 1,480 | 3.42 | FLAG |
| 2019->2020 | 16,479 | 33 | 0 | 135 | 168 | 0.38 |  |
| 2020->2021 | 22,146 | 24 | 0 | 409 | 433 | 0.99 |  |
| 2021->2022 | 22,454 | 53 | 0 | 385 | 438 | 1.01 |  |
| 2022->2023 | 22,532 | 31 | 9 | 384 | 424 | 0.97 |  |
| 2023->2024 | 22,627 | 191 | 4 | 412 | 607 | 1.4 |  |
| 2018->2020 (skip) | 21,110 | 1,205 | 75 | 1,102 | 2,382 |  |  |

Pairs flagged by kind: blank_to_value: 2017->2018, 2018->2019, 2023->2024; value_to_blank: 2017->2018, 2018->2019; value_to_other_value: none

### Existing biological level (col 64), size band 2,000 PE and more

| pair | plants in both | blank->value | value->blank | value->other value | all changes | ratio to median of other pairs | flag |
|---|---|---|---|---|---|---|---|
| 2016->2017 | 3,843 | 32 | 0 | 6 | 38 | 1.27 |  |
| 2017->2018 | 3,873 | 2 | 7 | 22 | 31 | 1.03 |  |
| 2018->2019 | 2,883 | 32 | 19 | 23 | 74 | 2.47 |  |
| 2019->2020 | 2,941 | 5 | 0 | 12 | 17 | 0.55 |  |
| 2020->2021 | 4,004 | 3 | 0 | 19 | 22 | 0.71 |  |
| 2021->2022 | 4,032 | 22 | 0 | 15 | 37 | 1.23 |  |
| 2022->2023 | 4,034 | 10 | 0 | 13 | 23 | 0.74 |  |
| 2023->2024 | 4,001 | 8 | 0 | 22 | 30 | 0.97 |  |
| 2018->2020 (skip) | 3,892 | 37 | 26 | 36 | 99 |  |  |

Pairs flagged by kind: blank_to_value: 2016->2017, 2018->2019; value_to_blank: none; value_to_other_value: none

Single from->to combinations flagged (>= 30 plants and >= 3x the median of the other pairs), all plants: (blank)->Traitement approprié in 2017->2018: 158 (median elsewhere 35); (blank)->Traitement approprié in 2018->2019: 691 (median elsewhere 35); (blank)->Traitement approprié in 2023->2024: 176 (median elsewhere 35); Traitement secondaire->Traitement approprié in 2018->2019: 593 (median elsewhere 135); (blank)->Traitement secondaire in 2018->2019: 52 (median elsewhere 17); Traitement secondaire->(blank) in 2018->2019: 41 (median elsewhere 1)

Single from->to combinations flagged (>= 30 plants and >= 3x the median of the other pairs), 2,000 PE and more: none

Most frequent from->to changes, 2,000 PE and more, summed over the eight consecutive pairs: (blank)->Traitement secondaire: 71; Traitement secondaire->Traitement approprié: 68; Traitement approprié->Traitement secondaire: 64; (blank)->Traitement approprié: 43; Traitement secondaire->(blank): 25; Traitement approprié->(blank): 1

All plants, top 10: Traitement secondaire->Traitement approprié: 1,485; Traitement approprié->Traitement secondaire: 1,386; (blank)->Traitement approprié: 1,194; (blank)->Traitement secondaire: 193; Traitement secondaire->(blank): 95; Traitement approprié->(blank): 45

### Main water treatment line (col 50), all plants

| pair | plants in both | blank->value | value->blank | value->other value | all changes | ratio to median of other pairs | flag |
|---|---|---|---|---|---|---|---|
| 2016->2017 | 21,191 | 68 | 3 | 81 | 152 | 7.6 | FLAG |
| 2017->2018 | 21,435 | 90 | 46 | 339 | 475 | 23.75 | FLAG |
| 2018->2019 | 16,123 | 626 | 16 | 650 | 1,292 | 64.6 | FLAG |
| 2019->2020 | 16,479 | 0 | 0 | 0 | 0 | 0.0 |  |
| 2020->2021 | 22,146 | 0 | 1 | 0 | 1 | 0.01 |  |
| 2021->2022 | 22,454 | 1 | 0 | 0 | 1 | 0.01 |  |
| 2022->2023 | 22,532 | 0 | 1 | 19 | 20 | 0.13 |  |
| 2023->2024 | 22,627 | 43 | 6 | 144 | 193 | 9.65 | FLAG |
| 2018->2020 (skip) | 21,110 | 859 | 24 | 830 | 1,713 |  |  |

Pairs flagged by kind: blank_to_value: 2016->2017, 2017->2018, 2018->2019, 2023->2024; value_to_blank: 2017->2018; value_to_other_value: 2016->2017, 2017->2018, 2018->2019, 2023->2024

### Main water treatment line (col 50), size band 2,000 PE and more

| pair | plants in both | blank->value | value->blank | value->other value | all changes | ratio to median of other pairs | flag |
|---|---|---|---|---|---|---|---|
| 2016->2017 | 3,843 | 2 | 0 | 11 | 13 | 13.0 |  |
| 2017->2018 | 3,873 | 2 | 0 | 40 | 42 | 42.0 | FLAG |
| 2018->2019 | 2,883 | 5 | 5 | 93 | 103 | 103.0 | FLAG |
| 2019->2020 | 2,941 | 0 | 0 | 0 | 0 | 0.0 |  |
| 2020->2021 | 4,004 | 0 | 0 | 0 | 0 | 0.0 |  |
| 2021->2022 | 4,032 | 0 | 0 | 0 | 0 | 0.0 |  |
| 2022->2023 | 4,034 | 0 | 0 | 0 | 0 | 0.0 |  |
| 2023->2024 | 4,001 | 3 | 0 | 18 | 21 | 21.0 |  |
| 2018->2020 (skip) | 3,892 | 8 | 6 | 156 | 170 |  |  |

Pairs flagged by kind: blank_to_value: none; value_to_blank: none; value_to_other_value: 2017->2018, 2018->2019

Single from->to combinations flagged (>= 30 plants and >= 3x the median of the other pairs), all plants: Lagunage naturel->Filtres Plantés in 2018->2019: 40 (median elsewhere 0); (blank)->Décantation physique in 2018->2019: 184 (median elsewhere 0); (blank)->Filtres Plantés in 2018->2019: 108 (median elsewhere 0); (blank)->Filtres à Sables in 2017->2018: 43 (median elsewhere 0); (blank)->Filtres à Sables in 2018->2019: 57 (median elsewhere 0); (blank)->Prétraitements in 2018->2019: 43 (median elsewhere 0); Filtres Plantés->Prétraitements in 2017->2018: 97 (median elsewhere 0); Filtres Plantés->Prétraitements in 2018->2019: 35 (median elsewhere 0); Lagunage naturel->Prétraitements in 2017->2018: 37 (median elsewhere 0); Boue activée aération prolongée (très faible charge)->Prétraitements in 2018->2019: 53 (median elsewhere 0); Lit bactérien->Prétraitements in 2018->2019: 30 (median elsewhere 0); (blank)->Biofiltre in 2018->2019: 154 (median elsewhere 0); Prétraitements->Filtres Plantés in 2018->2019: 98 (median elsewhere 0); Prétraitements->Lagunage naturel in 2018->2019: 36 (median elsewhere 0); Prétraitements->Filtres à Sables in 2018->2019: 30 (median elsewhere 0)

Single from->to combinations flagged (>= 30 plants and >= 3x the median of the other pairs), 2,000 PE and more: Boue activée aération prolongée (très faible charge)->Prétraitements in 2018->2019: 32 (median elsewhere 0)

Most frequent from->to changes, 2,000 PE and more, summed over the eight consecutive pairs: Boue activée aération prolongée (très faible charge)->Prétraitements: 41; Boue activée aération prolongée (très faible charge)->Boue activée faible charge: 12; Biofiltre->Prétraitements: 9; Boue activée faible charge->Prétraitements: 9; Boue activée moyenne charge->Prétraitements: 7; Boue activée faible charge->Boue activée aération prolongée (très faible charge): 6; Boue activée moyenne charge->Boue activée faible charge: 6; Boue activée moyenne charge->Boue activée aération prolongée (très faible charge): 4; Boue activée aération prolongée (très faible charge)->Boue activée moyenne charge: 4; Bioréacteur à membrane->Prétraitements: 4

All plants, top 10: (blank)->Décantation physique: 214; (blank)->Filtres Plantés: 162; (blank)->Biofiltre: 155; Filtres Plantés->Prétraitements: 134; (blank)->Filtres à Sables: 110; Lagunage naturel->Filtres Plantés: 105; Prétraitements->Filtres Plantés: 100; Boue activée aération prolongée (très faible charge)->Prétraitements: 74; (blank)->Prétraitements: 53; Lagunage naturel->Prétraitements: 47

### Existing disinfection level (col 67), all plants

| pair | plants in both | blank->value | value->blank | value->other value | all changes | ratio to median of other pairs | flag |
|---|---|---|---|---|---|---|---|
| 2016->2017 | 21,191 | 2 | 2 | 0 | 4 | 1.33 |  |
| 2017->2018 | 21,435 | 3 | 2 | 0 | 5 | 1.67 |  |
| 2018->2019 | 16,123 | 32 | 13 | 0 | 45 | 15.0 | FLAG |
| 2019->2020 | 16,479 | 4 | 0 | 0 | 4 | 1.33 |  |
| 2020->2021 | 22,146 | 3 | 0 | 0 | 3 | 0.75 |  |
| 2021->2022 | 22,454 | 0 | 0 | 0 | 0 | 0.0 |  |
| 2022->2023 | 22,532 | 1 | 0 | 0 | 1 | 0.25 |  |
| 2023->2024 | 22,627 | 1 | 1 | 0 | 2 | 0.5 |  |
| 2018->2020 (skip) | 21,110 | 46 | 14 | 0 | 60 |  |  |

Pairs flagged by kind: blank_to_value: 2018->2019; value_to_blank: none; value_to_other_value: none

### Existing disinfection level (col 67), size band 2,000 PE and more

| pair | plants in both | blank->value | value->blank | value->other value | all changes | ratio to median of other pairs | flag |
|---|---|---|---|---|---|---|---|
| 2016->2017 | 3,843 | 1 | 2 | 0 | 3 | 1.0 |  |
| 2017->2018 | 3,873 | 3 | 1 | 0 | 4 | 1.33 |  |
| 2018->2019 | 2,883 | 24 | 13 | 0 | 37 | 12.33 | FLAG |
| 2019->2020 | 2,941 | 4 | 0 | 0 | 4 | 1.33 |  |
| 2020->2021 | 4,004 | 3 | 0 | 0 | 3 | 1.0 |  |
| 2021->2022 | 4,032 | 0 | 0 | 0 | 0 | 0.0 |  |
| 2022->2023 | 4,034 | 1 | 0 | 0 | 1 | 0.33 |  |
| 2023->2024 | 4,001 | 1 | 1 | 0 | 2 | 0.67 |  |
| 2018->2020 (skip) | 3,892 | 36 | 13 | 0 | 49 |  |  |

Pairs flagged by kind: blank_to_value: none; value_to_blank: none; value_to_other_value: none

Single from->to combinations flagged (>= 30 plants and >= 3x the median of the other pairs), all plants: (blank)->Désinfection in 2018->2019: 32 (median elsewhere 2)

Single from->to combinations flagged (>= 30 plants and >= 3x the median of the other pairs), 2,000 PE and more: none

Most frequent from->to changes, 2,000 PE and more, summed over the eight consecutive pairs: (blank)->Désinfection: 37; Désinfection->(blank): 17

All plants, top 10: (blank)->Désinfection: 46; Désinfection->(blank): 18

### From->to combinations by year pair, existing nitrogen, size band 2,000 PE and more (all combinations, unranked)

| from->to | 2016->2017 | 2017->2018 | 2018->2019 | 2019->2020 | 2020->2021 | 2021->2022 | 2022->2023 | 2023->2024 |
|---|---|---|---|---|---|---|---|---|
| (blank)->Dénitrification | 31 | 4 | 41 | 3 | 2 | 2 | 5 | 1 |
| Dénitrification->Nitrification | 7 | 1 | 50 | 37 | 0 | 30 | 34 | 32 |
| (blank)->Dénitrification plus poussée | 2 | 0 | 6 | 0 | 0 | 0 | 0 | 0 |
| Dénitrification->(blank) | 2 | 11 | 51 | 0 | 0 | 0 | 0 | 1 |
| (blank)->Nitrification | 2 | 1 | 5 | 2 | 3 | 1 | 0 | 3 |
| Nitrification->Dénitrification | 0 | 59 | 15 | 0 | 64 | 31 | 23 | 44 |
| Nitrification->Dénitrification plus poussée | 0 | 13 | 7 | 0 | 19 | 6 | 12 | 7 |
| Dénitrification->Dénitrification plus poussée | 0 | 9 | 33 | 1 | 6 | 3 | 2 | 2 |
| Dénitrification plus poussée->Dénitrification | 0 | 1 | 4 | 6 | 0 | 2 | 3 | 5 |
| Dénitrification plus poussée->Nitrification | 0 | 0 | 8 | 15 | 0 | 9 | 9 | 9 |
| Dénitrification plus poussée->(blank) | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 |
| Nitrification->(blank) | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 2 |

Same, all plants:

| from->to | 2016->2017 | 2017->2018 | 2018->2019 | 2019->2020 | 2020->2021 | 2021->2022 | 2022->2023 | 2023->2024 |
|---|---|---|---|---|---|---|---|---|
| (blank)->Dénitrification | 39 | 13 | 74 | 4 | 6 | 4 | 6 | 8 |
| Dénitrification->(blank) | 10 | 29 | 130 | 0 | 0 | 0 | 0 | 7 |
| Dénitrification->Nitrification | 9 | 2 | 69 | 53 | 0 | 40 | 47 | 41 |
| (blank)->Nitrification | 3 | 5 | 39 | 3 | 3 | 4 | 0 | 4 |
| (blank)->Dénitrification plus poussée | 2 | 1 | 7 | 0 | 1 | 0 | 0 | 0 |
| Dénitrification->Dénitrification plus poussée | 1 | 9 | 33 | 1 | 6 | 3 | 2 | 2 |
| Nitrification->Dénitrification | 0 | 78 | 20 | 0 | 86 | 43 | 33 | 58 |
| Nitrification->Dénitrification plus poussée | 0 | 15 | 8 | 0 | 21 | 9 | 12 | 13 |
| Dénitrification plus poussée->Dénitrification | 0 | 1 | 4 | 6 | 0 | 2 | 3 | 5 |
| Dénitrification plus poussée->Nitrification | 0 | 0 | 10 | 16 | 0 | 9 | 13 | 10 |
| Nitrification->(blank) | 0 | 0 | 2 | 0 | 0 | 0 | 0 | 2 |
| Dénitrification plus poussée->(blank) | 0 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |

### From->to combinations by year pair, existing phosphorus, size band 2,000 PE and more (all combinations, unranked)

| from->to | 2016->2017 | 2017->2018 | 2018->2019 | 2019->2020 | 2020->2021 | 2021->2022 | 2022->2023 | 2023->2024 |
|---|---|---|---|---|---|---|---|---|
| (blank)->Déphosphatation | 37 | 12 | 87 | 7 | 3 | 8 | 2 | 7 |
| (blank)->Déphosphatation plus poussée | 3 | 1 | 4 | 0 | 3 | 0 | 1 | 2 |
| Déphosphatation->Déphosphatation plus poussée | 1 | 5 | 48 | 1 | 7 | 3 | 6 | 8 |
| Déphosphatation->(blank) | 1 | 7 | 29 | 0 | 0 | 0 | 0 | 2 |
| Déphosphatation plus poussée->Déphosphatation | 0 | 2 | 5 | 8 | 0 | 5 | 4 | 4 |

Same, all plants:

| from->to | 2016->2017 | 2017->2018 | 2018->2019 | 2019->2020 | 2020->2021 | 2021->2022 | 2022->2023 | 2023->2024 |
|---|---|---|---|---|---|---|---|---|
| (blank)->Déphosphatation | 45 | 30 | 124 | 11 | 9 | 10 | 4 | 14 |
| (blank)->Déphosphatation plus poussée | 7 | 2 | 5 | 0 | 5 | 1 | 1 | 3 |
| Déphosphatation->(blank) | 4 | 12 | 47 | 0 | 0 | 0 | 0 | 4 |
| Déphosphatation->Déphosphatation plus poussée | 1 | 5 | 48 | 1 | 7 | 3 | 6 | 8 |
| Déphosphatation plus poussée->Déphosphatation | 0 | 3 | 5 | 8 | 0 | 5 | 4 | 4 |

### Existing biological level, from->to combinations by year pair, all plants

| from->to | 2016->2017 | 2017->2018 | 2018->2019 | 2019->2020 | 2020->2021 | 2021->2022 | 2022->2023 | 2023->2024 |
|---|---|---|---|---|---|---|---|---|
| (blank)->Traitement approprié | 82 | 158 | 691 | 27 | 11 | 35 | 14 | 176 |
| Traitement secondaire->Traitement approprié | 52 | 103 | 593 | 135 | 2 | 211 | 185 | 204 |
| (blank)->Traitement secondaire | 47 | 25 | 52 | 6 | 13 | 18 | 17 | 15 |
| Traitement secondaire->(blank) | 24 | 27 | 41 | 0 | 0 | 0 | 1 | 2 |
| Traitement approprié->Traitement secondaire | 13 | 298 | 87 | 0 | 407 | 174 | 199 | 208 |
| Traitement approprié->(blank) | 3 | 16 | 16 | 0 | 0 | 0 | 8 | 2 |

### Main water line: number of distinct from->to combinations and the largest ones per year pair, all plants

| pair | distinct combos | largest four |
|---|---|---|
| 2016->2017 | 46 | Lagunage naturel->Filtres Plantés: 24; (blank)->Décantation physique: 23; (blank)->Filtres Plantés: 22; Lagunage naturel->Boue activée faible charge: 6 |
| 2017->2018 | 82 | Filtres Plantés->Prétraitements: 97; (blank)->Filtres à Sables: 43; Lagunage naturel->Prétraitements: 37; Filtres à Sables->Prétraitements: 28 |
| 2018->2019 | 122 | (blank)->Décantation physique: 184; (blank)->Biofiltre: 154; (blank)->Filtres Plantés: 108; Prétraitements->Filtres Plantés: 98 |
| 2019->2020 | 0 |  |
| 2020->2021 | 1 | Lit bactérien->(blank): 1 |
| 2021->2022 | 1 | (blank)->Lagunage naturel: 1 |
| 2022->2023 | 14 | Filtres Plantés->Lagunage naturel: 5; Filtres Plantés->Prétraitements: 2; Disques biologiques->Lit bactérien: 2; Filtres Plantés->Décantation physique: 1 |
| 2023->2024 | 80 | Lagunage naturel->Filtres Plantés: 22; (blank)->Filtres Plantés: 21; Décantation physique->Filtres Plantés: 7; Biofiltre->Filtres Plantés: 7 |

Vocabulary by year (counts per code, FILE) is in the JSON key `q2_level_vocabulary_by_year`; existing-value counts are also listed in section 3.

## 3. Required versus existing level

Required levels exist for biological (col 54; "Traitement approprié" or "Traitement secondaire", blank for 3-154 plants a year), nitrogen (col 57: "Dénitrification" or "Dénitrification plus poussée") and phosphorus (col 60). Existing levels are cols 64-66. No order of codes is documented. Two counts are given: (a) strict = required level present and existing level blank (needs no order); (b) named order (assumption from the words): Nitrification < Dénitrification < Dénitrification plus poussée; Déphosphatation < Déphosphatation plus poussée; blank lowest. "Reached" = first later export in which the plant has a non-blank existing level (a) or a level at or above the required one at the start year (b). The portal does not state whether a blank existing level means none or unknown (NOT VERIFIED).

### nitrogen, all plants

| year | required level present | (a) required present, existing blank | (a) reached later (first year: n) | (b) existing below required, named order | (b) reached later (first year: n) |
|---|---|---|---|---|---|
| 2016 | 762 | 29 | 9 (2017:2, 2019:7) | 112 | 54 (2017:2, 2018:8, 2019:35, 2020:3, 2021:3, 2022:2, 2024:1) |
| 2017 | 720 | 28 | 6 (2019:6) | 111 | 50 (2018:7, 2019:33, 2020:4, 2021:3, 2022:2, 2024:1) |
| 2018 | 793 | 36 | 12 (2019:9, 2020:1, 2021:1, 2022:1) | 115 | 51 (2019:37, 2020:5, 2021:4, 2022:3, 2024:2) |
| 2019 | 699 | 36 | 5 (2020:1, 2021:2, 2022:1, 2023:1) | 92 | 24 (2020:2, 2021:12, 2022:6, 2023:2, 2024:2) |
| 2020 | 851 | 76 | 4 (2021:2, 2022:1, 2023:1) | 152 | 36 (2021:21, 2022:9, 2023:3, 2024:3) |
| 2021 | 864 | 83 | 2 (2022:1, 2023:1) | 141 | 16 (2022:9, 2023:3, 2024:4) |
| 2022 | 861 | 80 | 1 (2023:1) | 139 | 15 (2023:8, 2024:7) |
| 2023 | 847 | 79 | 0 () | 144 | 12 (2024:12) |
| 2024 | 857 | 77 |  | 137 |  |

### nitrogen, size band 2,000 PE and more

| year | required level present | (a) required present, existing blank | (a) reached later (first year: n) | (b) existing below required, named order | (b) reached later (first year: n) |
|---|---|---|---|---|---|
| 2016 | 760 | 28 | 9 (2017:2, 2019:7) | 111 | 54 (2017:2, 2018:8, 2019:35, 2020:3, 2021:3, 2022:2, 2024:1) |
| 2017 | 719 | 27 | 6 (2019:6) | 110 | 50 (2018:7, 2019:33, 2020:4, 2021:3, 2022:2, 2024:1) |
| 2018 | 791 | 35 | 12 (2019:9, 2020:1, 2021:1, 2022:1) | 114 | 51 (2019:37, 2020:5, 2021:4, 2022:3, 2024:2) |
| 2019 | 699 | 36 | 5 (2020:1, 2021:2, 2022:1, 2023:1) | 92 | 24 (2020:2, 2021:12, 2022:6, 2023:2, 2024:2) |
| 2020 | 851 | 76 | 4 (2021:2, 2022:1, 2023:1) | 152 | 36 (2021:21, 2022:9, 2023:3, 2024:3) |
| 2021 | 864 | 83 | 2 (2022:1, 2023:1) | 141 | 16 (2022:9, 2023:3, 2024:4) |
| 2022 | 861 | 80 | 1 (2023:1) | 139 | 15 (2023:8, 2024:7) |
| 2023 | 847 | 79 | 0 () | 144 | 12 (2024:12) |
| 2024 | 856 | 77 |  | 137 |  |

### phosphorus, all plants

| year | required level present | (a) required present, existing blank | (a) reached later (first year: n) | (b) existing below required, named order | (b) reached later (first year: n) |
|---|---|---|---|---|---|
| 2016 | 876 | 84 | 35 (2017:10, 2018:6, 2019:13, 2020:5, 2021:1) | 169 | 75 (2017:9, 2018:6, 2019:47, 2020:9, 2021:1, 2022:1, 2024:2) |
| 2017 | 825 | 67 | 23 (2018:4, 2019:12, 2020:5, 2021:1, 2024:1) | 156 | 65 (2018:5, 2019:46, 2020:9, 2021:1, 2022:1, 2024:3) |
| 2018 | 898 | 81 | 27 (2019:15, 2020:8, 2021:2, 2024:2) | 165 | 68 (2019:49, 2020:12, 2021:2, 2022:1, 2024:4) |
| 2019 | 760 | 48 | 2 (2020:1, 2021:1) | 85 | 5 (2020:2, 2021:1, 2022:1, 2024:1) |
| 2020 | 960 | 102 | 4 (2021:2, 2024:2) | 150 | 10 (2021:3, 2022:2, 2023:1, 2024:4) |
| 2021 | 972 | 108 | 2 (2024:2) | 155 | 7 (2022:2, 2023:1, 2024:4) |
| 2022 | 970 | 106 | 2 (2024:2) | 156 | 7 (2023:3, 2024:4) |
| 2023 | 957 | 105 | 2 (2024:2) | 154 | 6 (2024:6) |
| 2024 | 970 | 107 |  | 156 |  |

### phosphorus, size band 2,000 PE and more

| year | required level present | (a) required present, existing blank | (a) reached later (first year: n) | (b) existing below required, named order | (b) reached later (first year: n) |
|---|---|---|---|---|---|
| 2016 | 873 | 82 | 35 (2017:10, 2018:6, 2019:13, 2020:5, 2021:1) | 167 | 75 (2017:9, 2018:6, 2019:47, 2020:9, 2021:1, 2022:1, 2024:2) |
| 2017 | 824 | 66 | 23 (2018:4, 2019:12, 2020:5, 2021:1, 2024:1) | 155 | 65 (2018:5, 2019:46, 2020:9, 2021:1, 2022:1, 2024:3) |
| 2018 | 896 | 79 | 27 (2019:15, 2020:8, 2021:2, 2024:2) | 163 | 68 (2019:49, 2020:12, 2021:2, 2022:1, 2024:4) |
| 2019 | 760 | 48 | 2 (2020:1, 2021:1) | 85 | 5 (2020:2, 2021:1, 2022:1, 2024:1) |
| 2020 | 960 | 102 | 4 (2021:2, 2024:2) | 150 | 10 (2021:3, 2022:2, 2023:1, 2024:4) |
| 2021 | 972 | 108 | 2 (2024:2) | 155 | 7 (2022:2, 2023:1, 2024:4) |
| 2022 | 970 | 106 | 2 (2024:2) | 156 | 7 (2023:3, 2024:4) |
| 2023 | 957 | 105 | 2 (2024:2) | 154 | 6 (2024:6) |
| 2024 | 969 | 107 |  | 156 |  |

### biological, cross-tabulation required x existing, all plants (counts per year; order of codes not documented)

| required | existing | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|---|---|---|---|---|
| (blank) | existing: (blank) | 97 | 96 | 106 | 9 | 9 | 5 | 0 | 3 | 23 |
| (blank) | existing: Traitement approprié | 21 | 25 | 25 | 15 | 8 | 6 | 3 | 9 | 11 |
| (blank) | existing: Traitement secondaire | 36 | 24 | 18 | 71 | 52 | 10 | 0 | 50 | 59 |
| Traitement approprié | existing: (blank) | 2153 | 2149 | 2177 | 792 | 1137 | 1251 | 1258 | 1310 | 1176 |
| Traitement approprié | existing: Traitement approprié | 5214 | 5492 | 5584 | 5673 | 8253 | 8073 | 8255 | 8341 | 8685 |
| Traitement approprié | existing: Traitement secondaire | 10005 | 9916 | 10041 | 7205 | 8901 | 9235 | 9164 | 9106 | 9027 |
| Traitement secondaire | existing: (blank) | 52 | 45 | 58 | 25 | 33 | 39 | 21 | 18 | 13 |
| Traitement secondaire | existing: Traitement approprié | 73 | 81 | 72 | 60 | 104 | 98 | 110 | 121 | 126 |
| Traitement secondaire | existing: Traitement secondaire | 3823 | 3874 | 3927 | 2805 | 3843 | 3905 | 3916 | 3884 | 3904 |

Biological required "Traitement secondaire" with existing blank or "Traitement approprié", size band 2,000 PE and more, by year:

| required | existing | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|---|---|---|---|---|
| (blank) | existing: (blank) | 0 | 0 | 0 | 4 | 4 | 2 | 0 | 0 | 0 |
| (blank) | existing: Traitement approprié | 0 | 0 | 0 | 10 | 3 | 2 | 2 | 2 | 2 |
| (blank) | existing: Traitement secondaire | 14 | 3 | 1 | 62 | 41 | 6 | 0 | 2 | 0 |
| Traitement approprié | existing: (blank) | 24 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Traitement approprié | existing: Traitement approprié | 2 | 2 | 3 | 1 | 3 | 3 | 2 | 2 | 1 |
| Traitement approprié | existing: Traitement secondaire | 6 | 30 | 29 | 0 | 6 | 6 | 7 | 7 | 8 |
| Traitement secondaire | existing: (blank) | 42 | 36 | 48 | 25 | 33 | 39 | 21 | 18 | 13 |
| Traitement secondaire | existing: Traitement approprié | 53 | 60 | 50 | 60 | 104 | 98 | 110 | 121 | 126 |
| Traitement secondaire | existing: Traitement secondaire | 3750 | 3805 | 3858 | 2805 | 3843 | 3905 | 3916 | 3884 | 3904 |

### nitrogen cross-tabulation required x existing, size band 2,000 PE and more

| required | existing | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|---|---|---|---|---|
| (blank) | existing: (blank) | 788 | 786 | 807 | 505 | 779 | 785 | 790 | 768 | 787 |
| (blank) | existing: Dénitrification | 2133 | 2202 | 2213 | 1617 | 2105 | 2164 | 2153 | 2162 | 2152 |
| (blank) | existing: Dénitrification plus poussée | 54 | 56 | 67 | 61 | 59 | 71 | 72 | 74 | 73 |
| (blank) | existing: Nitrification | 156 | 173 | 111 | 85 | 243 | 177 | 182 | 185 | 186 |
| Dénitrification plus poussée | existing: (blank) | 3 | 3 | 5 | 1 | 2 | 2 | 2 | 2 | 2 |
| Dénitrification plus poussée | existing: Dénitrification | 66 | 68 | 67 | 37 | 44 | 40 | 41 | 42 | 43 |
| Dénitrification plus poussée | existing: Dénitrification plus poussée | 13 | 13 | 18 | 48 | 53 | 61 | 61 | 56 | 55 |
| Dénitrification plus poussée | existing: Nitrification | 2 | 3 | 2 | 1 | 3 | 1 | 2 | 3 | 2 |
| Dénitrification | existing: (blank) | 25 | 24 | 30 | 35 | 74 | 81 | 78 | 77 | 75 |
| Dénitrification | existing: Dénitrification | 618 | 577 | 631 | 544 | 628 | 639 | 640 | 622 | 641 |
| Dénitrification | existing: Dénitrification plus poussée | 18 | 19 | 28 | 15 | 18 | 23 | 21 | 25 | 23 |
| Dénitrification | existing: Nitrification | 15 | 12 | 10 | 18 | 29 | 17 | 16 | 20 | 15 |

Sensitive-zone flag against presence of a required level (all plants / 2,000+):

| sensitivity | required level | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|---|---|---|---|---|
| sensitive=Non | required=no | 8853 / 1495 | 9055 / 1509 | 8703 / 1451 | 4953 / 713 | 7986 / 1352 | 8235 / 1355 | 8335 / 1364 | 8465 / 1348 | 8619 / 1359 |
| sensitive=Non | required=yes | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 2 / 2 | 1 / 1 | 0 / 0 | 0 / 0 | 0 / 0 |
| sensitive=Oui | required=no | 11859 / 1636 | 11927 / 1708 | 12512 / 1747 | 11003 / 1555 | 13503 / 1834 | 13523 / 1842 | 13531 / 1833 | 13530 / 1841 | 13548 / 1839 |
| sensitive=Oui | required=yes | 762 / 760 | 720 / 719 | 793 / 791 | 699 / 699 | 849 / 849 | 863 / 863 | 861 / 861 | 847 / 847 | 857 / 856 |

### phosphorus cross-tabulation required x existing, size band 2,000 PE and more

| required | existing | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|---|---|---|---|---|
| (blank) | existing: (blank) | 1545 | 1546 | 1540 | 905 | 1423 | 1416 | 1400 | 1373 | 1376 |
| (blank) | existing: Déphosphatation | 1399 | 1488 | 1473 | 1225 | 1561 | 1575 | 1588 | 1601 | 1598 |
| (blank) | existing: Déphosphatation plus poussée | 74 | 78 | 80 | 77 | 93 | 98 | 100 | 105 | 111 |
| Déphosphatation plus poussée | existing: (blank) | 9 | 6 | 6 | 3 | 5 | 5 | 5 | 5 | 4 |
| Déphosphatation plus poussée | existing: Déphosphatation | 85 | 89 | 84 | 37 | 48 | 47 | 50 | 49 | 49 |
| Déphosphatation plus poussée | existing: Déphosphatation plus poussée | 21 | 22 | 26 | 60 | 67 | 69 | 69 | 68 | 68 |
| Déphosphatation | existing: (blank) | 73 | 60 | 73 | 45 | 97 | 103 | 101 | 100 | 103 |
| Déphosphatation | existing: Déphosphatation | 632 | 593 | 647 | 559 | 682 | 681 | 680 | 668 | 677 |
| Déphosphatation | existing: Déphosphatation plus poussée | 53 | 54 | 60 | 56 | 61 | 67 | 65 | 67 | 68 |

Sensitive-zone flag against presence of a required level (all plants / 2,000+):

| sensitivity | required level | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|---|---|---|---|---|
| sensitive=Non | required=no | 5681 / 1096 | 5883 / 1105 | 5966 / 1093 | 2615 / 504 | 4800 / 967 | 5046 / 964 | 5135 / 972 | 5270 / 953 | 5425 / 958 |
| sensitive=Non | required=yes | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 2 / 2 | 1 / 1 | 0 / 0 | 0 / 0 | 0 / 0 |
| sensitive=Oui | required=no | 14917 / 1922 | 14994 / 2007 | 15144 / 2000 | 13280 / 1703 | 16580 / 2110 | 16604 / 2125 | 16622 / 2116 | 16615 / 2126 | 16629 / 2127 |
| sensitive=Oui | required=yes | 876 / 873 | 825 / 824 | 898 / 896 | 760 / 760 | 958 / 958 | 971 / 971 | 970 / 970 | 957 / 957 | 970 / 969 |

## 4. Compliance transitions

Compliant = "Oui", non-compliant = "Non"; every other code (Inc, N/A, Enc, blank, space) is neither. The portal dictionary says indicators before 2023 follow national prescriptions and from 2023 the wider "regulatory" conformity (so the 2022->2023 pair spans a definition change). Counts of codes by year (Oui / Non / Inc / N/A+blank+other) are below; full vocabulary in the JSON `q4_compliance_vocabulary_by_year`. Coincidence rule (order-free): a level event = an existing bio/N/P level changed between two exports with the later value non-blank; a commissioning event = column 33 differs between two exports (later non-blank); window = the pair itself or the pair before it. Plants whose previous pair is not observable (absent from the earlier export) count as no event.

| field (Oui / Non / Inc / other) | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|---|---|---|---|---|
| plant_performance_overall_col74 | 18394 / 2388 / 691 / 1 | 18583 / 2492 / 627 / 0 | 13647 / 2773 / 5588 / 0 | 12426 / 1955 / 2271 / 3 | 17567 / 2589 / 2166 / 18 | 15397 / 3251 / 3964 / 10 | 16271 / 6448 / 8 / 0 | 13963 / 5464 / 3388 / 27 | 17154 / 5176 / 684 / 10 |
| plant_equipment_col63 | 20109 / 1365 / 0 / 0 | 20280 / 1422 / 0 / 0 | 20438 / 1570 / 0 / 0 | 15591 / 1062 / 0 / 2 | 20794 / 1544 / 0 / 2 | 21000 / 1620 / 0 / 2 | 21172 / 1555 / 0 / 0 | 21001 / 1840 / 1 / 0 | 21212 / 1792 / 1 / 19 |
| agglo_performance_col20 | 18299 / 2448 / 726 / 1 | 18491 / 2535 / 675 / 1 | 13466 / 2824 / 5713 / 5 | 12193 / 1939 / 2198 / 325 | 17384 / 2562 / 1988 / 406 | 15158 / 3236 / 4020 / 208 | 16079 / 6408 / 5 / 235 | 13788 / 5384 / 3643 / 27 | 17078 / 5204 / 730 / 12 |
| agglo_equipment_col19 | 20098 / 1376 / 0 / 0 | 20196 / 1505 / 1 / 0 | 20302 / 1706 / 0 / 0 | 15484 / 1171 / 0 / 0 | 20682 / 1658 / 0 / 0 | 20889 / 1733 / 0 / 0 | 21088 / 1639 / 0 / 0 | 20928 / 1913 / 1 / 0 | 21158 / 1860 / 4 / 2 |
| agglo_global_col22 | 17917 / 3557 / 0 / 0 | 18046 / 3655 / 1 / 0 | 13109 / 8899 / 0 / 0 | 11900 / 4755 / 0 / 0 | 16856 / 5484 / 0 / 0 | 14722 / 7900 / 0 / 0 | 15528 / 7199 / 0 / 0 | 13369 / 9473 / 0 / 0 | 16359 / 6662 / 1 / 2 |

### Plant overall performance conformity (col 74)

| pair | all: Non->Oui | all: Oui->Non | 2,000+: plants in both | 2,000+: Non->Oui | 2,000+: Oui->Non | 2,000+ Non->Oui coinciding with: level only / commissioning only / both / neither |
|---|---|---|---|---|---|---|
| 2016->2017 | 598 | 736 | 3,843 | 233 | 301 | 7 / 1 / 0 / 225 |
| 2017->2018 | 628 | 1,063 | 3,873 | 271 | 255 | 11 / 15 / 2 / 243 |
| 2018->2019 | 589 | 577 | 2,883 | 177 | 252 | 9 / 20 / 2 / 146 |
| 2019->2020 | 673 | 674 | 2,941 | 247 | 176 | 23 / 40 / 3 / 181 |
| 2020->2021 | 809 | 1,509 | 4,004 | 263 | 280 | 14 / 0 / 0 / 249 |
| 2021->2022 | 1,116 | 1,460 | 4,032 | 300 | 337 | 17 / 0 / 0 / 283 |
| 2022->2023 | 1,937 | 2,622 | 4,034 | 190 | 686 | 12 / 0 / 0 / 178 |
| 2023->2024 | 1,760 | 1,386 | 4,001 | 399 | 374 | 32 / 7 / 1 / 359 |
| 2018->2020 (skip) | 1,111 | 942 | 3,892 | 315 | 303 |  |

Same coincidence, all plants (level only / commissioning only / both / neither): 2016->2017: 19 / 3 / 0 / 576; 2017->2018: 29 / 41 / 6 / 552; 2018->2019: 51 / 51 / 8 / 479; 2019->2020: 73 / 56 / 5 / 539; 2020->2021: 36 / 0 / 0 / 773; 2021->2022: 40 / 0 / 0 / 1076; 2022->2023: 76 / 0 / 0 / 1861; 2023->2024: 104 / 31 / 5 / 1620

With the strict level event (blank->value only) and the commissioning-date-year rule, 2,000+ (level only / commissioning only / both / neither): 2016->2017: 7 / 3 / 0 / 223; 2017->2018: 5 / 6 / 0 / 260; 2018->2019: 5 / 2 / 0 / 170; 2019->2020: 10 / 0 / 0 / 237; 2020->2021: 2 / 3 / 1 / 257; 2021->2022: 5 / 5 / 3 / 287; 2022->2023: 2 / 2 / 0 / 186; 2023->2024: 5 / 6 / 3 / 385

Transitions involving the other codes, 2,000+ (Non->other code / other code->Oui / Oui->other code): 2016->2017: 0 / 3 / 3; 2017->2018: 18 / 3 / 9; 2018->2019: 1 / 0 / 54; 2019->2020: 17 / 3 / 7; 2020->2021: 43 / 7 / 16; 2021->2022: 0 / 14 / 0; 2022->2023: 18 / 0 / 15; 2023->2024: 107 / 5 / 5

### Plant equipment conformity (col 63)

| pair | all: Non->Oui | all: Oui->Non | 2,000+: plants in both | 2,000+: Non->Oui | 2,000+: Oui->Non | 2,000+ Non->Oui coinciding with: level only / commissioning only / both / neither |
|---|---|---|---|---|---|---|
| 2016->2017 | 188 | 179 | 3,843 | 40 | 69 | 0 / 0 / 0 / 40 |
| 2017->2018 | 213 | 258 | 3,873 | 51 | 52 | 3 / 5 / 3 / 40 |
| 2018->2019 | 175 | 126 | 2,883 | 22 | 49 | 2 / 2 / 1 / 17 |
| 2019->2020 | 167 | 139 | 2,941 | 36 | 49 | 9 / 4 / 0 / 23 |
| 2020->2021 | 389 | 326 | 4,004 | 76 | 104 | 10 / 0 / 0 / 66 |
| 2021->2022 | 495 | 414 | 4,032 | 74 | 117 | 8 / 0 / 0 / 66 |
| 2022->2023 | 157 | 426 | 4,034 | 25 | 111 | 5 / 0 / 0 / 20 |
| 2023->2024 | 347 | 314 | 4,001 | 49 | 83 | 8 / 2 / 3 / 36 |
| 2018->2020 (skip) | 370 | 332 | 3,892 | 58 | 99 |  |

Same coincidence, all plants (level only / commissioning only / both / neither): 2016->2017: 16 / 5 / 2 / 165; 2017->2018: 30 / 19 / 7 / 157; 2018->2019: 33 / 11 / 6 / 125; 2019->2020: 53 / 9 / 3 / 102; 2020->2021: 30 / 0 / 0 / 359; 2021->2022: 28 / 0 / 0 / 467; 2022->2023: 25 / 0 / 0 / 132; 2023->2024: 80 / 9 / 9 / 249

With the strict level event (blank->value only) and the commissioning-date-year rule, 2,000+ (level only / commissioning only / both / neither): 2016->2017: 0 / 0 / 0 / 40; 2017->2018: 5 / 5 / 0 / 41; 2018->2019: 3 / 0 / 0 / 19; 2019->2020: 7 / 0 / 0 / 29; 2020->2021: 5 / 2 / 1 / 68; 2021->2022: 3 / 1 / 3 / 67; 2022->2023: 3 / 0 / 1 / 21; 2023->2024: 3 / 3 / 5 / 38

Transitions involving the other codes, 2,000+ (Non->other code / other code->Oui / Oui->other code): 2016->2017: 0 / 0 / 0; 2017->2018: 0 / 0 / 0; 2018->2019: 0 / 0 / 0; 2019->2020: 0 / 0 / 0; 2020->2021: 0 / 0 / 0; 2021->2022: 0 / 1 / 0; 2022->2023: 0 / 0 / 0; 2023->2024: 0 / 0 / 0

### Agglomeration performance conformity (col 20)

| pair | all: Non->Oui | all: Oui->Non | 2,000+: plants in both | 2,000+: Non->Oui | 2,000+: Oui->Non | 2,000+ Non->Oui coinciding with: level only / commissioning only / both / neither |
|---|---|---|---|---|---|---|
| 2016->2017 | 603 | 733 | 3,843 | 233 | 300 | 7 / 1 / 0 / 225 |
| 2017->2018 | 621 | 1,065 | 3,873 | 260 | 246 | 12 / 15 / 2 / 231 |
| 2018->2019 | 600 | 558 | 2,883 | 184 | 246 | 9 / 27 / 1 / 147 |
| 2019->2020 | 668 | 660 | 2,941 | 254 | 179 | 27 / 40 / 4 / 183 |
| 2020->2021 | 776 | 1,505 | 4,004 | 253 | 300 | 14 / 0 / 0 / 239 |
| 2021->2022 | 1,117 | 1,343 | 4,032 | 320 | 343 | 15 / 0 / 0 / 305 |
| 2022->2023 | 1,827 | 2,620 | 4,034 | 192 | 685 | 12 / 0 / 0 / 180 |
| 2023->2024 | 1,773 | 1,393 | 4,001 | 406 | 380 | 30 / 7 / 1 / 368 |
| 2018->2020 (skip) | 1,130 | 899 | 3,892 | 324 | 280 |  |

Same coincidence, all plants (level only / commissioning only / both / neither): 2016->2017: 19 / 3 / 0 / 581; 2017->2018: 32 / 42 / 6 / 541; 2018->2019: 54 / 60 / 9 / 477; 2019->2020: 77 / 52 / 6 / 533; 2020->2021: 35 / 0 / 0 / 741; 2021->2022: 38 / 0 / 0 / 1079; 2022->2023: 73 / 0 / 0 / 1754; 2023->2024: 101 / 32 / 5 / 1635

With the strict level event (blank->value only) and the commissioning-date-year rule, 2,000+ (level only / commissioning only / both / neither): 2016->2017: 7 / 4 / 0 / 222; 2017->2018: 6 / 6 / 0 / 248; 2018->2019: 5 / 2 / 0 / 177; 2019->2020: 11 / 0 / 0 / 243; 2020->2021: 2 / 4 / 1 / 246; 2021->2022: 3 / 5 / 3 / 309; 2022->2023: 2 / 2 / 0 / 188; 2023->2024: 5 / 7 / 1 / 393

Transitions involving the other codes, 2,000+ (Non->other code / other code->Oui / Oui->other code): 2016->2017: 1 / 3 / 5; 2017->2018: 40 / 4 / 39; 2018->2019: 5 / 2 / 13; 2019->2020: 28 / 11 / 9; 2020->2021: 45 / 20 / 24; 2021->2022: 2 / 28 / 4; 2022->2023: 138 / 4 / 18; 2023->2024: 5 / 9 / 4

### Agglomeration equipment conformity (col 19)

| pair | all: Non->Oui | all: Oui->Non | 2,000+: plants in both | 2,000+: Non->Oui | 2,000+: Oui->Non | 2,000+ Non->Oui coinciding with: level only / commissioning only / both / neither |
|---|---|---|---|---|---|---|
| 2016->2017 | 172 | 234 | 3,843 | 36 | 79 | 0 / 0 / 0 / 36 |
| 2017->2018 | 232 | 316 | 3,873 | 54 | 61 | 4 / 5 / 3 / 42 |
| 2018->2019 | 175 | 130 | 2,883 | 17 | 43 | 1 / 1 / 0 / 15 |
| 2019->2020 | 167 | 137 | 2,941 | 27 | 39 | 6 / 4 / 0 / 17 |
| 2020->2021 | 415 | 352 | 4,004 | 80 | 111 | 10 / 0 / 0 / 70 |
| 2021->2022 | 509 | 405 | 4,032 | 66 | 94 | 9 / 0 / 0 / 57 |
| 2022->2023 | 177 | 435 | 4,034 | 38 | 115 | 5 / 0 / 0 / 33 |
| 2023->2024 | 361 | 326 | 4,001 | 54 | 87 | 8 / 2 / 3 / 41 |
| 2018->2020 (skip) | 371 | 340 | 3,892 | 46 | 89 |  |

Same coincidence, all plants (level only / commissioning only / both / neither): 2016->2017: 12 / 6 / 2 / 152; 2017->2018: 31 / 21 / 7 / 173; 2018->2019: 32 / 13 / 6 / 124; 2019->2020: 52 / 10 / 3 / 102; 2020->2021: 30 / 0 / 0 / 385; 2021->2022: 29 / 0 / 0 / 480; 2022->2023: 26 / 0 / 0 / 151; 2023->2024: 80 / 9 / 9 / 263

With the strict level event (blank->value only) and the commissioning-date-year rule, 2,000+ (level only / commissioning only / both / neither): 2016->2017: 0 / 0 / 0 / 36; 2017->2018: 5 / 5 / 0 / 44; 2018->2019: 1 / 0 / 0 / 16; 2019->2020: 4 / 0 / 0 / 23; 2020->2021: 5 / 5 / 1 / 69; 2021->2022: 3 / 2 / 3 / 58; 2022->2023: 3 / 0 / 1 / 34; 2023->2024: 3 / 4 / 5 / 42

Transitions involving the other codes, 2,000+ (Non->other code / other code->Oui / Oui->other code): 2016->2017: 0 / 0 / 0; 2017->2018: 0 / 0 / 0; 2018->2019: 0 / 0 / 0; 2019->2020: 0 / 0 / 0; 2020->2021: 0 / 0 / 0; 2021->2022: 0 / 0 / 0; 2022->2023: 0 / 0 / 0; 2023->2024: 0 / 0 / 0

## 5. Dates

### Commissioning dates (col 33) of plants first appearing in each export (2016 = the whole starting stock)

| export | plants first appearing | on 1 Jan | on 31 Dec | blank | sentinel/unparsable | dated after export year | commissioning years y-3..y (year:n) |
|---|---|---|---|---|---|---|---|
| 2016 | 21,474 | 6,766 | 4,588 | 0 | 12 | 3 | 2013:562, 2014:549, 2015:445, 2016:254, 2017:3 |
| 2017 | 511 | 183 | 35 | 0 | 3 | 1 | 2014:16, 2015:28, 2016:64, 2017:191, 2018:1 |
| 2018 | 563 | 203 | 33 | 0 | 0 | 16 | 2015:25, 2016:18, 2017:48, 2018:270, 2019:16 |
| 2019 | 511 | 200 | 30 | 0 | 0 | 14 | 2016:18, 2017:21, 2018:48, 2019:163, 2020:3, 2021:7, 2022:4 |
| 2020 | 702 | 421 | 12 | 0 | 0 | 6 | 2017:11, 2018:35, 2019:118, 2020:418, 2021:2, 2022:2, 2023:2 |
| 2021 | 457 | 288 | 6 | 0 | 0 | 3 | 2018:1, 2019:5, 2020:24, 2021:406, 2022:2, 2023:1 |
| 2022 | 257 | 146 | 3 | 0 | 0 | 2 | 2019:2, 2020:2, 2021:20, 2022:225, 2023:2 |
| 2023 | 292 | 160 | 17 | 0 | 0 | 0 | 2020:1, 2021:5, 2022:13, 2023:258 |
| 2024 | 378 | 190 | 14 | 0 | 0 | 2 | 2021:14, 2022:8, 2023:14, 2024:262, 2025:2 |

Years between commissioning year and the export of first appearance (capped at 10; -1 = dated after the export year):

| lag | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|---|---|---|---|---|
| -1 | 3 | 1 | 16 | 14 | 6 | 3 | 2 | 0 | 2 |
| 0 | 254 | 191 | 270 | 163 | 418 | 406 | 225 | 258 | 262 |
| 1 | 445 | 64 | 48 | 48 | 118 | 24 | 20 | 13 | 14 |
| 2 | 549 | 28 | 18 | 21 | 35 | 5 | 2 | 5 | 8 |
| 3 | 562 | 16 | 25 | 18 | 11 | 1 | 2 | 1 | 14 |
| 4 | 573 | 25 | 20 | 20 | 8 | 2 | 0 | 1 | 4 |
| 5 | 647 | 15 | 19 | 17 | 10 | 2 | 0 | 0 | 6 |
| 6 | 616 | 19 | 17 | 17 | 8 | 4 | 1 | 1 | 2 |
| 7 | 735 | 15 | 9 | 9 | 7 | 5 | 1 | 2 | 0 |
| 8 | 924 | 15 | 9 | 17 | 11 | 0 | 0 | 0 | 1 |
| 9 | 1118 | 7 | 7 | 6 | 5 | 1 | 1 | 0 | 2 |
| 10 | 15036 | 112 | 105 | 161 | 65 | 4 | 3 | 11 | 63 |

Month of commissioning date for first-appearing plants (excluding 1 Jan and 31 Dec, which are shown above):

| month | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|---|---|---|---|---|
| 1 | 495 | 12 | 26 | 15 | 11 | 8 | 5 | 15 | 11 |
| 2 | 477 | 14 | 16 | 12 | 18 | 11 | 3 | 10 | 11 |
| 3 | 637 | 22 | 16 | 22 | 15 | 17 | 9 | 8 | 11 |
| 4 | 665 | 30 | 18 | 26 | 10 | 13 | 12 | 10 | 14 |
| 5 | 728 | 18 | 24 | 18 | 17 | 13 | 10 | 11 | 13 |
| 6 | 1970 | 40 | 76 | 46 | 46 | 17 | 10 | 10 | 21 |
| 7 | 1209 | 46 | 37 | 45 | 39 | 16 | 13 | 13 | 20 |
| 8 | 516 | 18 | 15 | 12 | 10 | 4 | 6 | 1 | 8 |
| 9 | 924 | 26 | 20 | 18 | 32 | 13 | 12 | 5 | 18 |
| 10 | 949 | 23 | 26 | 26 | 21 | 16 | 8 | 9 | 19 |
| 11 | 731 | 14 | 19 | 19 | 27 | 16 | 8 | 9 | 14 |
| 12 | 805 | 27 | 34 | 22 | 23 | 19 | 12 | 14 | 14 |

Most common days of the year (day-of-year: n), first-appearing plants: 2016: 1:6766, 365:3494, 366:1095, 152:968; 2017: 1:183, 365:25, 182:23, 152:20; 2018: 1:203, 181:36, 365:26, 152:18; 2019: 1:200, 152:31, 182:22, 365:20; 2020: 1:421, 152:14, 182:14, 183:12; 2021: 1:288, 274:10, 244:9, 182:9; 2022: 1:146, 182:7, 152:6, 335:5; 2023: 1:160, 365:16, 182:8, 2:6; 2024: 1:190, 365:7, 244:7, 366:7

All plants of each export: placeholder-looking dates

| export | plants | 2006-01-01 | any 1 Jan | sentinel (1899-12-30, 1900-01-01) |
|---|---|---|---|---|
| 2016 | 21,474 | 877 | 6,778 | 12 |
| 2017 | 21,702 | 859 | 6,853 | 15 |
| 2018 | 22,008 | 795 | 7,063 | 14 |
| 2019 | 16,654 | 509 | 5,099 | 13 |
| 2020 | 22,340 | 716 | 7,337 | 14 |
| 2021 | 22,622 | 710 | 7,558 | 14 |
| 2022 | 22,727 | 705 | 7,645 | 14 |
| 2023 | 22,842 | 700 | 7,737 | 14 |
| 2024 | 23,024 | 695 | 7,806 | 14 |

Commissioning year of all plants in the 2024 export, by decade (FILE): 
pre-1950: 5, 1950s: 28, 1960s: 145, 1970s: 1,342, 1980s: 2,787, 1990s: 4,483, 2000s: 7,332, 2010s: 5,053, 2020s: 1,835; 2015-2025 by year: 2015:495, 2016:365, 2017:289, 2018:360, 2019:340, 2020:480, 2021:462, 2022:282, 2023:305, 2024:298, 2025:8

### Closure dates (col 34) and status

| export | blank | sentinel | real date | real closure date year: n | plant status col 32 | agglomeration status col 10 |
|---|---|---|---|---|---|---|
| 2016 | 0 | 21403 | 71 | 2009:16, 2011:2, 2012:1, 2013:1, 2014:4, 2015:1, 2016:18, 2017:28 | {"En service": 21465, "Hors servic": 8, "En projet": 1} | {"En activité": 21474} |
| 2017 | 0 | 21607 | 95 | 2009:18, 2010:1, 2011:3, 2012:1, 2013:1, 2014:4, 2015:1, 2016:19, 2017:20, 2018:27 | {"En service": 21700, "En projet": 2} | {"En activité": 21699, "Close": 3} |
| 2018 | 22008 | 0 | 0 |  | {"En service": 22008} | {"En activité": 22008} |
| 2019 | 16654 | 0 | 0 |  | {"En service": 16654} | {"En activité": 16654} |
| 2020 | 22340 | 0 | 0 |  | {"En service": 22340} | {"En activité": 22340} |
| 2021 | 22622 | 0 | 0 |  | {"En service": 22622} | {"En activité": 22622} |
| 2022 | 22727 | 0 | 0 |  | {"En service": 22727} | {"En activité": 22726, "Close": 1} |
| 2023 | 22842 | 0 | 0 |  | {"En service": 22842} | {"En activité": 22820, "En projet": 22} |
| 2024 | 23024 | 0 | 0 |  | {"En service": 23024} | {"En activité": 22989, "En projet": 32, "Close": 2, "Supprimée": 1} |

### Entries and exits between consecutive exports (plant codes)

| pair | in first only | in second only | exits whose name + INSEE match exactly one entrant | exits with a real closure date |
|---|---|---|---|---|
| 2016->2017 | 283 | 511 | 90 | 12 |
| 2017->2018 | 267 | 573 | 112 | 4 |
| 2018->2019 | 5,885 | 531 | 177 | 0 |
| 2019->2020 | 175 | 5,861 | 0 | 0 |
| 2020->2021 | 194 | 476 | 5 | 0 |
| 2021->2022 | 168 | 273 | 1 | 0 |
| 2022->2023 | 195 | 310 | 1 | 0 |
| 2023->2024 | 215 | 397 | 44 | 0 |

### Commissioning date changing between exports (same plant code)

| pair | plants in both | value->other value | blank->value | value->blank | size of change | direction | from a 1 Jan | to a 1 Jan | involving 2006-01-01 |
|---|---|---|---|---|---|---|---|---|---|
| 2016->2017 | 21,191 | 146 | 0 | 0 | {"<=365d": 23, ">365d": 121, "<=31d": 2} | {"later": 103, "earlier": 43} | 50 | 52 | 7 |
| 2017->2018 | 21,435 | 1275 | 0 | 0 | {">365d": 380, "<=31d": 413, "<=365d": 482} | {"later": 470, "earlier": 805} | 284 | 382 | 85 |
| 2018->2019 | 16,123 | 1071 | 0 | 1 | {">365d": 403, "<=365d": 497, "<=31d": 171} | {"later": 374, "earlier": 697} | 281 | 319 | 55 |
| 2019->2020 | 16,479 | 1 | 0 | 0 | {">365d": 1} | {"earlier": 1} | 1 | 1 | 0 |
| 2020->2021 | 22,146 | 1 | 0 | 0 | {">365d": 1} | {"later": 1} | 1 | 1 | 0 |
| 2021->2022 | 22,454 | 0 | 0 | 0 | {} | {} | 0 | 0 | 0 |
| 2022->2023 | 22,532 | 10 | 0 | 0 | {"<=365d": 4, ">365d": 5, "<=31d": 1} | {"later": 8, "earlier": 2} | 2 | 1 | 0 |
| 2023->2024 | 22,627 | 433 | 0 | 0 | {">365d": 165, "<=365d": 187, "<=31d": 81} | {"earlier": 238, "later": 195} | 134 | 102 | 9 |
| 2018->2020 | 21,110 | 1157 | 0 | 0 | {">365d": 468, "<=365d": 516, "<=31d": 173} | {"later": 441, "earlier": 716} | 317 | 348 | 58 |

Whole period: 24,407 plant codes in at least two exports; 3,002 of them carry two or more distinct non-blank commissioning dates (of 25,145 codes in total).

### Record dates (vintage of the export)

Year of "Date de mise à jour agglo" (col 23) by export: 2016: 2017:21474; 2017: 2018:21701, 2017:1; 2018: 2019:22008; 2019: 2024:16525, 2022:75, 2023:54; 2020: 2024:22218, 2023:84, 2022:38; 2021: 2024:22557, 2023:60, 2022:5; 2022: 2024:22726, 2023:1; 2023: 2024:22842; 2024: 2025:23024

Commissioning date equal to the conformity-with-required-treatment date (cols 56 / 59 / 62), by export (bio / N / P): 2016: 11363 / 226 / 248; 2017: 11386 / 213 / 233; 2018: 10783 / 222 / 236; 2019: 7731 / 216 / 215; 2020: 10842 / 266 / 278; 2021: 10996 / 273 / 284; 2022: 11074 / 272 / 284; 2023: 11071 / 271 / 283; 2024: 10708 / 265 / 279

## 6. Deadlines and designation dates

Fields that record a regulatory date (FILE): required-treatment deadline for biological (55), nitrogen (58), phosphorus (61), and the date the requirement was met (56, 59, 62); sensitive-zone order dates for nitrogen (103) and phosphorus (105); date collection brought into conformity (27); in the 169 layout also the date of validation of the rain-time criterion (149). There is no field for a formal notice (mise en demeure), no deadline attached to a size class (col 16 is a band only), and no first-non-compliance date.

Non-blank counts by export (all plants / size band 2,000+):

| field | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|---|---|---|---|---|
| deadline_required_bio_col55 | 21,320 / 3,877 | 21,557 / 3,933 | 21,789 / 3,984 | 16,429 / 2,860 | 22,078 / 3,923 | 22,414 / 3,977 | 22,536 / 3,978 | 22,607 / 3,954 | 22,777 / 3,975 |
| deadline_required_N_col58 | 762 / 760 | 720 / 719 | 792 / 791 | 662 / 662 | 779 / 779 | 786 / 786 | 787 / 787 | 787 / 787 | 784 / 784 |
| deadline_required_P_col61 | 876 / 873 | 825 / 824 | 896 / 896 | 723 / 723 | 888 / 888 | 894 / 894 | 896 / 896 | 897 / 897 | 897 / 897 |
| conformity_date_bio_col56 | 20,711 / 3,824 | 20,902 / 3,887 | 21,174 / 3,946 | 16,525 / 2,881 | 22,205 / 3,977 | 22,504 / 4,035 | 22,639 / 4,041 | 22,499 / 3,991 | 22,648 / 4,033 |
| conformity_date_N_col59 | 760 / 758 | 716 / 715 | 777 / 775 | 687 / 687 | 827 / 827 | 837 / 837 | 834 / 834 | 814 / 814 | 848 / 847 |
| conformity_date_P_col62 | 874 / 871 | 821 / 820 | 886 / 884 | 757 / 757 | 950 / 950 | 958 / 958 | 956 / 956 | 936 / 936 | 960 / 959 |
| sensitive_zone_order_N_col103 | 12,621 / 2,396 | 13,131 / 2,496 | 13,305 / 2,538 | 11,642 / 2,200 | 14,289 / 2,627 | 14,313 / 2,639 | 14,319 / 2,625 | 14,304 / 2,619 | 14,332 / 2,626 |
| sensitive_zone_order_P_col105 | 15,793 / 2,795 | 15,819 / 2,831 | 16,042 / 2,896 | 13,979 / 2,409 | 17,475 / 3,012 | 17,502 / 3,030 | 17,519 / 3,017 | 17,499 / 3,014 | 17,526 / 3,027 |
| collection_conformity_date_col27 | 19,411 / 3,888 | 19,397 / 3,930 | 19,775 / 3,988 | 14,893 / 2,962 | 19,596 / 4,036 | 19,580 / 4,052 | 19,566 / 4,054 | 4,009 / 4,009 | 4,025 / 4,025 |
| rain_time_criterion_validation_date_col149_169layout |  |  |  |  |  |  |  | 22,842 / 4,036 | 1,144 / 1,041 |
| authorisation_date_col53 | 3,759 / 1,352 | 3,963 / 1,412 | 4,181 / 1,488 | 3,319 / 1,143 | 4,348 / 1,559 | 4,371 / 1,570 | 4,383 / 1,573 | 4,392 / 1,570 | 4,362 / 1,574 |

deadline_required_bio_col55, 2024 export, year of the date (years before 2000 pooled by decade): 1990s:132, 2000:663, 2005:21108; blank-like/unparsable values: {'0000-00-00': 874}; later than export year: 0

deadline_required_N_col58, 2024 export, year of the date (years before 2000 pooled by decade): 1990s:96, 2006:6, 2013:641, 2017:18, 2024:23; blank-like/unparsable values: {}; later than export year: 0

deadline_required_P_col61, 2024 export, year of the date (years before 2000 pooled by decade): 1990s:144, 2006:9, 2013:641, 2017:68, 2024:35; blank-like/unparsable values: {}; later than export year: 0

sensitive_zone_order_N_col103, 2024 export, year of the date (years before 2000 pooled by decade): 1990s:1177, 2006:12243, 2010:65, 2017:769, 2019:78; blank-like/unparsable values: {}; later than export year: 0

sensitive_zone_order_P_col105, 2024 export, year of the date (years before 2000 pooled by decade): 1990s:7400, 2006:7657, 2010:1956, 2017:435, 2019:78; blank-like/unparsable values: {}; later than export year: 0

Deadline year minus zone-order year (capped at -5 and 15), plants with both dates:

* N_2016: n=657; -5:226, 4:99, 7:332

* N_2020: n=779; 4:96, 7:666, 15:17

* N_2024: n=784; 4:96, 7:671, 15:17

* P_2016: n=734; -5:224, 4:214, 7:295, 14:1

* P_2020: n=888; 4:145, 7:583, 14:33, 15:127

* P_2024: n=897; 4:144, 7:585, 14:34, 15:134

Changes of the deadline or order date between consecutive exports (same plant; same / blank->value / value->blank / value->other value):

| field | 2016->2017 | 2017->2018 | 2018->2019 | 2019->2020 | 2020->2021 | 2021->2022 | 2022->2023 | 2023->2024 |
|---|---|---|---|---|---|---|---|---|
| bio_55 | 20246/20/4/921 | 14614/13/71/6737 | 5678/126/205/10114 | 16455/21/1/2 | 22089/53/1/3 | 22421/24/8/1 | 22443/15/60/14 | 22032/85/79/431 |
| N_58 | 21070/10/51/60 | 21079/83/12/261 | 16092/7/22/2 | 16475/3/1/0 | 22140/6/0/0 | 22451/3/0/0 | 22528/3/1/0 | 22592/16/19/0 |
| P_61 | 21009/11/61/110 | 21007/86/17/325 | 16079/8/21/15 | 16476/3/0/0 | 22141/5/0/0 | 22450/4/0/0 | 22526/5/1/0 | 22588/20/19/0 |
| zone_N_103 | 20661/493/17/20 | 21296/129/9/1 | 15526/569/15/13 | 16479/0/0/0 | 22146/0/0/0 | 22454/0/0/0 | 22530/1/1/0 | 22604/20/3/0 |
| zone_P_105 | 21141/29/20/1 | 21269/154/8/4 | 15180/799/25/119 | 16479/0/0/0 | 22146/0/0/0 | 22454/0/0/0 | 22530/1/1/0 | 22597/22/5/3 |

## 7. Measured-performance fields

No field holds a yearly effluent concentration, a removal yield, or a number of self-monitoring samples (header keyword scan of both layouts, JSON `q7_header_keyword_scan`; the only "mesure" field is col 120 "number of years of measurement", a storm-overflow field). Performance is recorded as Oui/Non conformity codes (cols 70-74), as a flow/load description (cols 46-49) and, in the 169 layout, as annual flux and volume fields. Counts of non-blank (and of non-blank and non-zero) values; the unit is the one printed in the portal dictionary (shown even where it looks mis-assigned: col 114 "m3" for a percentage, cols 154-155 "kg DBO5" for a count; cols 121-122 hold Oui/Non text although the headers say m3). Col 47 is headed "Débit de référence" in 2016-17 and "Percentile95" from 2018. Nothing else about the values is reported.

Non-blank / non-blank and non-zero, all rows:

| col | header | unit | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 46 | Capacité nominale en Kg de DBO5 | kg DBO5 | 21,474 / 19,068 | 21,702 / 21,587 | 22,008 / 21,857 | 16,655 / 16,551 | 22,340 / 22,241 | 22,622 / 22,530 | 22,727 / 22,640 | 22,842 / 22,751 | 23,024 / 22,914 |
| 47 | Percentile95 calculé en m3/j | m³/j | 21,474 / 20,441 | 21,702 / 20,566 | 22,008 / 7,972 | 16,655 / 8,318 | 22,340 / 11,467 | 22,622 / 12,552 | 22,727 / 13,186 | 22,842 / 7,129 | 23,024 / 7,332 |
| 48 | Charge maximale entrante (EH) | EH | 21,474 / 19,759 | 21,702 / 19,384 | 22,008 / 17,944 | 16,655 / 14,476 | 22,340 / 19,343 | 22,622 / 19,135 | 22,727 / 19,863 | 22,842 / 19,516 | 23,024 / 16,800 |
| 49 | Débit entrant en m3/j | m³/j | 21,474 / 16,526 | 21,702 / 13,067 | 22,008 / 13,399 | 16,655 / 12,032 | 22,340 / 16,617 | 22,622 / 16,585 | 22,727 / 17,072 | 22,842 / 17,187 | 23,024 / 15,569 |
| 111 | Percentile95 calculé en m3/j | m³/j |  |  |  |  |  |  |  | 22,842 / 7,129 | 23,024 / 7,332 |
| 112 | Nombre d’année MAX d’évaluation du percentile95 | année(s) |  |  |  |  |  |  |  | 22,842 / 7,216 | 23,024 / 7,437 |
| 113 | Flux moyen annuel DBO5 (kg de DBO5) | kg DBO5 |  |  |  |  |  |  |  | 22,842 / 470 | 23,024 / 486 |
| 114 | % volume déversé (m³) sur 5 ans | m³ |  |  |  |  |  |  |  | 2,093 / 909 | 2,013 / 1,000 |
| 116 | % flux déversé (kg de DBO5) sur 5 ans | kg DBO5 |  |  |  |  |  |  |  | 2,050 / 867 | 2,032 / 951 |
| 118 | Nb de DO avec un déversement ≥ 20 j/an | Sans unité |  |  |  |  |  |  |  | 3,317 / 686 | 3,334 / 704 |
| 120 | Nombre d’année de mesure | année(s) |  |  |  |  |  |  |  | 3,999 / 1,111 | 4,512 / 1,079 |
| 123 | Volume moyen annuel des eaux usées traitées (m³) | m³ |  |  |  |  |  |  |  | 22,838 / 13,252 | 23,024 / 12,948 |
| 124 | Volume de réutilisation des eaux usées traitées au A8 (m³) | m³ |  |  |  |  |  |  |  | 22,842 / 0 | 23,024 / 6 |
| 125 | Volume de réutilisation des eaux usées traitées par usage AG | m³ |  |  |  |  |  |  |  | 22,842 / 0 | 23,024 / 6 |
| 126 | Volume de réutilisation des eaux usées traitées par usage AR | m³ |  |  |  |  |  |  |  | 22,842 / 0 | 23,024 / 2 |
| 127 | Volume de réutilisation des eaux usées traitées par usage GO | m³ |  |  |  |  |  |  |  | 22,842 / 0 | 23,024 / 2 |
| 128 | Volume de réutilisation des eaux usées traitées par usage IN | m³ |  |  |  |  |  |  |  | 22,842 / 0 | 23,024 / 0 |
| 129 | Volume de réutilisation des eaux usées traitées par usage NA | m³ |  |  |  |  |  |  |  | 22,842 / 0 | 23,024 / 0 |
| 130 | Volume de réutilisation des eaux usées traitées par usage AU | m³ |  |  |  |  |  |  |  | 22,842 / 0 | 23,024 / 3 |
| 154 | Nombre de TP ≥ 120 Kg de DBO5 | kg DBO5 |  |  |  |  |  |  |  | 22,813 / 464 | 22,829 / 471 |
| 155 | Nombre de TP < 120  Kg de DBO5 | kg DBO5 |  |  |  |  |  |  |  | 22,813 / 745 | 22,829 / 837 |

Rows with the plant performance conformity codes filled with Oui/Non (excluding blank, Inc, N/A), cols 70 (BOD5), 71 (COD), 72 (NGL), 73 (PT), 74 (overall): 2016: 3,909/3,907/761/870/20,782; 2017: 3,950/3,948/768/881/21,075; 2018: 15,643/15,612/780/880/16,420; 2019: 10,814/10,806/684/743/14,381; 2020: 13,980/13,965/820/928/20,156; 2021: 16,936/16,937/780/892/18,648; 2022: 14,701/14,701/844/956/22,719; 2023: 18,088/18,061/3,863/4,610/19,427; 2024: 18,872/18,915/3,148/3,576/22,330

Coordinates and receiving-water fields (plants with a value): plant_xy_nonblank: 2016:21,245, 2017:21,410, 2018:21,731, 2019:16,625, 2020:22,265, 2021:22,546, 2022:22,642, 2023:22,742, 2024:22,921; plant_latlon_nonblank: 2016:20,981, 2017:21,245, 2018:21,585, 2019:16,560, 2020:22,189, 2021:22,470, 2022:22,567, 2023:22,667, 2024:22,869; discharge_xy_nonblank: 2016:20,592, 2017:20,706, 2018:20,986, 2019:16,363, 2020:21,862, 2021:21,942, 2022:21,994, 2023:22,016, 2024:22,116; discharge_latlon_nonblank: 2016:19,573, 2017:19,565, 2018:20,216, 2019:15,866, 2020:21,364, 2021:21,446, 2022:21,499, 2023:21,525, 2024:21,633; receiving_name_nonblank: 2016:21,474, 2017:21,702, 2018:22,008, 2019:16,654, 2020:22,340, 2021:22,622, 2022:22,727, 2023:22,842, 2024:23,005; water_body_code_nonblank: 2016:18,978, 2017:19,443, 2018:20,008, 2019:15,763, 2020:20,956, 2021:20,971, 2022:20,961, 2023:20,942, 2024:21,007

## 8. The 2019 file

Rows: 2018 22,008, 2019 16,655, 2020 22,340. Plant codes in the 2018-2020 union: 23,238; present in 2019: 16,654; missing from 2019: 6,590 (of which in both 2018 and 2020: 5,156; in 2018 only: 729; in 2020 only: 705). Codes in 2019 but in neither 2018 nor 2020: 6. Shortfall of rows against 2018: 5,353, against 2020: 5,685.

By size band (band from the 2020 row, else 2018):

| band | universe (2018 or 2020) | present in 2019 | missing | coverage |
|---|---|---|---|---|
| 10000-100000 | 1,208 | 859 | 349 | 0.7111 |
| 200-2000 | 10,926 | 7,746 | 3,180 | 0.709 |
| 2000-10000 | 2,724 | 1,959 | 765 | 0.7192 |
| <200 | 8,178 | 5,929 | 2,249 | 0.725 |
| >=100000 | 202 | 155 | 47 | 0.7673 |

By basin (Rhône-Méditerranée and Corse merged, because 2016-2018 files use one combined label and 2019+ files split them):

| basin | universe (2018 or 2020) | present in 2019 | missing | coverage |
|---|---|---|---|---|
| ADOUR-GARONNE | 4,528 | 4,257 | 271 | 0.9402 |
| ARTOIS-PICARDIE | 581 | 553 | 28 | 0.9518 |
| GUADELOUPE | 138 | 125 | 13 | 0.9058 |
| GUYANE | 57 | 57 | 0 | 1.0 |
| LOIRE-BRETAGNE | 7,653 | 7,363 | 290 | 0.9621 |
| MARTINIQUE | 150 | 143 | 7 | 0.9533 |
| MAYOTTE | 92 | 72 | 20 | 0.7826 |
| REUNION | 16 | 16 | 0 | 1.0 |
| RHIN-MEUSE | 1,066 | 990 | 76 | 0.9287 |
| RHONE-MEDITERRANEE-CORSE | 5,990 | 235 | 5,755 | 0.0392 |
| SEINE-NORMANDIE | 2,967 | 2,837 | 130 | 0.9562 |

By basin label as in the reference row (2020 labels split Corse from Rhône-Méditerranée; 2018-only plants keep the combined label):

| basin label | universe (2018 or 2020) | present in 2019 | missing | coverage |
|---|---|---|---|---|
| ADOUR-GARONNE | 4,528 | 4,257 | 271 | 0.9402 |
| ARTOIS-PICARDIE | 581 | 553 | 28 | 0.9518 |
| CORSE | 248 | 229 | 19 | 0.9234 |
| GUADELOUPE | 138 | 125 | 13 | 0.9058 |
| GUYANE | 57 | 57 | 0 | 1.0 |
| LOIRE-BRETAGNE | 7,653 | 7,363 | 290 | 0.9621 |
| MARTINIQUE | 150 | 143 | 7 | 0.9533 |
| MAYOTTE | 92 | 72 | 20 | 0.7826 |
| REUNION | 16 | 16 | 0 | 1.0 |
| RHIN-MEUSE | 1,066 | 990 | 76 | 0.9287 |
| RHONE-MEDITERRANEE | 5,496 | 0 | 5,496 | 0.0 |
| RHONE-MEDITERRANEE-CORSE | 246 | 6 | 240 | 0.0244 |
| SEINE-NORMANDIE | 2,967 | 2,837 | 130 | 0.9562 |

Basin labels present in the 2019 file: {"ADOUR-GARONNE": 4257, "LOIRE-BRETAGNE": 7369, "SEINE-NORMANDIE": 2837, "CORSE": 235, "RHIN-MEUSE": 990, "GUADELOUPE": 125, "ARTOIS-PICARDIE": 553, "GUYANE": 57, "MARTINIQUE": 143, "MAYOTTE": 72, "REUNION": 16}

Basin x size (2,000 PE and more / below):

| basin | size | universe (2018 or 2020) | present in 2019 | missing | coverage |
|---|---|---|---|---|
| ADOUR-GARONNE | <2000 | 3,948 | 3,705 | 243 | 0.9384 |
| ADOUR-GARONNE | >=2000 | 580 | 552 | 28 | 0.9517 |
| ARTOIS-PICARDIE | <2000 | 315 | 295 | 20 | 0.9365 |
| ARTOIS-PICARDIE | >=2000 | 266 | 258 | 8 | 0.9699 |
| GUADELOUPE | <2000 | 104 | 94 | 10 | 0.9038 |
| GUADELOUPE | >=2000 | 34 | 31 | 3 | 0.9118 |
| GUYANE | <2000 | 16 | 16 | 0 | 1.0 |
| GUYANE | >=2000 | 41 | 41 | 0 | 1.0 |
| LOIRE-BRETAGNE | <2000 | 6,636 | 6,364 | 272 | 0.959 |
| LOIRE-BRETAGNE | >=2000 | 1,017 | 999 | 18 | 0.9823 |
| MARTINIQUE | <2000 | 93 | 87 | 6 | 0.9355 |
| MARTINIQUE | >=2000 | 57 | 56 | 1 | 0.9825 |
| MAYOTTE | <2000 | 20 | 10 | 10 | 0.5 |
| MAYOTTE | >=2000 | 72 | 62 | 10 | 0.8611 |
| REUNION | >=2000 | 16 | 16 | 0 | 1.0 |
| RHIN-MEUSE | <2000 | 801 | 731 | 70 | 0.9126 |
| RHIN-MEUSE | >=2000 | 265 | 259 | 6 | 0.9774 |
| RHONE-MEDITERRANEE-CORSE | <2000 | 4,868 | 191 | 4,677 | 0.0392 |
| RHONE-MEDITERRANEE-CORSE | >=2000 | 1,122 | 44 | 1,078 | 0.0392 |
| SEINE-NORMANDIE | <2000 | 2,303 | 2,182 | 121 | 0.9475 |
| SEINE-NORMANDIE | >=2000 | 664 | 655 | 9 | 0.9864 |

By region:

| region | universe (2018 or 2020) | present in 2019 | missing | coverage |
|---|---|---|---|---|
| AUVERGNE-RHONE-ALPES | 4,492 | 2,355 | 2,137 | 0.5243 |
| BOURGOGNE-FRANCHE-COMTE | 2,243 | 807 | 1,436 | 0.3598 |
| BRETAGNE | 1,165 | 1,118 | 47 | 0.9597 |
| CENTRE-VAL DE LOIRE | 1,276 | 1,244 | 32 | 0.9749 |
| CORSE | 274 | 235 | 39 | 0.8577 |
| GRAND-EST | 1,616 | 1,480 | 136 | 0.9158 |
| GUADELOUPE | 135 | 124 | 11 | 0.9185 |
| GUYANE | 57 | 57 | 0 | 1.0 |
| HAUTS-DE-FRANCE | 872 | 821 | 51 | 0.9415 |
| ILE-DE-FRANCE | 519 | 496 | 23 | 0.9557 |
| MARTINIQUE | 150 | 143 | 7 | 0.9533 |
| MAYOTTE | 92 | 72 | 20 | 0.7826 |
| NORMANDIE | 1,132 | 1,078 | 54 | 0.9523 |
| NOUVELLE-AQUITAINE | 3,184 | 3,030 | 154 | 0.9516 |
| OCCITANIE | 3,346 | 1,977 | 1,369 | 0.5909 |
| OUTRE-MERS | 3 | 1 | 2 | 0.3333 |
| PAYS DE LA LOIRE | 1,645 | 1,594 | 51 | 0.969 |
| PROVENCE-ALPES-COTE D'AZUR | 1,021 | 0 | 1,021 | 0.0 |
| REUNION | 16 | 16 | 0 | 1.0 |

Departments: 99 in the union; 16 with no plant in 2019; 4 with full coverage; departments with coverage below 50%: 01 (0 of 536), 04 (0 of 256), 05 (0 of 144), 06 (0 of 164), 07 (17 of 357), 11 (63 of 457), 13 (0 of 122), 21 (60 of 180), 25 (0 of 319), 26 (0 of 324), 30 (4 of 303), 34 (14 of 366), 38 (0 of 291), 39 (0 of 271), 66 (0 of 180), 69 (40 of 198), 70 (0 of 265), 71 (220 of 627), 73 (0 of 171), 74 (0 of 142), 83 (0 of 149), 84 (0 of 186), 90 (0 of 19), 978 (1 of 5)

## 9. What is not in the files (FILE: header scan, both layouts)

* No effluent concentration, removal yield or number-of-samples field; no date of last works or of a treatment upgrade (only col 91, a record-modification date, and the date of conformity with the required treatment, cols 56/59/62); no formal notice or size-class deadline; no predecessor/successor plant link; no water-quality values; no first-non-compliance date.
* The dictionary documents no code list or order of the treatment levels; meaning of blank levels, "Inc", "Enc", "N/A" is not defined (NOT VERIFIED).
* Whether each yearly file is a contemporaneous snapshot or a later re-extraction is not stated; the agglomeration update dates (section 5) show 2016 files carry 2017 dates, 2019-2022 files carry 2024 dates and 2023-24 files carry 2025 dates.
