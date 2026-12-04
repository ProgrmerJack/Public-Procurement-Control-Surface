# Extract base awards (modification_number all zeros) from USAspending FY archive zip -> parquet
import sys, os, subprocess, duckdb
zp, outdir, tmpdir = sys.argv[1], sys.argv[2], sys.argv[3]
cols = """contract_transaction_unique_key contract_award_unique_key award_id_piid modification_number transaction_number
parent_award_agency_id parent_award_id_piid federal_action_obligation total_dollars_obligated base_and_exercised_options_value
current_total_value_of_award base_and_all_options_value potential_total_value_of_award action_date action_date_fiscal_year
period_of_performance_start_date period_of_performance_current_end_date period_of_performance_potential_end_date solicitation_date
awarding_agency_code awarding_agency_name awarding_sub_agency_code awarding_sub_agency_name awarding_office_code awarding_office_name
recipient_uei recipient_duns award_or_idv_flag award_type_code award_type idv_type_code type_of_idc_code type_of_contract_pricing_code type_of_contract_pricing
action_type_code product_or_service_code naics_code recovered_materials_sustainability_code recovered_materials_sustainability
epa_designated_product_code epa_designated_product extent_competed_code extent_competed solicitation_procedures_code solicitation_procedures
type_of_set_aside_code fair_opportunity_limited_sources_code other_than_full_and_open_competition_code number_of_offers_received
commercial_item_acquisition_procedures_code simplified_procedures_for_certain_commercial_items_code parent_award_type_code
parent_award_single_or_multiple_code multiple_or_single_award_idv_code contracting_officers_determination_of_business_size_code
performance_based_service_acquisition_code undefinitized_action_code purchase_card_as_payment_method_code""".split()
name = os.path.basename(zp).replace('.zip','')
members = subprocess.run(['unzip','-Z1',zp],capture_output=True,text=True,check=True).stdout.split()
con = duckdb.connect(); con.execute("SET threads=3; SET memory_limit='6GB'")
sel = ", ".join(f'"{c}"' for c in cols)
for i,m in enumerate(members):
    tmp = os.path.join(tmpdir, m)
    with open(tmp,'wb') as f: subprocess.run(['unzip','-p',zp,m],stdout=f,check=True)
    out = os.path.join(outdir, f"{name}_{i}.parquet")
    con.execute(f"""COPY (SELECT {sel} FROM read_csv('{tmp}', header=true, all_varchar=true, quote='"', escape='"', max_line_size=20000000, parallel=true)
                 WHERE regexp_matches(coalesce(modification_number,''), '^0+$')) TO '{out}' (FORMAT parquet, COMPRESSION zstd)""")
    n = con.execute(f"select count(*) from '{out}'").fetchone()[0]
    os.remove(tmp); print(m, n, flush=True)
