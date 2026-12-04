"""Shared Swedish treatment construction for R18b (gate) and R19 (analysis).
Maps TED legacy buyers to kommunkod:
  (1) every 10-digit org nr in the buyer field (multi-buyer notices -> each listed municipality), via orgnr_kommun_map.csv;
  (2) name-only buyers (mostly 2012-2016, "<name>|<town>"): "<X>[s] kommun" / "<X>[s] stad" / "region gotland" matched to
      Kolada municipality titles; joint bodies ("gemensam nämnd", kommunalförbund, Upphandlingscenter) excluded.
      "göteborgs stads upphandlings ab" (the city's procurement company) -> 1480, consistent with the org-nr map's manual fix.
eForms 2024: notice-level single bid = min tenders == 1 using BT-760 'tenders' (fallback 't-esubm'); any CPV in the food set;
buyer ids mapped on their first 10 digits."""
import re, json, glob
import duckdb, pandas as pd

def kolada_names(kd):
    m = json.load(open(f"{kd}/municipalities.json"))["values"]
    return {x["title"].lower(): x["id"] for x in m if x.get("type") == "K"}

def name_to_kod(name, names):
    n = (name or "").split("|")[0].split(";")[0].strip().lower()
    if not n or re.search(r"gemensam nämnd|kommunalförbund|upphandlingscenter|förbund", n): return None
    if n.startswith("göteborgs stads upphandlings"): return "1480"
    if n.startswith("region gotland"): return "0980"
    m = re.match(r"^(.+?) (kommun|stad)\b", n)
    if not m: return None
    x = m.group(1)
    for cand in (x, x[:-1] if x.endswith("s") else None):
        if cand and cand in names: return names[cand]
    return None

def ted_awards(ted, cond, org2k, names):
    t = duckdb.sql(f"""select buyer, "year"::int yr, (n_offers=1)::int sb from '{ted}'
        where country='SE' and n_offers between 1 and 200 and {cond}""").df()
    rows = []
    for b, yr, sb in zip(t.buyer.fillna(""), t.yr, t.sb):
        orgs = [o.replace("-", "") for o in re.findall(r"\d{6}-?\d{4}", b)]
        ks = {org2k[o] for o in orgs if o in org2k} if orgs else ({name_to_kod(b, names)} - {None})
        rows += [(k, yr, sb) for k in ks]
    return pd.DataFrame(rows, columns=["m", "yr", "sb"])

def eforms_food_2024(ef, org2k):
    rows = []
    for fn in sorted(glob.glob(f"{ef}/2024-*.jsonl")):
        for line in open(fn):
            x = json.loads(line)
            if not (x.get("dispatch-date", "")[:4] == "2024" and "BT-759-LotResult" in x): continue
            if not any(c.startswith(("15", "553", "555")) for c in x.get("classification-cpv") or []): continue
            ks = {org2k.get(re.sub(r"[^0-9]", "", str(b))[:10]) for b in x.get("buyer-identifier") or []} - {None}
            types, vals = x.get("BT-760-LotResult") or [], x.get("BT-759-LotResult") or []
            if len(types) != len(vals): continue
            tv = [int(float(v)) for t, v in zip(types, vals) if t == "tenders"] or \
                 [int(float(v)) for t, v in zip(types, vals) if t == "t-esubm"]
            tv = [v for v in tv if 1 <= v <= 200]
            if tv: rows += [(k, 2024, int(min(tv) == 1)) for k in ks]
    return pd.DataFrame(rows, columns=["m", "yr", "sb"])

def coverage(aw):
    """single-bid municipalities and award rows by year (reported in outputs)."""
    g = aw.groupby("yr").agg(rows=("sb", "size"), sb_rows=("sb", "sum"))
    g["sb_munis"] = aw[aw.sb == 1].groupby("yr").m.nunique()
    return {int(k): {c: int(v) for c, v in r.items()} for k, r in g.fillna(0).iterrows()}
