"""R16 — (a) STRINGENCY: environmental share of award-criteria weights (TED CSV CRIT_CRITERIA/CRIT_WEIGHTS, 2012-23, MEAT awards)
-> single bid, log bidders, price (award/estimate), within buyer and buyer x CPV4; (b) TEETH: env weight -> winner is a
registry-green firm (EMAS / EU Ecolabel / SBTi) or a lower-emitting EU ETS operator; (c) Lithuania mandate chain, price step.
Env: TEDCSV_DIR, REGISTRY. Output results/revival/r16_stringency_and_teeth.json"""
import os, re, json, warnings
from pathlib import Path
import duckdb, numpy as np, pandas as pd, pyfixest as pf
warnings.filterwarnings("ignore")
ROOT = Path(__file__).resolve().parents[2]; OUT = ROOT/"results"/"revival"; TD = os.environ.get("TEDCSV_DIR", "tedcsv"); REG = os.environ.get("REGISTRY")
src = open(Path(__file__).parent/"r4_build_ted_csv.py").read(); GREEN = eval(src.split("GREEN = ")[1].split("\nPAT")[0]); PAT = "(" + "|".join(GREEN) + ")"
MIX = r"(techn|quali|valeur|valore|calidad|qualit|wert|kwalit|jakoś|kvalit|min[őo]s|calit|kakov|kvalitet|laatu)"
con = duckdb.connect(); con.sql("SET preserve_insertion_order=false")
con.sql(f"""create table c as select row_number() over () rid, try_cast(YEAR as int) yr, ISO_COUNTRY_CODE country, CPV cpv8,
  coalesce(nullif(trim(CAE_NATIONALID),''), lower(trim(CAE_NAME))||'|'||lower(coalesce(CAE_TOWN,''))) buyer, TOP_TYPE proc,
  try_cast(NUMBER_OFFERS as int) n_offers, try_cast(AWARD_EST_VALUE_EURO as double) est, try_cast(AWARD_VALUE_EURO as double) awd,
  B_FRA_AGREEMENT='Y' fw, WIN_NAME win_name, CRIT_CRITERIA, CRIT_WEIGHTS from '{TD}/can_*.parquet' where coalesce(CANCELLED,'0')='0' and CRIT_CODE='M'
  and CRIT_CRITERIA is not null and CRIT_WEIGHTS is not null and ISO_COUNTRY_CODE<>'UK'""")
W = "try_cast(regexp_extract(replace(w,',','.'),'([0-9]+(\\.[0-9]+)?)',1) as double)"
con.sql(f"""create table e as with x as (select rid, unnest(string_split(CRIT_CRITERIA,'---')) nm, unnest(string_split(CRIT_WEIGHTS,'---')) w from c
  where len(string_split(CRIT_CRITERIA,'---'))=len(string_split(CRIT_WEIGHTS,'---')))
  select rid, sum({W}) wtot, sum(case when regexp_matches(lower(nm),'{PAT}') then {W} else 0 end) wenv,
  sum(case when regexp_matches(lower(nm),'{PAT}') and not regexp_matches(lower(nm),'{MIX}') then {W} else 0 end) wpure from x group by rid""")
d = con.sql("""select c.* exclude (CRIT_CRITERIA, CRIT_WEIGHTS), wenv/wtot env_share, wpure/wtot env_share_pure, substr(cpv8,1,4) cpv4
  from c join e using(rid) where wtot>0 and wenv/wtot<=1 and n_offers between 1 and 200 and not coalesce(fw,false)""").df()
d["sb"] = (d.n_offers == 1).astype(float); d["lnb"] = np.log(d.n_offers); d["envc"] = 100*d.env_share
BINS = [-0.001, 0, 0.05, 0.10, 0.20, 0.30, 1.0]; LAB = ["0", "0-5", "5-10", "10-20", "20-30", ">30"]
d["bin"] = pd.cut(d.env_share, BINS, labels=LAB).astype(str); d["binp"] = pd.cut(d.env_share_pure, BINS, labels=LAB).astype(str)
d["vb"] = pd.qcut(np.log(d.est.clip(lower=1e3)), 10, labels=False, duplicates="drop").fillna(-1).astype(int)
d["ccy"] = d.country+"_"+d.cpv4+"_"+d.yr.astype(str); d["bc"] = d.buyer+"_"+d.cpv4
ok = (d.est >= 1e4) & (d.awd >= 1e3) & (d.awd != d.est); d["r"] = np.where(ok, np.log(d.awd/d.est), np.nan); d.loc[d.r.abs() > np.log(5), "r"] = np.nan
def tid(m): return {i: {"b": round(r.Estimate, 5), "se": round(r["Std. Error"], 5), "p": round(r["Pr(>|t|)"], 4)} for i, r in m.tidy().iterrows()} | {"N": int(m._N)}
R = {"N_MEAT_awards": len(d), "share_with_env_criterion": round(float((d.env_share > 0).mean()), 4),
     "env_share_if_env_quantiles": d.loc[d.env_share > 0, "env_share"].quantile([.25, .5, .75, .9]).round(3).to_dict(),
     "bin_counts": d.bin.value_counts().to_dict(), "by_year": d.groupby("yr").apply(lambda e: {"any_env": round(float((e.env_share > 0).mean()), 4),
     "share_if_env": round(float(e.loc[e.env_share > 0, "env_share"].mean()), 4)}).to_dict(), "stringency": {}}
for y in ["sb", "lnb", "r"]:
    sub = d.dropna(subset=[y]); R["stringency"][y] = {}
    for nm, fe in [("buyer", "ccy + proc + vb + buyer"), ("buyer_x_cpv4", "ccy + proc + vb + bc")]:
        R["stringency"][y][nm] = {"bins": tid(pf.feols(f"{y} ~ i(bin, ref='0') | {fe}", data=sub, vcov={"CRV1": "buyer"})),
                                  "per_10pp": tid(pf.feols(f"{y} ~ envc | {fe}", data=sub, vcov={"CRV1": "buyer"}))}
R["stringency"]["sb_pure_env_bins"] = tid(pf.feols("sb ~ i(binp, ref='0') | ccy + proc + vb + buyer", data=d, vcov={"CRV1": "buyer"}))
LEGAL = re.compile(r"\b(GMBH|AG|SE|SA|SPA|SRL|LTD|LIMITED|PLC|BV|NV|OY|OYJ|AB|AS|APS|SP Z OO|SARL|SAS|GROUP|GROUPE|HOLDING|KFT|ZRT|DOO|EOOD|AD|INC|CORP|CO|COMPANY|KG|MBH|SCA|SNC|BT)\b")
norm = lambda s: re.sub(r"\s+", " ", LEGAL.sub(" ", re.sub(r"[^A-Z0-9 ]", " ", str(s).upper()))).strip()
rg = pd.read_csv(REG, usecols=["signal", "name_norm", "extra"])
sets = {k: set(rg[rg.signal.isin(v)].name_norm.dropna()) for k, v in {"green_any": ["EMAS", "EU_Ecolabel", "SBTi"], "emas": ["EMAS"], "ecolabel": ["EU_Ecolabel"], "sbti": ["SBTi"]}.items()}
ets = rg[rg.signal == "EU_ETS"].copy(); ets["e"] = ets.extra.map(lambda x: json.loads(x).get("verified_emissions_latest")); ets["ni"] = ets.extra.map(lambda x: json.loads(x).get("n_installations") or 1)
ets = ets[ets.e.notna() & (ets.e > 0)].groupby("name_norm").agg(e=("e", "sum"), ni=("ni", "sum"))
d["wn"] = d.win_name.fillna("").map(norm)
for k, s in sets.items(): d[k] = d.wn.isin(s).astype(int)
d = d.join(ets, on="wn"); d["lepi"] = np.log(d.e/d.ni); d["envpos"] = (d.env_share > 0).astype(int); d["contested"] = (d.n_offers >= 2).astype(int)
FE = "ccy + proc + vb + buyer"; R["teeth"] = {"base_rates": {k: round(float(d[k].mean()), 5) for k in sets}}
for k in sets:
    R["teeth"][k] = {"bins": tid(pf.feols(f"{k} ~ i(bin, ref='0') | {FE}", data=d, vcov={"CRV1": "buyer"})),
                     "env_x_contested": tid(pf.feols(f"{k} ~ envpos + contested + envpos:contested | {FE}", data=d, vcov={"CRV1": "buyer"}))}
e = d[d.e.notna()]; R["teeth"]["ets_emissions_per_installation"] = {"N": len(e), "firms": int(e.wn.nunique()),
    "envpos": tid(pf.feols("lepi ~ envpos | ccy + proc + vb", data=e, vcov={"CRV1": "wn"})),
    "env_x_contested": tid(pf.feols("lepi ~ envpos + contested + envpos:contested | ccy + proc + vb", data=e, vcov={"CRV1": "wn"}))}
del d, e
l = duckdb.sql(f"""select country, substr(cpv8,1,3) cpv3, "year", n_offers, est_value, award_value, buyer from '{TD}/ted_awards_2012_2023.parquet'
  where n_offers between 1 and 200 and not coalesce(framework,false) and "year">=2016 and country in ('LT','LV','EE','PL','FI','SK','CZ','SI','HR','HU')
  and est_value>=1e4 and award_value>=1e3 and award_value<>est_value""").df()
l["r"] = np.log(l.award_value/l.est_value); l = l[l.r.abs() < np.log(5)]; l["post"] = ((l.year >= 2022) & (l.country == "LT")).astype(int)
l["cy"] = l.cpv3+"_"+l.year.astype(str); l["bc"] = l.buyer+"_"+l.cpv3
R["lithuania_price_step"] = {"note": "few Baltic awards report usable estimates; LT ratios erratic pre-mandate -> price step not identified",
    "vs_LV_EE": tid(pf.feols("r ~ post | bc + cy", data=l[l.country.isin(["LT", "LV", "EE"])], vcov={"CRV1": "buyer"}))["post"],
    "vs_CEE10": tid(pf.feols("r ~ post | bc + cy", data=l, vcov={"CRV1": "buyer"}))["post"]}
json.dump(R, open(OUT/"r16_stringency_and_teeth.json", "w"), indent=1, default=str)
print(json.dumps({"stringency_sb_per10": R["stringency"]["sb"]["buyer"]["per_10pp"], "teeth_base": R["teeth"]["base_rates"], "LT": R["lithuania_price_step"]}, indent=1, default=str))
