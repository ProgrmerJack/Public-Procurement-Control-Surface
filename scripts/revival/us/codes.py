import duckdb, json
D='/home/user/zdata/us'
c=duckdb.connect()
r=c.execute(f"""select recovered_materials_sustainability_code code, max_by(recovered_materials_sustainability, length(recovered_materials_sustainability)) d, count(*) n,
 min(action_date_fiscal_year) fy0, max(action_date_fiscal_year) fy1 from '{D}/parquet/*.parquet' where code is not null group by 1 order by 1""").fetchall()
for x in r: print(x)
json.dump({x[0]:x[1] for x in r}, open(f'{D}/rms_codes.json','w'), indent=1)
for col in ['extent_competed_code','extent_competed']:
  print(c.execute(f"select action_date_fiscal_year, {col}, count(*) from '{D}/parquet/*.parquet' group by all order by 1,3 desc").fetchall())
