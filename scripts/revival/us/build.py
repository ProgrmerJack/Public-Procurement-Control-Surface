# Build analysis dataset from base-award parquet files (competed base awards only)
import duckdb
d = '/home/user/zdata/us'
c = duckdb.connect(); c.execute(f"SET threads=4; SET memory_limit='10GB'; SET temp_directory='{d}/duckdb_tmp'; SET preserve_insertion_order=false")
c.execute(f"""
COPY (SELECT * FROM (SELECT
 contract_award_unique_key, try_cast(action_date_fiscal_year AS INT) fy, action_date, awarding_agency_code, awarding_agency_name,
 awarding_sub_agency_code, awarding_office_code, award_or_idv_flag, award_type_code, idv_type_code, type_of_contract_pricing_code,
 extent_competed_code, solicitation_procedures_code, type_of_set_aside_code, fair_opportunity_limited_sources_code,
 commercial_item_acquisition_procedures_code, product_or_service_code psc, substr(product_or_service_code,1,4) psc4, naics_code,
 substr(naics_code,1,4) naics4, substr(naics_code,1,2) naics2, recovered_materials_sustainability_code rms, epa_designated_product_code epa,
 try_cast(number_of_offers_received AS DOUBLE) offers,
 try_cast(base_and_all_options_value AS DOUBLE) v_all0, try_cast(base_and_exercised_options_value AS DOUBLE) v_ex0,
 try_cast(federal_action_obligation AS DOUBLE) obl0, try_cast(potential_total_value_of_award AS DOUBLE) v_all_T,
 try_cast(current_total_value_of_award AS DOUBLE) v_ex_T, try_cast(total_dollars_obligated AS DOUBLE) obl_T,
 try_cast(period_of_performance_current_end_date AS DATE) end_cur, try_cast(period_of_performance_potential_end_date AS DATE) end_pot,
 transaction_number
 FROM read_parquet('{d}/parquet/*.parquet')
 WHERE extent_competed_code IN ('A','D','F','CDO'))
 WHERE award_type_code IN ('B','D') OR award_or_idv_flag='IDV' OR v_all0 >= 25000
 QUALIFY row_number() OVER (PARTITION BY contract_award_unique_key ORDER BY action_date, transaction_number) = 1
) TO '{d}/us_base_awards_competed.parquet' (FORMAT parquet, COMPRESSION zstd)""")
print(c.execute(f"""select fy, case when award_type_code in ('B','D') then 'standalone' when award_or_idv_flag='IDV' then 'idv' else 'order' end t,
 count(*) n, sum((v_all0>=250000)::int) n250 from '{d}/us_base_awards_competed.parquet' group by all order by 2,1""").fetchall())
print(c.execute(f"select count(*) from read_parquet('{d}/parquet/*.parquet')").fetchall())
