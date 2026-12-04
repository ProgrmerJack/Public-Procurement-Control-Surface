"""Build /home/user/zdata/registries/green_suppliers.csv from downloaded public registries.

Run with: python3 -I build_green_suppliers.py
Inputs (downloaded beforehand into /home/user/zdata/registries/raw/...):
  emas/emas_list.json                       EC EMAS register REST export
  ecolabel/most-recent-export.csv           EU Ecolabel products (ECAT) export
  union_registry/operators_daily.csv.gz     EU Union Registry: installations + account holders
  union_registry/operators_yearly_activity_daily.csv.gz   verified emissions per installation-year
  euets/x/installation.csv, nace_code.csv   euets.info EUTL bulk (Oct 2024) -> NACE per installation
  repo Data/external/sbti_companies.csv     SBTi target dashboard
"""
import json
import re
import unicodedata
from pathlib import Path

import pandas as pd

BASE = Path("/home/user/zdata/registries")
RAW = BASE / "raw"
SBTI = Path("/home/user/Public-Procurement-Control-Surface/Data/external/sbti_companies.csv")

# ---- normaliser (as specified) -------------------------------------------------------
LEGAL = re.compile(r"\b(GMBH|AG|SE|SA|SPA|SRL|LTD|LIMITED|PLC|BV|NV|OY|OYJ|AB|AS|APS|SP ?Z ?OO|"
                   r"SARL|SAS|GROUP|GROUPE|HOLDING|KFT|ZRT|DOO|EOOD|AD|INC|CORP|CO|COMPANY|KG|"
                   r"MBH|SCA|SNC|BT)\b")
PUNCT = re.compile(r"[^A-Z0-9 ]")
WS = re.compile(r"\s+")


def norm(s):
    s = PUNCT.sub(" ", str(s).upper())
    s = LEGAL.sub(" ", s)
    return WS.sub(" ", s).strip()


def fold(s):
    """Accent-folded variant (extra only; NOT the official name_norm)."""
    s = unicodedata.normalize("NFKD", str(s))
    return norm("".join(c for c in s if not unicodedata.combining(c)))


# ---- country names -> ISO2 -----------------------------------------------------------
cc = pd.read_csv(RAW / "euets/x/country_code.csv", dtype=str, keep_default_na=False)
CMAP = {d.strip().lower(): i for i, d in zip(cc.id, cc.description)}
CMAP.update({
    "united states of america": "US", "hong kong, china": "HK", "macau, china": "MO",
    "türkiye": "TR", "turkiye": "TR", "czechia": "CZ", "bosnia-herzegovina": "BA",
    "united kingdom of great britain and northern ireland": "GB", "republic of korea": "KR",
})


def iso2(name):
    if name is None or (isinstance(name, float) and pd.isna(name)):
        return ""
    return CMAP.get(str(name).strip().lower(), "")


def clean(v):
    if v is None or (isinstance(v, float) and pd.isna(v)):
        return ""
    return str(v).strip()


rows = []


def add(signal, name, country, ids, extra):
    name = clean(name)
    if not name:
        return
    extra = {k: v for k, v in extra.items() if v not in (None, "", [], {})}
    extra["name_norm_ascii_folded"] = fold(name)
    rows.append({
        "signal": signal,
        "name": name,
        "name_norm": norm(name),
        "country_iso2": country or "",
        "company_id": "|".join(f"{t}:{v}" for t, v in ids if clean(v)),
        "extra": json.dumps(extra, ensure_ascii=False, sort_keys=True),
    })


# ---- 1. EMAS -------------------------------------------------------------------------
emas = json.load(open(RAW / "emas/emas_list.json", encoding="utf-8"))
for r in emas:
    codes = [c for c in (r.get("naceCodes") or "").split("|") if c]
    add("EMAS", r.get("organisationName"), iso2(r.get("organisationCountryName")), [], {
        "emas_registration_number": r.get("registrationNumber"),
        "nace_rev2": sorted({c for c in codes if not c.startswith("_")}),
        "nace_rev2_1": sorted({c[1:] for c in codes if c.startswith("_")}),
        "registration_date": r.get("registrationDate"),
        "next_env_statement_date": r.get("nextEnvStatementDate"),
        "employees": r.get("numberOfEmployee"),
        "organisation_size": r.get("organisationSize"),
        "sites_count": r.get("sitesCount"),
        "city": r.get("organisationCityName") or r.get("city"),
        "postal_code": r.get("organisationPostalCode") or r.get("postalCode"),
    })
print("EMAS rows", sum(r["signal"] == "EMAS" for r in rows))

# ---- 2. EU Ecolabel ------------------------------------------------------------------
eco = pd.read_csv(RAW / "ecolabel/most-recent-export.csv", sep=";", encoding="utf-8-sig",
                  dtype=str, keep_default_na=False)
for (name, ctry, vat), g in eco.groupby(["company_name", "company_country", "vat_number"]):
    add("EU_Ecolabel", name, iso2(ctry), [("VAT", vat.replace(" ", ""))], {
        "product_groups": sorted(set(g.group_name)),
        "n_products_services": int(len(g)),
        "n_licences": int(g.licence_number.nunique()),
        "licence_numbers": sorted(set(g.licence_number))[:20],
        "has_service": bool((g.product_or_service == "SERVICE").any()),
        "min_expiration_date": g.expiration_date.min(),
        "max_expiration_date": g.expiration_date.max(),
        "extract_date": g.extract_date.iloc[0],
    })
print("Ecolabel rows", sum(r["signal"] == "EU_Ecolabel" for r in rows))

# ---- 3. EU ETS (Union Registry, current snapshot) ------------------------------------
op = pd.read_csv(RAW / "union_registry/operators_daily.csv.gz", dtype=str)
ya = pd.read_csv(RAW / "union_registry/operators_yearly_activity_daily.csv.gz", dtype=str,
                 usecols=["INSTALLATION_IDENTIFIER", "REGISTRY_CODE", "PERIOD_YEAR", "VERIFIED_EMISSIONS"])
ya["ve"] = pd.to_numeric(ya.VERIFIED_EMISSIONS, errors="coerce")
ya = ya.dropna(subset=["ve"])
ya["key"] = ya.REGISTRY_CODE + "_" + ya.INSTALLATION_IDENTIFIER
em = ya.groupby(["key", "PERIOD_YEAR"]).ve.sum()

inst = pd.read_csv(RAW / "euets/x/installation.csv", dtype=str, usecols=["id", "nace_id", "nace20_id"])
inst["nace"] = inst.nace_id.fillna(inst.nace20_id)
NACE = dict(zip(inst.id, inst.nace.str.replace(r"\.0$", "", regex=True)))

op["key"] = op.REGISTRY_CODE + "_" + op.INSTALLATION_IDENTIFIER
op = op.dropna(subset=["ACCOUNT_HOLDER_NAME"])
for c in ["ACCOUNT_HOLDER_COMPANY_REGISTRATION_NUMBER", "ACCOUNT_HOLDER_LEI", "ACCOUNT_HOLDER_COUNTRY_CODE"]:
    op[c] = op[c].fillna("").str.strip()
em_df = em.reset_index()
gkeys_ = ["ACCOUNT_HOLDER_NAME", "ACCOUNT_HOLDER_COUNTRY_CODE",
          "ACCOUNT_HOLDER_COMPANY_REGISTRATION_NUMBER", "ACCOUNT_HOLDER_LEI"]
op["gid"] = op.groupby(gkeys_).ngroup()
em_df = em_df.merge(op[["key", "gid"]], on="key")
EMG = {gid: dict(zip(d.PERIOD_YEAR, d.ve)) for gid, d in em_df.groupby(["gid", "PERIOD_YEAR"]).ve.sum().reset_index().groupby("gid")}
gkeys = ["ACCOUNT_HOLDER_NAME", "ACCOUNT_HOLDER_COUNTRY_CODE",
         "ACCOUNT_HOLDER_COMPANY_REGISTRATION_NUMBER", "ACCOUNT_HOLDER_LEI"]
for (name, ctry, regno, lei), g in op.groupby(gkeys):
    keys = list(g.key)
    by_year = {y: int(v) for y, v in sorted(EMG.get(g.gid.iloc[0], {}).items())}
    last = [int(x) for x in g.YEAR_OF_LAST_EMISSIONS.dropna() if str(x).isdigit()]
    active = g.YEAR_OF_LAST_EMISSIONS.isna().any() or any(x >= 2024 for x in last)
    lei_c = re.sub(r"[^A-Z0-9]", "", lei.upper())
    add("EU_ETS", name, ctry if ctry != "UK" else "GB",
        [("LEI", lei_c if len(lei_c) == 20 else lei), ("NAT", regno)], {
            "n_installations": int(len(g)),
            "installation_ids": keys[:50],
            "activity_types": sorted(set(g.ACTIVITY_TYPE.dropna())),
            "installation_countries": sorted(set(g.REGISTRY_CODE)),
            "nace_installations": sorted({NACE[k] for k in keys if isinstance(NACE.get(k), str)}),
            "is_aircraft_or_maritime": bool(g.ACTIVITY_TYPE.str.contains("Aircraft|Maritime", na=False).all()),
            "has_installation_active_2024plus": bool(active),
            "verified_emissions_tco2e_by_year": by_year,
            "verified_emissions_latest_year": max(by_year) if by_year else None,
            "verified_emissions_latest": by_year[max(by_year)] if by_year else None,
            "holder_city": clean(g.ACCOUNT_HOLDER_CITY.iloc[0]),
        })
print("ETS rows", sum(r["signal"] == "EU_ETS" for r in rows))

# ---- 4. SBTi -------------------------------------------------------------------------
sb = pd.read_csv(SBTI, dtype=str)
for _, r in sb.iterrows():
    add("SBTi", r.company_name, iso2(r.location), [("LEI", clean(r.lei))], {
        "sbti_id": clean(r.sbti_id).replace(".0", ""),
        "isin": clean(r.isin),
        "organization_type": clean(r.organization_type),
        "sector": clean(r.sector),
        "near_term_status": clean(r.near_term_status),
        "near_term_target_classification": clean(r.near_term_target_classification),
        "near_term_target_year": clean(r.near_term_target_year).replace(".0", ""),
        "long_term_status": clean(r.long_term_status),
        "net_zero_status": clean(r.net_zero_status),
        "net_zero_year": clean(r.net_zero_year).replace(".0", ""),
        "date_updated": clean(r.date_updated)[:10],
    })
print("SBTi rows", sum(r["signal"] == "SBTi" for r in rows))

# ---- output --------------------------------------------------------------------------
out = pd.DataFrame(rows)
n0 = len(out)
out = out[out.name_norm.str.len() >= 4]
dropped_short = n0 - len(out)
out = out.drop_duplicates(subset=["signal", "name", "country_iso2", "company_id"])
out = out.sort_values(["signal", "country_iso2", "name_norm"])
out.to_csv(BASE / "green_suppliers.csv", index=False)
print("written", len(out), "dropped short norms", dropped_short)

summ = {
    "per_signal": out.signal.value_counts().to_dict(),
    "per_signal_unique_norm": out.groupby("signal").name_norm.nunique().to_dict(),
    "per_signal_with_id": out[out.company_id != ""].groupby("signal").size().to_dict(),
    "dropped_short_norm": dropped_short,
    "no_country": out[out.country_iso2 == ""].groupby("signal").size().to_dict(),
}
json.dump(summ, open(BASE / "build_summary.json", "w"), indent=1)
pv = out.pivot_table(index="country_iso2", columns="signal", values="name", aggfunc="count", fill_value=0)
pv["total"] = pv.sum(axis=1)
pv.sort_values("total", ascending=False).to_csv(BASE / "counts_by_country.csv")
print(json.dumps(summ, indent=1))
