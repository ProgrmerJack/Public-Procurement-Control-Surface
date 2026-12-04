"""R43 — What makes an EU procurement "green"? Text audit of a random sample of 600 green-flagged eForms awards
(R23 frame, green == 1; sample seed 2), coded independently by two blind model coders (NOT human coders) with the
codebook results/revival/R43_GREEN_TEXT_CODEBOOK.md (B binding environmental requirement / P procedural or generic /
S social only / N no usable text). Committed before any code was read.
Primary (descriptive, decidable: half-width ~4 pp at n = 600): share of green-flagged awards per adjudicated code, with
Wilson 95% intervals; breakdown by country and by contract type (supplies / services / works).
Agreement: raw and Cohen's kappa. Adjudication: where coders disagree, the code given by the coder with the higher stated
confidence is used; ties go to the more conservative code (order N > S > P > B, i.e. B only if both or the confident
coder say B). Both codings are kept.
Exploratory only (underpowered; decidability ratio < 2, reported as such): single tender, winner != lowest, log
premium by code, within country (OLS with country FE).
Inputs: $ZD/eforms_text/{c1,c2}/codes.csv, $ZD/eforms_text/item_key.csv, $ZD/eforms_pivot_frame.parquet.
Output: results/revival/r43_green_text_audit.json"""
import os, json
from pathlib import Path
import numpy as np, pandas as pd, pyfixest as pf
ZD = os.environ["ZD"]; OUT = Path(__file__).resolve().parents[2]/"results"/"revival"
k = pd.read_csv(f"{ZD}/eforms_text/item_key.csv")
c1 = pd.read_csv(f"{ZD}/eforms_text/c1/codes.csv"); c2 = pd.read_csv(f"{ZD}/eforms_text/c2/codes.csv")
for c in (c1, c2): c["code"] = c.code.astype(str).str.strip().str.upper().str[0]
m = k.merge(c1[["item", "code", "confidence"]], on="item").merge(c2[["item", "code", "confidence"]], on="item", suffixes=("_1", "_2"))
cats = ["B", "P", "S", "N"]
po = (m.code_1 == m.code_2).mean(); p1 = m.code_1.value_counts(normalize=True); p2 = m.code_2.value_counts(normalize=True)
pe = sum(p1.get(c, 0)*p2.get(c, 0) for c in cats); kappa = (po - pe)/(1 - pe)
rank = {"high": 3, "medium": 2, "low": 1}; cons = {"N": 4, "S": 3, "P": 2, "B": 1}
def adj(r):
    if r.code_1 == r.code_2: return r.code_1
    a, b = rank.get(str(r.confidence_1).lower(), 0), rank.get(str(r.confidence_2).lower(), 0)
    if a != b: return r.code_1 if a > b else r.code_2
    return max([r.code_1, r.code_2], key=lambda c: cons.get(c, 0))
m["code"] = m.apply(adj, axis=1)
def wilson(x, n, z=1.96):
    p = x/n; d = 1 + z*z/n; c = (p + z*z/(2*n))/d; h = z*np.sqrt(p*(1-p)/n + z*z/(4*n*n))/d; return [round(100*(c-h), 1), round(100*(c+h), 1)]
n = len(m); R = {"n": int(n), "raw_agreement_pct": round(100*po, 1), "cohen_kappa": round(float(kappa), 3),
                 "confusion": pd.crosstab(m.code_1, m.code_2).to_dict(),
                 "share_pct": {c: {"pct": round(100*(m.code == c).mean(), 1), "ci95": wilson((m.code == c).sum(), n)} for c in cats}}
f = pd.read_parquet(f"{ZD}/eforms_pivot_frame.parquet").merge(m[["pub", "code"]], on="pub")
R["share_binding_by_country"] = f.groupby("country").agg(n=("code", "size"), B=("code", lambda x: round(100*(x == "B").mean(), 1))).query("n >= 15").to_dict("index")
f["B"] = (f.code == "B").astype(int); f["single"] = (f.tenders == 1).astype(int)
ex = {}
for y in ["single", "non_lowest", "prem"]:
    t = pf.feols(f"{y} ~ B | cty", data=f, vcov="hetero").tidy().loc["B"]; ex[y] = {"b": round(float(t.Estimate), 4), "se": round(float(t["Std. Error"]), 4)}
R["exploratory_binding_vs_other_green"] = ex; R["exploratory_note"] = "underpowered (decidability < 2); not a finding"
m.to_csv(f"{ZD}/eforms_text/adjudicated.csv", index=False)
json.dump(R, open(OUT/"r43_green_text_audit.json", "w"), indent=1, default=str); print(json.dumps(R, indent=1, default=str))
