"""R4 build: official TED CSV award files (data.europa.eu, 2012-2023) -> parquet + award-level analysis file with
multilingual green-award-criteria detection. Env: TEDCSV_DIR (zips/parquets), SCRATCH (temp extraction)."""
import duckdb, zipfile, os, sys
X=os.environ.get('SCRATCH','/tmp/tedcsv_x'); D=os.environ.get('TEDCSV_DIR','tedcsv'); os.makedirs(X,exist_ok=True)
COLS="ID_NOTICE_CAN,YEAR,DT_DISPATCH,XSD_VERSION,CANCELLED,CAE_NAME,CAE_NATIONALID,CAE_TOWN,ISO_COUNTRY_CODE,CAE_TYPE,MAIN_ACTIVITY,B_AWARDED_BY_CENTRAL_BODY,TYPE_OF_CONTRACT,B_FRA_AGREEMENT,B_DYN_PURCH_SYST,CPV,ADDITIONAL_CPVS,LOTS_NUMBER,VALUE_EURO,B_EU_FUNDS,TOP_TYPE,B_ACCELERATED,CRIT_CODE,CRIT_PRICE_WEIGHT,CRIT_CRITERIA,CRIT_WEIGHTS,B_ELECTRONIC_AUCTION,ID_AWARD,ID_LOT_AWARDED,INFO_ON_NON_AWARD,B_AWARDED_TO_A_GROUP,WIN_NAME,WIN_NATIONALID,WIN_COUNTRY_CODE,B_CONTRACTOR_SME,TITLE,NUMBER_OFFERS,NUMBER_TENDERS_SME,NUMBER_TENDERS_OTHER_EU,NUMBER_TENDERS_NON_EU,NUMBER_OFFERS_ELECTR,AWARD_EST_VALUE_EURO,AWARD_VALUE_EURO,B_SUBCONTRACTED,DT_AWARD"
con=duckdb.connect(); con.sql("SET preserve_insertion_order=false")
for y in range(2012,2024):
    out=f'{D}/can_{y}.parquet'
    if os.path.exists(out): continue
    z=zipfile.ZipFile(f'{D}/can_{y}.zip'); n=z.namelist()[0]; z.extract(n,X); p=f'{X}/{n}'
    con.sql(f"""copy (select {COLS} from read_csv('{p}', all_varchar=true, header=true, quote='"', escape='"', ignore_errors=true, max_line_size=10000000, strict_mode=false))
               to '{out}' (format parquet, compression zstd)""")
    os.remove(p); print(y, con.sql(f"select count(*) from '{out}'").fetchall(), flush=True)

# ---- analysis file ----
import duckdb, re, os
D=os.environ.get('TEDCSV_DIR','tedcsv')
GREEN = [r'environment', r'ecolog', r'co2', r'carbon', r'greenhouse', r'emission', r'energy[- ]?(efficien|consum|perform)', r'life[- ]?cycle', r'sustainab', r'eco[- ]?label', r'green',
 r'ambiental', r'medio ?ambient', r'sostenib', r'ciclo de vida', r'emisi', r'huella de carbono',  # es
 r'ambientale', r'ambientali', r'criteri ambientali', r'\bcam\b', r'ciclo di vita', r'impatto ambient', r'emissioni', r'risparmio energetic', # it
 r'environnement', r'[ée]cologi', r'd[ée]veloppement durable', r'cycle de vie', r'empreinte carbone', r'performance [ée]nerg', # fr
 r'umwelt', r'nachhaltig', r'lebenszyklus', r'energieeffiz', r'emission', r'klima', # de
 r'milieu', r'duurza', r'levenscyclus', # nl
 r'milj[öø]', r'h[åa]llbar', r'b[æa]redygtig', r'ymp[äa]rist[öo]', r'kest[äa]v[äa]', r'hiilijalanj', # nordic
 r'[śs]rodowisk', r'ekologi', r'emisj', r'cyklu [żz]ycia', r'efektywno[śs][ćc] energ', # pl
 r'[žz]ivotn[íé]ho? prost[řr]ed', r'[žz]ivotn[ée] prostred', r'emis[ií]', r'energetick[áa] n[áa]ro[čc]n', # cz/sk
 r'k[öo]rnyezet', r'energiahat[ée]kony', # hu
 r'protec[țt]ia mediului', r'impact(ul)? asupra mediului', r'de mediu', r'eficien[țt][ăa] energetic', # ro
 r'okolj', r'okoli[šs]', r'energetsk[ae] u[čc]inkovit', # sl/hr
 r'околн', r'екологи', r'περιβαλλ', r'οικολογ', r'aplinkos', r'vides', r'keskkonna', r'energiat[õo]hus', # bg el lt lv et
 r'ambienta', r'sustentab', r'efici[êe]ncia energ'] # pt
PAT = '(' + '|'.join(GREEN) + ')'
con = duckdb.connect()
con.sql(f"""copy (
 select ID_NOTICE_CAN nid, try_cast(YEAR as int) as "year", ISO_COUNTRY_CODE country, CPV cpv8, try_cast(substr(CPV,1,2) as int) cpv2,
  coalesce(nullif(trim(CAE_NATIONALID),''), lower(trim(CAE_NAME))||'|'||lower(coalesce(CAE_TOWN,''))) buyer,
  CAE_TYPE cae_type, TYPE_OF_CONTRACT nature, TOP_TYPE proc, B_FRA_AGREEMENT='Y' framework, B_EU_FUNDS='Y' eu_funds,
  CRIT_CODE crit, try_cast(CRIT_PRICE_WEIGHT as double) price_w,
  CRIT_CRITERIA is not null and length(CRIT_CRITERIA)>3 has_crit_txt,
  regexp_matches(lower(coalesce(CRIT_CRITERIA,'')), '{PAT}') green_crit,
  regexp_matches(lower(coalesce(TITLE,'')), '{PAT}') green_title,
  try_cast(NUMBER_OFFERS as int) n_offers, try_cast(NUMBER_TENDERS_SME as int) n_sme, try_cast(NUMBER_TENDERS_OTHER_EU as int) n_foreign,
  try_cast(AWARD_EST_VALUE_EURO as double) est_value, try_cast(AWARD_VALUE_EURO as double) award_value, try_cast(VALUE_EURO as double) notice_value,
  B_CONTRACTOR_SME='Y' win_sme, WIN_COUNTRY_CODE win_country, lower(trim(WIN_NAME)) win_name, WIN_NATIONALID win_id, B_ELECTRONIC_AUCTION='Y' eauction,
  try_cast(LOTS_NUMBER as int) lots
 from '{D}/can_*.parquet' where coalesce(CANCELLED,'0')='0'
) to '{D}/ted_awards_2012_2023.parquet' (format parquet, compression zstd)""")
print(con.sql(f"""select year, count(*) n, avg(green_crit::int) green_all, avg(case when has_crit_txt then green_crit::int end) green_among_txt,
  avg(case when crit='M' then green_crit::int end) green_among_meat from '{D}/ted_awards_2012_2023.parquet' group by 1 order by 1""").df().round(3).to_string())
print(con.sql(f"""select country, avg(case when has_crit_txt then green_crit::int end) g, count(*) n from '{D}/ted_awards_2012_2023.parquet' where year>=2019 group by 1 having n>20000 order by g desc""").df().round(3).to_string())
