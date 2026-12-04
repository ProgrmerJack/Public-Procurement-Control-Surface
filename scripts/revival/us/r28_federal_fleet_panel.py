"""R28 — Agency x fiscal-year panel from GSA Federal Fleet Report open data (FY2011-FY2025 editions held in $FFR_DIR):
table 5-1 (fuel consumption by agency and fuel, gasoline-gallon equivalents), table 5-3 (inventory by agency and fuel type),
table 5-4 (acquisitions by agency and fuel type). Each edition reports its own fiscal year in the agency tables.
Purpose: second binding case — EO 14057 (Dec 2021) required zero-emission light-duty acquisitions; test whether ZEV
adoption delivered energy change (electricity up, petroleum down) by agency.
Output: $FFR_DIR/../us_ffr_panel/ffr_agency_year.parquet (long: agency, fy, table, column, value)"""
import os, re, glob
import pandas as pd
D = os.environ["FFR_DIR"]; OUTD = os.path.join(os.path.dirname(D.rstrip("/")), "us_ffr_panel"); os.makedirs(OUTD, exist_ok=True)
def fy_of(fn):
    m = re.search(r"(20\d\d)", os.path.basename(fn)); return int(m.group(1))
def read_table(fn, sheet):
    d = pd.read_excel(fn, sheet_name=sheet, header=None)
    hdr = None
    for i in range(min(15, len(d))):
        row = [str(x).strip().lower() for x in d.iloc[i].tolist()]
        if any(r.startswith("department or agency") or r == "agency" or r.startswith("agency name") for r in row): hdr = i; break
    if hdr is None: return None
    cols = [str(x).strip() for x in d.iloc[hdr].tolist()]
    start = hdr + 1
    sub = d.iloc[hdr+1].tolist()
    agi = next(i for i, c in enumerate(cols) if c.lower().startswith(("department or agency", "agency")))
    if pd.isna(sub[agi]) and any(isinstance(x, str) and x.strip() for x in sub):   # two-row header (e.g. ZEV block FY2022-23)
        cols = [str(sb).strip() if isinstance(sb, str) and sb.strip() else c for c, sb in zip(cols, sub)]; start = hdr + 2
    t = d.iloc[start:].copy(); t.columns = cols
    agcol = next(c for c in cols if c.lower().startswith(("department or agency", "agency")))
    t = t[t[agcol].notna()]
    t = t[~t[agcol].astype(str).str.contains(r"^(total|grand total|\*|note|source)", case=False, regex=True)]
    long = t.melt(id_vars=[agcol], var_name="column", value_name="value").rename(columns={agcol: "agency"})
    long["value"] = pd.to_numeric(long.value, errors="coerce")
    long = long[long.column.notna() & (long.column.str.lower() != "nan")]
    long["agency"] = long.agency.astype(str).str.strip().str.replace(r"\s+", " ", regex=True)
    return long.dropna(subset=["value"])
rows = []
for fn in sorted(glob.glob(f"{D}/*")):
    fy = fy_of(fn)
    for sheet, tab in [("5-1", "fuel"), ("5-3", "inventory"), ("5-4", "acquisitions")]:
        try: t = read_table(fn, sheet)
        except Exception as e: print("ERR", os.path.basename(fn), sheet, e); continue
        if t is None: print("no header", os.path.basename(fn), sheet); continue
        t["fy"] = fy; t["table"] = tab; rows.append(t)
p = pd.concat(rows, ignore_index=True)
p.to_parquet(f"{OUTD}/ffr_agency_year.parquet")
print(p.groupby(["table", "fy"]).agency.nunique().unstack(0).to_string())
print(p[p.table == "fuel"].column.value_counts().head(30).to_string())
print(p[p.table == "inventory"].column.value_counts().head(30).to_string())
