"""R45g: coder C (independent retrieval, protocol Amendment 1) against the adjudicated statute codes.
Inputs: research_notes/R45 statute coding/coderC_independent.csv, coderC_sample.csv (part = random | top);
results/revival/r45_statute_codes_adjudicated.csv (r45a); r45_binds_beyond_practice.csv; r45b functions (import).
Output: results/revival/r45_coderC.json
  (a) agreement: % agreement and Cohen's kappa between coder C and the adjudicated codes for in_force_ref, binding_on_buyers,
      env_requirement, numeric; for the 15 random tools, the 10 top tools and all 25; two ways: (i) a missing code counts as 0
      (coder C found no text -> all its codes are 0), (ii) only tools where coder C has text_found = 1. Per-group agreement for
      scope_env and scope_numeric (sets compared order-insensitively, 'all' expanded to the seven groups first). Every tool x field
      that differs is listed with both values.
  (b) substitution: the ICIO central funnel with coder C's codes, scopes and tiers replacing the adjudicated ones for the tools
      where coder C has text_found = 1 (adjudicated codes stay for the rest).
  (c) propagation: from the random tools only, error rates per code (C = 1 where adjudicated = 0; C = 0 where adjudicated = 1) with
      Jeffreys Beta(0.5, 0.5) posteriors; 2,000 draws, seed 45. In each draw every tool's adjudicated binding / env / numeric codes
      (tools with text found, China included) are flipped independently with the drawn probabilities, then nesting is enforced
      (env needs binding; numeric needs env). A flip to 1 for a tool with no scope for that code takes the scope of a random donor
      tool whose adjudicated code is 1 and which has a scope (same draw's RNG); a flip to 0 drops the scope.
      Reported: 2.5 / 50 / 97.5 percentiles of each layer's Gt (ICIO, central settings), excluding / including China / China alone; next to each
      percentile block, the central (adjudicated) Gt and whether it lies inside the 2.5-97.5 range (both compared at 3 decimals).
      Each error rate carries the number of tools it rests on (n_adjudicated_0 for the false-1 rate, n_adjudicated_1 for the false-0 rate).
      The pre-specified propagation (15 random tools; and its text-found-only sensitivity) is unchanged. Added 2026-12-05, labelled post hoc: a second
      propagation with the error rates taken from all 25 coder-C tools (15 random + 10 top-numeric; the top tools are not a random sample, so the rates
      are not unbiased estimates for the frame: they are reported as a stress test, not as the pre-specified uncertainty)."""
import os, sys, json
from pathlib import Path
import numpy as np, pandas as pd
ROOT = Path(__file__).resolve().parents[2]; RES = ROOT/"results"/"revival"; N = ROOT/"research_notes"/"R45 statute coding"
sys.path.insert(0, str(ROOT/"scripts"/"revival"))
import r45b_statute_coverage as cv

FIELDS = ["in_force_ref", "binding_on_buyers", "env_requirement", "numeric"]
SCOPES = ["scope_env", "scope_numeric"]; CODE3 = ["binding_on_buyers", "env_requirement", "numeric"]
N_DRAWS, SEED = 2000, 45

def num(s): return pd.to_numeric(s, errors="coerce")
def gset(x):
    g = cv.parse_groups(x); return set(cv.ALLG) if "all" in g else g     # 'all' expanded before any set comparison
def kappa(a, b):
    a, b = np.asarray(a, int), np.asarray(b, int)
    if len(a) < 2: return None
    po = (a == b).mean(); pe = a.mean()*b.mean() + (1 - a.mean())*(1 - b.mean())
    return round(float((po - pe)/(1 - pe)), 3) if pe < 1 else None      # None: undefined (both coders constant)
def agree_stats(a, b):
    a, b = np.asarray(a, int), np.asarray(b, int)
    return {"n": int(len(a)), "pct_agree": round(100*float((a == b).mean()), 1) if len(a) else None, "kappa": kappa(a, b),
            "n_both_1": int(((a == 1) & (b == 1)).sum()), "n_adjudicated_only_1": int(((a == 1) & (b == 0)).sum()), "n_coderC_only_1": int(((a == 0) & (b == 1)).sum())}

# ---- load, validate, drop NaN keys before merging
C = pd.read_csv(RES/"r45_statute_codes_adjudicated.csv"); C = C[C.tool_id.notna()].set_index("tool_id")
K = pd.read_csv(N/"coderC_independent.csv"); K = K[K.tool_id.notna()]
assert K.tool_id.is_unique, "duplicate tool_id in coderC_independent.csv"
K = K.set_index("tool_id")
SMP = pd.read_csv(N/"coderC_sample.csv"); SMP = SMP[SMP.tool_id.notna()]
assert SMP.tool_id.is_unique and set(SMP.part) == {"random", "top"}, "coderC_sample.csv: bad tool_id or part"
miss = sorted((set(SMP.tool_id) - set(C.index)) | (set(SMP.tool_id) - set(K.index)))
if miss: raise KeyError(f"sample tools missing from the adjudicated codes or coder C file: {miss}")
for c in ["text_found"] + FIELDS: K[c] = num(K[c])
for c in SCOPES: [gset(v) for v in K[c]]; [gset(v) for v in C[c]]        # raises on an unknown group name
PART = SMP.set_index("tool_id").part
parts = {"random": list(SMP.tool_id[SMP.part == "random"]), "top": list(SMP.tool_id[SMP.part == "top"]), "all": list(SMP.tool_id)}
assert (len(parts["random"]), len(parts["top"]), len(parts["all"])) == (15, 10, 25), "sample is not 15 random + 10 top"

def coded(tools, way):
    """tools -> (adjudicated frame, coder C frame) per the way: 'missing_as_0' keeps all tools (C missing -> 0, adjudicated missing -> 0);
    'text_found_only' keeps tools where coder C has text_found = 1."""
    a, k = C.loc[tools].copy(), K.loc[tools].copy()
    if way == "text_found_only":
        keep = k.index[k.text_found == 1]; a, k = a.loc[keep], k.loc[keep]
    for c in FIELDS: a[c] = a[c].fillna(0); k[c] = k[c].fillna(0)
    return a, k

def scope_stats(tools, field, way, population):
    """per-group agreement on the indicator 'group in scope'. population: 'both_code_1' (tools where both coded the layer 1; r45a convention)
    or 'either_code_1' (a code-0 side has the empty set)."""
    code = "env_requirement" if field == "scope_env" else "numeric"
    a, k = coded(tools, way)
    sel = ((a[code] == 1) & (k[code] == 1)) if population == "both_code_1" else ((a[code] == 1) | (k[code] == 1))
    a, k = a[sel], k[sel]
    sa = [gset(x) if c == 1 else set() for x, c in zip(a[field], a[code])]; sk = [gset(x) if c == 1 else set() for x, c in zip(k[field], k[code])]
    out = {"n_tools": int(len(a)), "tools_identical_set": int(sum(x == y for x, y in zip(sa, sk))), "groups": {}}
    for g in sorted(cv.ALLG):
        x = [g in s for s in sa]; y = [g in s for s in sk]
        if sum(x) + sum(y) == 0: continue
        out["groups"][g] = agree_stats(x, y)
    return out

def agreement(tools, way):
    a, k = coded(tools, way); out = {"n_tools": int(len(a)), "codes": {c: agree_stats(a[c], k[c]) for c in FIELDS}}
    out["scope_env"] = {p: scope_stats(tools, "scope_env", way, p) for p in ("both_code_1", "either_code_1")}
    out["scope_numeric"] = {p: scope_stats(tools, "scope_numeric", way, p) for p in ("both_code_1", "either_code_1")}
    return out

R = {"protocol": "R45_STATUTE_CODING_PROTOCOL.md, Amendment 1", "sample": {k: v for k, v in parts.items() if k != "all"},
     "coderC_text_found_0": sorted(K.index[K.text_found == 0].intersection(SMP.tool_id)), "agreement": {}}
for way in ("missing_as_0", "text_found_only"):
    R["agreement"][way] = {p: agreement(t, way) for p, t in parts.items()}

# ---- every tool x field that differs, with both values (coder C found text; scope sets compared with 'all' expanded)
diffs = []
for t in parts["all"]:
    if K.at[t, "text_found"] != 1: continue
    for f in FIELDS:
        a_, k_ = C.at[t, f], K.at[t, f]
        if not (pd.isna(a_) and pd.isna(k_)) and (pd.isna(a_) or pd.isna(k_) or a_ != k_): diffs.append({"tool_id": t, "part": PART[t], "field": f, "adjudicated": None if pd.isna(a_) else int(a_), "coderC": None if pd.isna(k_) else int(k_)})
    for f, code in (("scope_env", "env_requirement"), ("scope_numeric", "numeric")):
        sa = gset(C.at[t, f]) if C.at[t, code] == 1 else set(); sk = gset(K.at[t, f]) if K.at[t, code] == 1 else set()
        if sa != sk: diffs.append({"tool_id": t, "part": PART[t], "field": f, "adjudicated": C.at[t, f] if isinstance(C.at[t, f], str) else None, "coderC": K.at[t, f] if isinstance(K.at[t, f], str) else None,
                                   "only_adjudicated": sorted(sa - sk), "only_coderC": sorted(sk - sa)})
    ta, tk = str(C.at[t, "tiers"]).strip().lower(), str(K.at[t, "tiers"]).strip().lower()
    if ta != tk: diffs.append({"tool_id": t, "part": PART[t], "field": "tiers", "adjudicated": None if ta == "nan" else ta, "coderC": None if tk == "nan" else tk})
R["differences"] = diffs
R["coderC_found_no_text"] = [{"tool_id": t, "part": PART[t], "adjudicated": {f: (None if pd.isna(C.at[t, f]) else int(C.at[t, f])) for f in FIELDS}} for t in parts["all"] if K.at[t, "text_found"] != 1]

# ---- (b) substitution run
BL = RES/"r45_binds_beyond_practice.csv"; beyond = cv.load_verdicts(BL, C.reset_index()) if BL.exists() else None
P = cv.load_P("icio")
def substitute(tools, keep_tiers=False):
    d = C.reset_index().copy(); use = [t for t in tools if K.at[t, "text_found"] == 1]
    for t in use:
        i = d.index[d.tool_id == t]; assert len(i) == 1
        for f in FIELDS: d.loc[i, f] = K.at[t, f]
        for f in SCOPES: d.loc[i, f] = K.at[t, f] if isinstance(K.at[t, f], str) else np.nan
        if not keep_tiers: d.loc[i, "tiers"] = K.at[t, "tiers"] if isinstance(K.at[t, "tiers"], str) else np.nan
    return d, use
central, _, _ = cv.coverage(C.reset_index(), P, beyond=beyond)
R["substitution"] = {"basis": "ICIO, central settings; adjudicated codes replaced by coder C (codes, scopes, tiers) where coder C has text_found = 1", "adjudicated_central": cv.summ(central)}
for lab, tools, kt in [("all_25", parts["all"], False), ("random_only", parts["random"], False), ("top_only", parts["top"], False), ("all_25_keep_adjudicated_tiers", parts["all"], True)]:
    d, use = substitute(tools, kt); res, _, _ = cv.coverage(d, P, beyond=beyond)
    s_ = cv.summ(res); R["substitution"][lab] = {"n_tools_substituted": len(use), "layers": s_,
        "difference_Gt_vs_adjudicated": {l: {k: round(s_[l][k]["Gt"] - R["substitution"]["adjudicated_central"][l][k]["Gt"], 3) for k in s_[l]} for l in s_}}

# ---- (c) propagation of coder-C error rates
def rates(tools, way):
    a, k = coded(tools, way); out = {}
    for c in CODE3:
        n0, n1 = int((a[c] == 0).sum()), int((a[c] == 1).sum())
        k01, k10 = int(((a[c] == 0) & (k[c] == 1)).sum()), int(((a[c] == 1) & (k[c] == 0)).sum())
        out[c] = {"n_tools_false_1_rate": n0, "n_tools_false_0_rate": n1, "n_adjudicated_0": n0, "coderC_1_where_adjudicated_0": k01, "n_adjudicated_1": n1, "coderC_0_where_adjudicated_1": k10,
                  "a01": 0.5 + k01, "b01": 0.5 + n0 - k01, "a10": 0.5 + k10, "b10": 0.5 + n1 - k10,
                  "posterior_mean_false_1": round((0.5 + k01)/(1 + n0), 4), "posterior_mean_false_0": round((0.5 + k10)/(1 + n1), 4)}
    return out

def propagate(way, tools=None, label=None):
    tools = parts["random"] if tools is None else tools
    rt = rates(tools, way)
    base = C.reset_index().copy(); elig = base.index[base.text_found == 1].to_numpy()    # tools with codes (no-text tools stay 0 at every layer)
    code = {c: base.loc[elig, c].fillna(0).astype(int).to_numpy() for c in CODE3}
    scope0 = {"env_requirement": base.loc[elig, "scope_env"].fillna("").astype(str).to_numpy(), "numeric": base.loc[elig, "scope_numeric"].fillna("").astype(str).to_numpy()}
    scope0 = {k: np.array(["" if x.strip().lower() == "nan" else x for x in v], dtype=object) for k, v in scope0.items()}
    donors = {c: np.array([i for i in range(len(elig)) if code[c][i] == 1 and scope0[c][i].strip() != ""]) for c in ("env_requirement", "numeric")}
    rng = np.random.default_rng(SEED); LAYS = cv.LAYERS
    draws = {l: {"excl_china": [], "incl_china": [], "china_alone": []} for l in LAYS}
    for _ in range(N_DRAWS):
        p01 = {c: rng.beta(rt[c]["a01"], rt[c]["b01"]) for c in CODE3}; p10 = {c: rng.beta(rt[c]["a10"], rt[c]["b10"]) for c in CODE3}
        u = {c: rng.random(len(elig)) for c in CODE3}
        new = {c: np.where(code[c] == 1, (u[c] >= p10[c]).astype(int), (u[c] < p01[c]).astype(int)) for c in CODE3}
        sc = {c: scope0[c].copy() for c in ("env_requirement", "numeric")}
        for c in ("env_requirement", "numeric"):
            for i in np.where((code[c] == 0) & (new[c] == 1) & (np.array([s.strip() == "" for s in scope0[c]])))[0]:
                sc[c][i] = scope0[c][rng.choice(donors[c])]                 # donor: a tool whose adjudicated code is 1 and which has a scope
            sc[c][new[c] == 0] = ""                                          # a flip to 0 drops the scope
        new["env_requirement"] = new["env_requirement"]*new["binding_on_buyers"]                # nesting: env needs binding
        new["numeric"] = new["numeric"]*new["env_requirement"]                                  # numeric needs env
        d = base.copy()
        for c in CODE3: d.loc[elig, c] = new[c]
        d.loc[elig, "scope_env"] = sc["env_requirement"]; d.loc[elig, "scope_numeric"] = sc["numeric"]
        res, _, _ = cv.coverage(d, P, beyond=beyond)
        for l in LAYS:
            for k in ("excl_china", "incl_china", "china_alone"): draws[l][k].append(res[l][k]["Gt"])
    pct = {l: {k: {"p2.5": round(float(np.percentile(v, 2.5)), 3), "p50": round(float(np.percentile(v, 50)), 3), "p97.5": round(float(np.percentile(v, 97.5)), 3), "mean": round(float(np.mean(v)), 3)}
               for k, v in draws[l].items()} for l in LAYS}
    for l in LAYS:
        for k in ("excl_china", "incl_china", "china_alone"):
            c_ = central[l][k]["Gt"]; q = pct[l][k]
            q["central_Gt"] = c_; q["central_inside_2.5_97.5"] = bool(q["p2.5"] <= c_ <= q["p97.5"])
    out = {"way": way, "tools_basis": tools, "n_tools_basis": len(tools), "n_draws": N_DRAWS, "seed": SEED, "error_rates": rt, "n_donor_tools": {c: int(len(v)) for c, v in donors.items()},
           "Gt_percentiles": pct, "n_layers_central_outside": {k: int(sum(not pct[l][k]["central_inside_2.5_97.5"] for l in LAYS)) for k in ("excl_china", "incl_china", "china_alone")}}
    if label: out["label"] = label
    return out
R["propagation"] = {"primary_15_random_tools_missing_code_as_0": propagate("missing_as_0", label="pre-specified (protocol Amendment 1): error rates from the 15 random tools"),
                    "sensitivity_random_tools_with_text_found_only": propagate("text_found_only", label="pre-specified sensitivity: 15 random tools, only tools where coder C found text"),
                    "post_hoc_all_25_tools_missing_code_as_0": propagate("missing_as_0", parts["all"], label="POST HOC (added 2026-12-05, not in the protocol): error rates from all 25 coder-C tools (15 random + 10 top-numeric), missing code counted as 0")}
iv = json.load(open(RES/"r45_statute_coverage.json"))["icio"]["interval"]
R["coder_AB_interval_icio_for_comparison"] = {l: {k: iv[l][k] for k in ("Gt", "incl_china_Gt", "china_alone_Gt")} for l in cv.LAYERS}
json.dump(R, open(RES/"r45_coderC.json", "w"), indent=1)

# ---- console summary
for way in R["agreement"]:
    for p in ("random", "top", "all"):
        print(way, p, {c: (v["pct_agree"], v["kappa"], v["n"]) for c, v in R["agreement"][way][p]["codes"].items()})
print("differences:", len(diffs)); [print("  ", d) for d in diffs]
print("C found no text:", R["coderC_found_no_text"])
for lab in ("all_25", "random_only", "top_only", "all_25_keep_adjudicated_tiers"):
    print("substitution", lab, {l: (R["substitution"][lab]["layers"][l]["excl_china"]["Gt"], R["substitution"][lab]["layers"][l]["incl_china"]["Gt"]) for l in cv.LAYERS[:4]})
print("central", {l: (central[l]["Gt"], central[l]["incl_china_Gt"]) for l in cv.LAYERS[:4]})
for k, v in R["propagation"].items():
    print(k, {c: (r["coderC_1_where_adjudicated_0"], r["n_adjudicated_0"], r["posterior_mean_false_1"], r["coderC_0_where_adjudicated_1"], r["n_adjudicated_1"], r["posterior_mean_false_0"]) for c, r in v["error_rates"].items()})
    for l in cv.LAYERS: print("  ", l, "excl", v["Gt_percentiles"][l]["excl_china"], "incl", v["Gt_percentiles"][l]["incl_china"], "china", v["Gt_percentiles"][l]["china_alone"]["central_inside_2.5_97.5"])
