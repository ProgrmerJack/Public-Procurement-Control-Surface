"""R7 — do green-procurement MANDATES thin competition? Two quasi-experiments on TED award data.
 (A) Italy CAM: Law 221/2015 art.18 (in force 2 Feb 2016) + D.Lgs 50/2016 art.34 made CAM mandatory (50% / 100%; all
     categories 100% from 20 May 2017). Triple difference IT x CAM-CPV x post-2016 vs same CPVs elsewhere.
 (B) Clean Vehicles Directive 2019/1161: national application dates (see Nature_Sustainability_Revival/LEGAL_DATES.md);
     staggered DiD on covered vehicle/service CPVs; stacked clean-control version; placebo vs non-covered vehicles.
Env: TEDCSV_DIR (ted_awards_2012_2023.parquet, can_*.parquet), EFORMS_DIR. Output results/revival/r7_green_mandates.json"""
import os, json, glob, warnings
from pathlib import Path
import duckdb, numpy as np, pandas as pd, pyfixest as pf
warnings.filterwarnings("ignore")
ROOT = Path(__file__).resolve().parents[2]; OUT = ROOT/"results"/"revival"
TD = os.environ.get("TEDCSV_DIR", "tedcsv"); EF = os.environ.get("EFORMS_DIR", "eforms_api")
rng = np.random.default_rng(11); R = {}
def co(m, k): t = m.tidy().loc[k]; return {"b": round(t.Estimate, 5), "se": round(t["Std. Error"], 5), "p": round(t["Pr(>|t|)"], 4), "N": int(m._N)}

# ---------------- (A) Italy CAM ----------------
CAM = {  # categories mandatory by 2016-17 (decree list verified; CPV prefixes from later decrees / nomenclature)
 "furniture": ["391"], "textiles": ["18", "395"], "public_lighting": ["315", "71314100", "71318100", "71323100", "71323200", "50232", "34928500"],
 "office_IT": ["302", "301", "30232", "32550"], "catering_food": ["553", "555", "15"], "windows_doors": ["44221"],
 "energy_services": ["507", "71314", "093"], "vehicles": ["3411", "3413", "34144900", "6017"], "cleaning": ["9091", "3983", "33711900", "33760"],
 "paper": ["30197"], "green_space": ["773", "7721", "7734", "0345", "2444", "45232120"], "urban_waste": ["90511", "90512", "9061"],
 "cartridges": ["30125100", "30192113"], "street_furniture": ["34928400", "37535", "39113300", "39121200", "39110"],
 "construction": ["4521", "4522", "4526", "4531", "4532", "4533", "454", "712"]}
pref = sorted({p for v in CAM.values() for p in v}, key=len, reverse=True)
EU27 = ('IT','FR','ES','DE','PL','PT','AT','BE','NL','CZ','SK','SI','HR','RO','BG','GR','HU','SE','DK','FI','IE','LT','LV','EE','LU','CY','MT')
d = duckdb.sql(f"""select country, "year", cpv8, substr(cpv8,1,5) cpv5, n_offers from '{TD}/ted_awards_2012_2023.parquet'
   where n_offers between 1 and 200 and not coalesce(framework,false) and country in {EU27}""").df()
d["cam"] = d.cpv8.fillna("").map(lambda c: int(c.startswith(tuple(pref)))); d["sb"] = (d.n_offers == 1).astype(float)
c = d.groupby(["country", "cpv5", "year", "cam"]).agg(n=("sb", "size"), sb=("sb", "mean")).reset_index(); del d
c["it"] = (c.country == "IT").astype(int); c["post"] = (c.year >= 2016).astype(int); c["ddd"] = c.it*c.cam*c.post
c["cy"] = c.country+c.year.astype(str); c["sy"] = c.cpv5+c.year.astype(str); c["cs"] = c.country+c.cpv5
F = "sb ~ ddd | cs + cy + sy"
A = {"main": co(pf.feols(F, data=c, weights="n", vcov={"CRV1": "cs"}), "ddd"),
     "drop_2016": co(pf.feols(F, data=c[c.year != 2016], weights="n", vcov={"CRV1": "cs"}), "ddd"),
     "ex_construction": co(pf.feols(F, data=c[~c.cpv5.str.startswith(("45", "71"))], weights="n", vcov={"CRV1": "cs"}), "ddd")}
for y in range(2012, 2024): c[f"e{y}"] = (c.it*c.cam*(c.year == y)).astype(int)
m = pf.feols("sb ~ " + " + ".join(f"e{y}" for y in range(2012, 2024) if y != 2015) + " | cs + cy + sy", data=c, weights="n", vcov={"CRV1": "cs"})
A["event_study_ref2015"] = {i[1:]: {"b": round(r.Estimate, 4), "se": round(r["Std. Error"], 4)} for i, r in m.tidy().iterrows()}
b0 = A["main"]["b"]; pc = {}
for k in sorted(c.country.unique()):
    dd = c.assign(ddd=c.cam*c.post*(c.country == k).astype(int))
    try: pc[k] = pf.feols(F, data=dd, weights="n").coef()["ddd"]
    except Exception: pass
pc = pd.Series(pc); A["placebo_countries"] = {"estimates": pc.round(4).to_dict(), "IT_rank_from_top": int((pc >= b0).sum()), "n": len(pc)}
codes = c.cpv5.unique(); k = int(c[c.cam == 1].cpv5.nunique()); perm = []
for _ in range(300):
    pcs = set(rng.choice(codes, k, replace=False))
    perm.append(pf.feols(F, data=c.assign(ddd=c.cpv5.isin(pcs).astype(int)*c.it*c.post), weights="n").coef()["ddd"])
perm = np.array(perm); A["code_permutation"] = {"p_two_sided": round(float(np.mean(np.abs(perm) >= abs(b0))), 4), "null_sd": round(float(perm.std()), 4)}
R["italy_CAM"] = A; del c

# ---------------- (B) Clean Vehicles Directive ----------------
ON = {'AT':'2021-08','BE':'2022-06','CZ':'2022-12','DE':'2021-08','DK':'2021-09','EE':'2023-04','ES':'2021-11','FI':'2021-08','FR':'2021-11','HR':'2021-08',
      'HU':'2022-10','IE':'2021-08','IT':'2021-12','LU':'2021-11','LV':'2021-09','MT':'2022-02','NL':'2021-11','PL':'2022-01','PT':'2021-11','SE':'2022-06',
      'SI':'2021-08','SK':'2021-08','RO':'2021-08','CY':'2022-06','BG':'2024-01'}
LOWCONF = {'RO', 'CY', 'BG'}
leg = duckdb.sql(f"""select replace(ISO_COUNTRY_CODE,'GR','EL') country, CPV cpv8, try_cast(NUMBER_OFFERS as int) n_offers,
  strftime(coalesce(try_strptime(DT_DISPATCH,'%d/%m/%y'),try_strptime(DT_DISPATCH,'%d-%b-%y')),'%Y-%m') ym,
  regexp_matches(lower(coalesce(CRIT_CRITERIA,'')),'(environment|ecolog|co2|carbon|emission|energy|electric|umwelt|environnement|ambiental|ambientale|milieu|milj|ymp[äa]rist|[śs]rodowisk|k[öo]rnyezet|mediului|okolj|okoli[šs]|elektr)') green
  from '{TD}/can_*.parquet' where coalesce(CANCELLED,'0')='0' and try_cast(YEAR as int)>=2017 and coalesce(B_FRA_AGREEMENT,'N')<>'Y'""").df()
leg = leg[leg.n_offers.between(1, 200)]
cp = {}
for fn in sorted(glob.glob(f"{EF}/*.jsonl")):
    for line in open(fn):
        x = json.loads(line)
        if "BT-759-LotResult" in x: cp[x["publication-number"]] = (x.get("BT-262-Lot") or x.get("classification-cpv") or [None])[0]
ef = pd.read_parquet(f"{EF}/eforms_can.parquet"); ef["cpv8"] = ef.pub.map(cp); ef = ef[ef.n_tenders_min.between(1, 200)]
iso3 = {'AUT':'AT','BEL':'BE','BGR':'BG','HRV':'HR','CYP':'CY','CZE':'CZ','DNK':'DK','EST':'EE','FIN':'FI','FRA':'FR','DEU':'DE','GRC':'EL','HUN':'HU','IRL':'IE',
        'ITA':'IT','LVA':'LV','LTU':'LT','LUX':'LU','MLT':'MT','NLD':'NL','POL':'PL','PRT':'PT','ROU':'RO','SVK':'SK','SVN':'SI','ESP':'ES','SWE':'SE'}
a = pd.concat([leg, pd.DataFrame({"country": ef.country.map(iso3), "cpv8": ef.cpv8, "n_offers": ef.n_tenders_min, "ym": ef.date, "green": ef.green})]).dropna(subset=["ym", "cpv8", "country"])
a = a[a.ym >= "2017-01"]; a["sb"] = (a.n_offers == 1).astype(float); a["cpv5"] = a.cpv8.str[:5]
VEH = ('3411', '3412', '3413', '3414'); SRV = ('60112', '60130', '60140', '90511', '60160', '60161', '64121')
PLAC = ('167', '431', '432', '433', '434', '344', '346', '3415', '3492')
a["cvd"] = a.cpv8.str.startswith(VEH+SRV).astype(int)
B = {"n_covered_awards": int(a.cvd.sum())}
a["hy"] = a.ym.str[:4] + np.where(a.ym.str[5:7].astype(int) <= 6, "H1", "H2")
B["raw_sb_by_halfyear"] = a.assign(g=np.where(a.cvd == 1, "covered", np.where(a.cpv8.str.startswith(PLAC), "noncovered_vehicles_machinery", "other"))) \
    .groupby(["hy", "g"]).sb.mean().unstack(1).round(4).to_dict()
s = a[a.country.isin(ON)].copy()
s["q"] = pd.PeriodIndex(s.ym, freq="M").asfreq("Q").astype(str); mm = pd.PeriodIndex(s.ym, freq="M"); on = pd.PeriodIndex(s.country.map(ON), freq="M")
s["rel"] = (mm.year*12+mm.month) - (on.year*12+on.month); s["post"] = (s.rel >= 6).astype(int)
cc = s.groupby(["country", "cpv5", "q", "cvd"]).agg(n=("sb", "size"), sb=("sb", "mean"), g=("green", "mean"), post=("post", "mean"), rel=("rel", "mean")).reset_index()
cc["tr"] = cc.cvd*cc.post; cc["cq"] = cc.country+cc.q; cc["sq"] = cc.cpv5+cc.q; cc["cs"] = cc.country+cc.cpv5
for nm, sub in [("staggered_all", cc), ("staggered_high_conf", cc[~cc.country.isin(LOWCONF)]), ("staggered_pre_eForms", cc[cc.q <= "2023Q3"])]:
    B[nm] = {y: co(pf.feols(f"{y} ~ tr | cs + cq + sq", data=sub, weights="n", vcov={"CRV1": "country"}), "tr") for y in ["sb", "g"]}
cc["eh"] = np.floor(cc.rel/6).astype(int).clip(-6, 6)
for k in range(-6, 7):
    if k != -1: cc[f"h{k+6}"] = ((cc.eh == k) & (cc.cvd == 1)).astype(int)
m = pf.feols("sb ~ " + " + ".join(f"h{k+6}" for k in range(-6, 7) if k != -1) + " | cs + cq + sq", data=cc, weights="n", vcov={"CRV1": "country"})
B["staggered_event_halfyears"] = {str(int(i[1:])-6): {"b": round(r.Estimate, 4), "se": round(r["Std. Error"], 4)} for i, r in m.tidy().iterrows()}
# stacked clean controls
cc["onq"] = cc.country.map(lambda k: str(pd.Period(ON[k], freq="M").asfreq("Q")+2)); qs = sorted(cc.q.unique()); qi = {q: i for i, q in enumerate(qs)}
cc["qi"] = cc.q.map(qi); cc["oi"] = cc.onq.map(lambda q: qi.get(q, 999)); st = []
for oq in sorted(cc.onq.unique()):
    o = qi.get(oq)
    if o is None: continue
    ctl = cc[cc.oi > o+3]
    if ctl.country.nunique() < 2: continue
    S_ = pd.concat([cc[cc.onq == oq], ctl]); S_ = S_[(S_.qi >= o-8) & (S_.qi <= o+3)].copy(); S_["stk"] = oq; S_["treat"] = (S_.onq == oq).astype(int); st.append(S_)
S = pd.concat(st); S["tr"] = S.treat*S.cvd*(S.qi >= S.stk.map(qi)).astype(int)
S["k"] = S.stk+S.country+S.cpv5; S["kq"] = S.stk+S.country+S.q; S["ks"] = S.stk+S.cpv5+S.q
B["stacked_clean_controls"] = {y: co(pf.feols(f"{y} ~ tr | k + kq + ks", data=S, weights="n", vcov={"CRV1": "country"}), "tr") for y in ["sb", "g"]}
# placebo comparison: covered vs non-covered vehicles/machinery (EU27), post = 2022+
b = a[(a.cvd == 1) | a.cpv8.str.startswith(PLAC)].copy(); b["tr"] = b.cvd*(b.ym >= "2022-01").astype(int); b["ch"] = b.country+b.hy
B["vs_noncovered_vehicles"] = co(pf.feols("sb ~ tr | cpv5 + ch", data=b, vcov={"CRV1": "country"}), "tr")
for h in sorted(b.hy.unique()): b[f"e_{h}"] = ((b.hy == h) & (b.cvd == 1)).astype(int)
m = pf.feols("sb ~ " + " + ".join(f"e_{h}" for h in sorted(b.hy.unique()) if h != "2021H1") + " | cpv5 + ch", data=b, vcov={"CRV1": "country"})
B["vs_noncovered_event_ref2021H1"] = {i[2:]: {"b": round(r.Estimate, 4), "se": round(r["Std. Error"], 4)} for i, r in m.tidy().iterrows()}
R["clean_vehicles_directive"] = B
# pooled mandate estimate (inverse variance; CAM SE from code permutation)
est = [(A["main"]["b"], A["code_permutation"]["null_sd"]), (B["staggered_all"]["sb"]["b"], B["staggered_all"]["sb"]["se"])]
w = np.array([1/s**2 for _, s in est]); pb = float(np.sum(w*np.array([b for b, _ in est]))/w.sum()); pse = float(1/np.sqrt(w.sum()))
R["pooled_mandate_effect_sb"] = {"b": round(pb, 4), "se": round(pse, 4), "ci95": [round(pb-1.96*pse, 4), round(pb+1.96*pse, 4)]}
json.dump(R, open(OUT/"r7_green_mandates.json", "w"), indent=1, default=str)
print(json.dumps({k: R["italy_CAM"][k] for k in ["main", "drop_2016", "ex_construction", "code_permutation"]}, indent=1))
print(json.dumps({k: v for k, v in B.items() if k.startswith(("staggered_all", "staggered_high", "staggered_pre", "stacked", "vs_noncovered_vehicles"))}, indent=1))
print(R["pooled_mandate_effect_sb"])
