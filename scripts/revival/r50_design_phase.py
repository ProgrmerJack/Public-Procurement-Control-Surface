"""R50 design phase (outcome masked): electricity-supply contract timing for French communes.

Run:  python3 -I scripts/revival/r50_design_phase.py [fetch|build|all]
  fetch : download French CPV-0931 award notices 2024-2025 (text, duration, value fields) from the public TED
          Search API v3 into /home/user/zdata/fr_lighting/contracts/ (cached; no login, no key).
  build : build the contract table, cohorts, first stage, balance, attrition, stop rules -> results JSON.
This script never reads any night-light radiance, switch-off event or class code file (the lighting outcome
folder is not referenced anywhere in this script).
"""
import sys, os, re, io, json, glob, math, unicodedata, time, urllib.request, urllib.parse, urllib.error, calendar
from collections import Counter, defaultdict
import numpy as np
import pandas as pd

REPO = "/home/user/Public-Procurement-Control-Surface"
ZD = "/home/user/zdata"
LF = f"{ZD}/fr_lighting"
CON = f"{LF}/contracts"
OUT_JSON = f"{REPO}/results/revival/r50_design_phase.json"
RNG_SEED = 20261205
os.makedirs(CON, exist_ok=True)

# ----------------------------------------------------------------------------------------------------------
# helpers
# ----------------------------------------------------------------------------------------------------------
def norm(s):
    """lower-case, accent-free, alnum-only token string (used for text rules and name keys, never alone for mapping)."""
    if s is None or (isinstance(s, float) and math.isnan(s)):
        return ""
    s = unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().lower()
    s = re.sub(r"[^a-z0-9]+", " ", s)
    return s.strip()


def luhn_ok(num):
    """Luhn check (valid for SIREN / SIRET)."""
    if not num or not num.isdigit():
        return False
    tot = 0
    for i, ch in enumerate(reversed(num)):
        d = int(ch)
        if i % 2 == 1:
            d *= 2
            if d > 9:
                d -= 9
        tot += d
    return tot % 10 == 0


def parse_id(raw):
    """-> (siret, siren, status). Accepts 14-digit SIRET or 9-digit SIREN, optional spaces; SIREN must pass Luhn.
    La Poste SIRETs (SIREN 356000000) fail the usual Luhn on the SIRET but pass on the SIREN, so we test the SIREN."""
    if raw is None or (isinstance(raw, float) and math.isnan(raw)):
        return None, None, "missing"
    d = re.sub(r"\D", "", str(raw))
    if len(d) == 14:
        siren = d[:9]
        return (d, siren, "ok") if luhn_ok(siren) else (None, None, "bad_luhn")
    if len(d) == 9:
        return (None, d, "ok") if luhn_ok(d) else (None, None, "bad_luhn")
    return None, None, "bad_length" if d else "missing"


def to_date(x):
    return pd.to_datetime(x, errors="coerce")


def half_year(ts):
    if pd.isna(ts):
        return None
    return f"{ts.year}H{1 if ts.month <= 6 else 2}"


# ----------------------------------------------------------------------------------------------------------
# stage 1: fetch (TED Search API v3; public documented API)
# ----------------------------------------------------------------------------------------------------------
API_FIELDS = ["publication-number", "notice-type", "dispatch-date", "buyer-name", "buyer-identifier", "buyer-legal-type",
              "title-proc", "title-lot", "description-proc", "description-lot", "identifier-lot", "result-lot-identifier",
              "tender-lot-identifier", "duration-period-value-lot", "duration-period-unit-lot",
              "contract-duration-start-date-lot", "contract-duration-end-date-lot", "contract-conclusion-date",
              "estimated-value-lot", "estimated-value-cur-lot", "quantity-lot", "quantity-unit-lot", "total-value",
              "total-value-cur", "result-value-lot", "result-value-cur-lot", "tender-value", "tender-value-cur",
              "classification-cpv", "BT-262-Lot", "winner-name", "buyer-post-code", "buyer-city",
              "framework-maximum-value-lot", "procedure-identifier", "framework-agreement-lot",
              "contract-nature-main-proc", "BT-137-Lot", "buyer-country"]
API_FILE = f"{CON}/ted_api_fr_0931_can_2024_2025.jsonl"


def _post(body):
    for k in range(5):
        try:
            req = urllib.request.Request("https://api.ted.europa.eu/v3/notices/search", data=json.dumps(body).encode(),
                                         headers={"Content-Type": "application/json"})
            return json.load(urllib.request.urlopen(req, timeout=120))
        except urllib.error.HTTPError as e:
            msg = e.read().decode()[:300]
            if e.code in (403, 407, 429):
                raise SystemExit(f"blocked/limited by host ({e.code}): {msg}; not retried")
            print("retry", k, e.code, msg[:100], flush=True)
            time.sleep(4 * (k + 1))
        except Exception as e:
            print("retry", k, repr(e)[:100], flush=True)
            time.sleep(4 * (k + 1))
    raise SystemExit("api failed")


def fetch():
    if os.path.exists(API_FILE + ".done"):
        print("fetch cached")
        return
    n = 0
    with open(API_FILE, "w") as f:
        for y in (2024, 2025):
            for m in range(1, 13):
                last = calendar.monthrange(y, m)[1]
                q = (f"publication-date>={y}{m:02d}01 AND publication-date<={y}{m:02d}{last} AND buyer-country=FRA "
                     f"AND classification-cpv=0931* AND notice-type IN (can-standard can-social)")
                body = {"query": q, "fields": API_FIELDS, "limit": 250, "paginationMode": "ITERATION"}
                while True:
                    r = _post(body)
                    for x in r.get("notices", []):
                        x.pop("links", None)
                        x.pop("notice-title", None)
                        f.write(json.dumps(x, ensure_ascii=False) + "\n")
                        n += 1
                    tok = r.get("iterationNextToken")
                    if not tok or not r.get("notices"):
                        break
                    body["iterationNextToken"] = tok
                time.sleep(0.5)
    open(API_FILE + ".done", "w").write(str(n))
    print("fetched", n)



# ----------------------------------------------------------------------------------------------------------
# reference tables (communes, groupements, headcount bands)
# ----------------------------------------------------------------------------------------------------------
def load_ref():
    ofgl = pd.read_csv(f"{LF}/ofgl/ofgl_communes_consolidee_recettes_fonct_2018_2025.csv", sep=";", low_memory=False,
                       dtype={"insee": str, "siren": str, "com_code": str, "reg_code": str, "dep_code": str,
                              "epci_code": str})
    ofgl = ofgl[ofgl.siren.notna() & ofgl.insee.notna()].copy()
    ofgl["siren"] = ofgl.siren.str.zfill(9)
    # one row per commune (siren): the latest year for identity; 2021 values kept separately
    ident = ofgl.sort_values("exer").groupby("siren").tail(1)[["siren", "insee", "com_name", "reg_code", "dep_code",
                                                              "epci_code", "categ"]].copy()
    y21 = ofgl[ofgl.exer == 2021][["siren", "montant", "montant_bp", "ptot"]].rename(
        columns={"montant": "receipts_2021", "montant_bp": "receipts_bp_2021", "ptot": "pop_2021"})
    ident = ident.merge(y21, on="siren", how="left")
    # personnel expense 2021
    pers = pd.read_csv(f"{LF}/ofgl/ofgl_communes_consolidee_frais_personnel_2018_2025.csv", sep=";", low_memory=False,
                       dtype={"siren": str})
    pers = pers[pers.exer == 2021][["siren", "montant"]].rename(columns={"montant": "personnel_2021"})
    pers["siren"] = pers.siren.str.zfill(9)
    ident = ident.merge(pers.drop_duplicates("siren"), on="siren", how="left")
    # Sirene legal units, category 7210 (communes): all SIRENs, headcount band (reference year 2024)
    sir = pd.read_csv(f"{LF}/sirene_bands/raw_sirene_7210_siege_ods_export.csv", sep=";", dtype=str, encoding="utf-8-sig")
    sir = sir[["siren", "denominationunitelegale", "etatadministratifunitelegale", "trancheeffectifsunitelegale",
               "trancheeffectifsunitelegaletriable", "anneeeffectifsunitelegale", "codecommuneetablissement"]].copy()
    sir["siren"] = sir.siren.str.zfill(9)
    # BANATIC groupements x members
    ban = pd.read_csv(f"{LF}/banatic/banatic_members_selected.csv", dtype=str)
    ban["siren_grp"] = ban.siren_grp.str.zfill(9)
    ban["siren_membre"] = ban.siren_membre.str.zfill(9)
    return ident, sir, ban


def structural_insee_check(ident):
    """Test of the structural rule SIREN = '21' + dept(2) + number + check digit => INSEE = dept + SIREN[5:8], on the OFGL table.
    It holds for only part of the communes, so the SIREN -> INSEE link used everywhere is the OFGL lookup table, not this rule."""
    d = ident[ident.siren.str.startswith("21") & ident.insee.str.fullmatch(r"\d{5}")].copy()
    d["insee_from_siren"] = d.siren.str[2:4] + d.siren.str[5:8]
    ok = (d.insee_from_siren == d.insee)
    return {"communes_checked": int(len(d)), "agree": int(ok.sum()), "share_agree": float(ok.mean()),
            "siren_starts_21_share_of_ofgl": float(ident.siren.str.startswith("21").mean())}


# ----------------------------------------------------------------------------------------------------------
# source loaders -> common schema
# ----------------------------------------------------------------------------------------------------------
ELEC_WORDS = re.compile(r"electri|elec\b|energie|kwh|mwh|gwh|acheminement|fourniture d.?energie|point de livraison|\bpdl\b|"
                        r"\bc[1-5]\b|tarif jaune|tarif vert|tarif bleu|linky|enedis|edf|gaz et")

WORKS_PAT = re.compile(r"travaux|restructuration|verification|mise en securite|mise en conformite|maintenance|paratonnerre|couverture|facades?|"
                       r"courants? (?:faibles|forts)|\bcfo\b|\bcfa\b|\bssi\b|reagencement|renovation|equipements?|materiels?|outillage|"
                       r"raccordement|branchement|extension|construction|amenagement|plomberie|chauffage|ventilation|reseaux? electriques?|"
                       r"installations? electriques?|engagement de contribution|cimetiere")
SUPPLY_STRICT = re.compile(r"acheminement|fourniture (?:et acheminement )?d ?(?:energie|electricite|l electricite)|fournitures? electricite|"
                           r"\bkva\b|\bpdl\b|points? de livraison|segments? c ?\d|tous segments|achat (?:d )?(?:electricite|energie)|"
                           r"\bc[1-5]\b|petits consommateurs|electricite c ?\d|marche electricite|enedis|tarif (?:bleu|jaune|vert)|fourniture d energie")


def supply_text_ok(txt):
    """False for text that reads as works/equipment (miscoded CPV 0931) and has no supply wording."""
    n = norm(txt)
    return not (WORKS_PAT.search(n) and not SUPPLY_STRICT.search(n))


def _first(x):
    if isinstance(x, list):
        return x[0] if x else None
    return x


def _lang(d, lang="fra"):
    """language dict -> list of strings (preferring French, else first language)."""
    if not isinstance(d, dict) or not d:
        return None
    v = d.get(lang)
    if v is None:
        v = next(iter(d.values()))
    return v if isinstance(v, list) else [v]


def load_ted_can():
    cols = ["ID_NOTICE_CAN", "YEAR", "DT_DISPATCH", "CANCELLED", "CAE_NAME", "CAE_NATIONALID", "CAE_TOWN",
            "ISO_COUNTRY_CODE", "CAE_TYPE", "TYPE_OF_CONTRACT", "B_FRA_AGREEMENT", "CPV", "ADDITIONAL_CPVS",
            "LOTS_NUMBER", "VALUE_EURO", "ID_AWARD", "ID_LOT_AWARDED", "WIN_NAME", "TITLE", "AWARD_EST_VALUE_EURO",
            "AWARD_VALUE_EURO", "DT_AWARD", "B_AWARDED_BY_CENTRAL_BODY"]
    parts = []
    counts = {}
    for y in range(2017, 2024):    # 2017 notices can carry 2018 award dates; the date filter is applied later
        d = pd.read_parquet(f"{ZD}/tedcsv/can_{y}.parquet", columns=cols)
        d = d[d.ISO_COUNTRY_CODE == "FR"]
        main = d.CPV.fillna("").str.startswith("0931")
        add = d.ADDITIONAL_CPVS.fillna("").str.contains(r"(?:^|---)0931")
        counts[y] = {"fr_rows_any_0931": int((main | add).sum()), "main": int(main.sum())}
        d = d[main | (add & (d.TYPE_OF_CONTRACT == "U"))].copy()
        d["cpv_main_elec"] = d.CPV.fillna("").str.startswith("0931")
        parts.append(d)
    d = pd.concat(parts, ignore_index=True)
    d = d[d.CANCELLED.astype(str) != "1"]
    for c in ["AWARD_VALUE_EURO", "AWARD_EST_VALUE_EURO", "VALUE_EURO", "LOTS_NUMBER"]:
        d[c] = pd.to_numeric(d[c], errors="coerce")

    def pdate(s):
        out = pd.to_datetime(s, format="%d/%m/%y", errors="coerce")
        m = out.isna() & s.notna()
        out[m] = pd.to_datetime(s[m], format="%d-%b-%y", errors="coerce")
        return out
    d["dt_award"] = pdate(d.DT_AWARD)
    d["dt_dispatch"] = pdate(d.DT_DISPATCH)
    d["lot_key"] = d.ID_LOT_AWARDED.fillna("NA").astype(str)
    g = d.groupby(["ID_NOTICE_CAN", "lot_key"], sort=False)
    agg = g.agg(buyer_name_raw=("CAE_NAME", "first"), buyer_id_raw=("CAE_NATIONALID", "first"),
                buyer_town_raw=("CAE_TOWN", "first"), cae_type=("CAE_TYPE", "first"),
                dt_award=("dt_award", "min"), dt_dispatch=("dt_dispatch", "first"),
                type_contract=("TYPE_OF_CONTRACT", "first"), cpv_main_elec=("cpv_main_elec", "max"),
                n_lots=("LOTS_NUMBER", "first"), v_final=("AWARD_VALUE_EURO", "max"),
                v_est=("AWARD_EST_VALUE_EURO", "max"), v_notice=("VALUE_EURO", "first"),
                n_winners=("WIN_NAME", "nunique"), title=("TITLE", "first"), winner=("WIN_NAME", "first"),
                framework=("B_FRA_AGREEMENT", "first"), central=("B_AWARDED_BY_CENTRAL_BODY", "first")).reset_index()
    out = pd.DataFrame({
        "source": "TED_CAN", "notice_id": agg.ID_NOTICE_CAN.astype(str), "lot_id": agg.lot_key,
        "buyer_name": agg.buyer_name_raw, "buyer_id_raw": agg.buyer_id_raw, "buyer_town_raw": agg.buyer_town_raw,
        "notif_date": agg.dt_award.fillna(agg.dt_dispatch),
        "date_basis": np.where(agg.dt_award.notna(), "contract_award_date", "dispatch_date"),
        "dispatch_date": agg.dt_dispatch,
        "duration_months": np.nan, "start_given": pd.NaT, "end_given": pd.NaT,
        "n_lots_notice": agg.n_lots, "title_text": agg.title.fillna(""), "desc_text": "",
        "cpv_main_elec": agg.cpv_main_elec, "type_contract": agg.type_contract,
        "framework": agg.framework.eq("Y"), "n_winners": agg.n_winners, "winner": agg.winner,
        "struct_price": None, "nature": np.where(agg.framework.eq("Y"), "Accord-cadre", "Marché"),
        "central_body": agg.central.astype(str),
    })
    # value: final lot value > estimated lot value > (single-lot notices only) notice value
    single = (agg.n_lots.fillna(1) <= 1)
    out["value_eur"] = agg.v_final
    out["value_kind"] = np.where(agg.v_final.notna(), "award_final", None)
    m = out.value_eur.isna() & agg.v_est.notna()
    out.loc[m, "value_eur"] = agg.v_est[m]
    out.loc[m, "value_kind"] = "award_estimated"
    m = out.value_eur.isna() & single & agg.v_notice.notna()
    out.loc[m, "value_eur"] = agg.v_notice[m]
    out.loc[m, "value_kind"] = "notice_total"
    out["volume_mwh"] = np.nan
    out["volume_basis"] = None
    out["_counts"] = None
    return out, counts


def _num(x):
    try:
        return float(x)
    except Exception:
        return np.nan


UNIT_MWH = {"MWH": 1.0, "GWH": 1000.0, "KWH": 0.001, "TWH": 1e6}


def _align(arr, L, ids=None):
    """Return list of length L with values aligned to lots; None where not alignable."""
    if arr is None:
        return [None] * L
    if not isinstance(arr, list):
        arr = [arr]
    if len(arr) == L:
        return list(arr)
    vals = set(json.dumps(a) for a in arr)
    if len(vals) == 1 and arr:
        return [arr[0]] * L
    return [None] * L


def load_eforms():
    rows = [json.loads(l) for l in open(API_FILE)]
    out = []
    n_legacy = 0
    for n in rows:
        if "contract-nature-main-proc" not in n:       # legacy-format notices published in early 2024 (dispatch 2023)
            n_legacy += 1
            continue
        lots = n.get("identifier-lot") or []
        L = len(lots)
        if L == 0:
            continue
        cpv_lot = _align(n.get("BT-262-Lot"), L)
        title_lot = _align(_lang(n.get("title-lot")), L)
        desc_lot = _align(_lang(n.get("description-lot")), L)
        dur_v = _align(n.get("duration-period-value-lot"), L)
        dur_u = _align(n.get("duration-period-unit-lot"), L)
        st = _align(n.get("contract-duration-start-date-lot"), L)
        en = _align(n.get("contract-duration-end-date-lot"), L)
        est = _align(n.get("estimated-value-lot"), L)
        fmax = _align(n.get("framework-maximum-value-lot"), L)
        fa = _align(n.get("framework-agreement-lot"), L)
        qty = _align(n.get("quantity-lot"), L)
        qun = _align(n.get("quantity-unit-lot"), L)
        concl = n.get("contract-conclusion-date") or []
        # tender values by lot (sum over winners of the lot)
        tl, tv = n.get("tender-lot-identifier") or [], n.get("tender-value") or []
        tv_by = defaultdict(float)
        if tl and len(tl) == len(tv):
            for a, b in zip(tl, tv):
                if not np.isnan(_num(b)):
                    tv_by[a] += _num(b)
        rl, rv = n.get("result-lot-identifier") or [], n.get("result-value-lot") or []
        rv_by = {}
        if rl and len(rl) == len(rv):
            for a, b in zip(rl, rv):
                rv_by[a] = _num(b)
        bid = n.get("buyer-identifier") or []
        bnames = _lang(n.get("buyer-name")) or []
        for i, lot in enumerate(lots):
            val, kind = np.nan, None
            if lot in tv_by:
                val, kind = tv_by[lot], "award_final"
            elif lot in rv_by and not np.isnan(rv_by[lot]):
                val, kind = rv_by[lot], "award_final"
            elif _num(fmax[i]) == _num(fmax[i]):
                val, kind = _num(fmax[i]), "framework_ceiling"
            elif _num(est[i]) == _num(est[i]):
                val, kind = _num(est[i]), "estimated_lot"
            elif L == 1 and n.get("total-value") is not None:
                val, kind = _num(n.get("total-value")), "notice_total"
            q, u = _num(qty[i]), (qun[i] or "").upper() if isinstance(qun[i], str) else None
            vol = q * UNIT_MWH[u] if (q == q and u in UNIT_MWH) else np.nan
            dv = _num(dur_v[i])
            du = dur_u[i].upper() if isinstance(dur_u[i], str) else ("MONTH" if dv == dv else None)
            dm = dv * {"MONTH": 1, "YEAR": 12, "DAY": 1 / 30.4, "WEEK": 1 / 4.35}.get(du, np.nan) if dv == dv else np.nan
            cdate = concl[i] if len(concl) == L else (concl[0] if concl else None)
            out.append({
                "source": "EFORMS", "notice_id": n["publication-number"], "lot_id": lot,
                "buyer_name": " --- ".join(bnames) if bnames else None, "buyer_id_raw": json.dumps(bid),
                "buyer_town_raw": None,
                "notif_date": to_date(str(cdate)[:10]) if cdate else to_date(str(n.get("dispatch-date"))[:10]),
                "date_basis": "contract_conclusion_date" if cdate else "dispatch_date",
                "dispatch_date": to_date(str(n.get("dispatch-date"))[:10]),
                "duration_months": dm, "start_given": to_date(str(st[i])[:10]) if st[i] else pd.NaT,
                "end_given": to_date(str(en[i])[:10]) if en[i] else pd.NaT,
                "n_lots_notice": L, "title_text": (_lang(n.get("title-proc")) or [""])[0] + " | " + (title_lot[i] or ""),
                "desc_text": (desc_lot[i] or "") + " | " + ((_lang(n.get("description-proc")) or [""])[0] or ""),
                "cpv_main_elec": str(cpv_lot[i] or "").startswith("0931"),
                "type_contract": {"supplies": "U", "works": "W", "services": "S"}.get(n["contract-nature-main-proc"]),
                "framework": (fa[i] not in (None, "none")), "n_winners": np.nan, "winner": None,
                "struct_price": None, "nature": "Accord-cadre" if fa[i] not in (None, "none") else "Marché",
                "central_body": None, "value_eur": val, "value_kind": kind, "volume_mwh": vol,
                "volume_basis": (f"{qty[i]} {u}" if vol == vol else (f"unit_unrecognised:{qty[i]} {qun[i]}" if q == q else None)),
                "legal_type": json.dumps(n.get("buyer-legal-type")), "n_buyers": len(bid),
                "buyer_postcode": json.dumps(n.get("buyer-post-code")), "buyer_city": json.dumps(n.get("buyer-city"), ensure_ascii=False)[:120],
            })
    d = pd.DataFrame(out)
    return d, {"api_notices": len(rows), "legacy_format_notices_skipped": n_legacy}


def load_decp():
    """Raw DECP (two files). Keep records whose main CPV starts with 0931."""
    rec = []
    for fn, path in (("decp-2019.json", None), ("decp-global.json", "marche")):
        d = json.load(open(f"{ZD}/fr_decp/{fn}"))["marches"]
        if path:
            d = d[path]
        for r in d:
            cp = str(r.get("codeCPV") or "")
            if not cp.startswith("0931"):
                continue
            if fn == "decp-2019.json":
                bid = r.get("acheteur.id")
                bname = r.get("acheteur.nom")
                struct = r.get("formePrix")
                fp = None
            else:
                a = r.get("acheteur")
                bid = a.get("id") if isinstance(a, dict) else None
                bname = a.get("nom") if isinstance(a, dict) else None
                tp = (r.get("typesPrix") or {}).get("typePrix") if isinstance(r.get("typesPrix"), dict) else None
                struct = "|".join(tp) if tp else None
                fp = r.get("formePrix")
            ti = r.get("titulaires") or []
            rec.append({"file": fn, "id": r.get("id"), "uid": r.get("uid"), "buyer_id_raw": bid, "buyer_name": bname,
                        "nature": r.get("nature"), "procedure": r.get("procedure"),
                        "notif": r.get("dateNotification"), "pub": r.get("datePublicationDonnees"),
                        "dur": r.get("dureeMois"), "amount": r.get("montant"), "objet": r.get("objet") or "",
                        "struct_price": struct, "forme_prix": fp, "start": r.get("dateDebutExecution"),
                        "n_titul": len(ti), "source_platform": r.get("source"),
                        "id_accord_cadre": r.get("idAccordCadre"), "n_modif": len(r.get("modifications") or []),
                        "titulaire": json.dumps([ (t.get("titulaire") or t).get("id") if isinstance(t, dict) else None for t in ti][:3])})
    d = pd.DataFrame(rec)
    return d


def prep_decp(d):
    """parse + de-duplicate (the two DECP files overlap and republish records)."""
    n0 = len(d)
    d = d.copy()
    d["notif_date"] = to_date(d.notif)
    d["amount"] = pd.to_numeric(d.amount, errors="coerce")
    d["dur_num"] = pd.to_numeric(d.dur, errors="coerce")
    d["start_given"] = to_date(d.start.replace({"None": None, "": None}))
    d["buyer_id_raw"] = d.buyer_id_raw.map(lambda x: None if x is None or (isinstance(x, float) and math.isnan(x))
                                           else (str(int(x)) if isinstance(x, (int, float)) else str(x)))
    ids = d.buyer_id_raw.map(parse_id)
    d["buyer_siret"] = ids.map(lambda t: t[0])
    d["buyer_siren"] = ids.map(lambda t: t[1])
    d["id_status"] = ids.map(lambda t: t[2])
    d["_okey"] = d.buyer_id_raw.fillna("") + "|" + d.id.fillna("").astype(str)
    d["_nfield"] = d[["dur_num", "amount", "start_given", "struct_price", "notif_date"]].notna().sum(axis=1) + \
        (d.file == "decp-global.json") * 0.5
    d = d.sort_values("_nfield", ascending=False)
    has_id = d.id.notna() & d.buyer_id_raw.notna()
    d1 = pd.concat([d[has_id].drop_duplicates("_okey"), d[~has_id]])
    n1 = len(d1)
    d1["_k2"] = d1.buyer_siren.fillna(d1.buyer_id_raw.fillna("")) + "|" + d1.notif_date.astype(str) + "|" + \
        d1.amount.astype(str) + "|" + d1.objet.map(norm)
    d2 = d1.drop_duplicates("_k2")
    info = {"decp_cpv0931_records": n0, "after_buyer_id_dedup": n1, "after_content_dedup": len(d2)}
    return d2.reset_index(drop=True), info


# ----------------------------------------------------------------------------------------------------------
# buyer classification (SIREN lookups first; name regex only for the table, never for cohort assignment)
# ----------------------------------------------------------------------------------------------------------
RE_COMMUNE = re.compile(r"^(?:mairie|commune|ville|municipalite|cne|mairie annexe)\b|\b(?:commune|ville|mairie) (?:de|d|du|des|la|le|les|l)\b")
RE_EPCI = re.compile(r"communaute (?:de communes|d agglomeration|urbaine|de communes)|\bcc\b|\bca\b|metropole|agglomeration|communaute|\bcu\b|eurometropole")
RE_ENERGY_SYND = re.compile(r"syndicat.*(?:energie|electricite|electrification)|\bsde\b|\bsdec\b|\bsieil\b|\bsiedl?\b|\bsdes\b|\bfdee\b|federation departementale.*(?:energie|electricite)|"
                            r"\bsmed\b|syndicat mixte.*energie|\bsyder\b|\bsdee\b|energies|\bsy?e\s?\d{2}\b|\bse\d{2}\b|\bsdeg\b|\bsde\d{2}\b|territoire d energie|\bted\b|\bsydev\b|\bsiel\b|\bsdeer\b")
RE_SYNDICAT = re.compile(r"syndicat|\bsivu\b|\bsivom\b|\bsiaep\b|\bsmo\b")


def build_ref_maps(ident, sir, ban):
    commune = ident.drop_duplicates("siren").set_index("siren")
    sir_set = set(sir.siren)
    g = ban.groupby("siren_grp").agg(nom_grp=("nom_grp", "first"), nature=("nature_jur", "first"), dep=("dep", "first"),
                                    n_membres=("n_membres", "first"),
                                    c1005=("comp_1005_conc_elec", lambda s: (s == "OUI").any()),
                                    c1030=("comp_1030_eclairage_public", lambda s: s.isin(["OUI", "délégué", "avec intérêt communautaire"]).any()))
    return commune, sir_set, g


EPCI_NAT = {"CC", "CA", "CU", "METRO", "MET69", "EPT"}
SYND_NAT = {"SMF", "SMO", "SIVU", "SIVOM", "PETR", "POLEM"}


SIRENE_CACHE = f"{CON}/sirene_legal_category_lookup.csv"
CAT_COMMUNE = {"7210"}
CAT_EPCI = {"7343", "7344", "7346", "7347", "7348", "7349"}
CAT_SYND = {"7345", "7353", "7354", "7355", "7356", "7357", "7351", "7352"}


def fetch_sirene_categories(sirens):
    """Legal category and legal name of each SIREN from the public OpenDataSoft mirror of the Insee Sirene base
    (dataset economicref-france-sirene-v3, seat rows). Cached; only missing SIRENs are requested."""
    have = pd.read_csv(SIRENE_CACHE, dtype=str, sep=";") if os.path.exists(SIRENE_CACHE) else pd.DataFrame(
        columns=["siren", "denominationunitelegale", "categoriejuridiqueunitelegale", "etatadministratifunitelegale"])
    todo = sorted(set(sirens) - set(have.siren))
    base = "https://public.opendatasoft.com/api/explore/v2.1/catalog/datasets/economicref-france-sirene-v3/exports/csv"
    parts = [have]
    for i in range(0, len(todo), 150):
        batch = todo[i:i + 150]
        where = "siren in (" + ",".join(f'"{x}"' for x in batch) + ') and etablissementsiege="oui"'
        q = urllib.parse.urlencode({"where": where, "delimiter": ";",
                                    "select": "siren,denominationunitelegale,categoriejuridiqueunitelegale,etatadministratifunitelegale"})
        for k in range(4):
            try:
                txt = urllib.request.urlopen(base + "?" + q, timeout=180).read().decode("utf-8-sig")
                break
            except urllib.error.HTTPError as e:
                if e.code in (403, 407, 429):
                    raise SystemExit(f"blocked ({e.code}); not retried")
                time.sleep(3 * (k + 1))
            except Exception:
                time.sleep(3 * (k + 1))
        else:
            raise SystemExit("sirene lookup failed")
        got = pd.read_csv(io.StringIO(txt), sep=";", dtype=str)
        miss = set(batch) - set(got.siren)
        if miss:
            got = pd.concat([got, pd.DataFrame({"siren": sorted(miss), "denominationunitelegale": None,
                                                "categoriejuridiqueunitelegale": "NOTFOUND",
                                                "etatadministratifunitelegale": None})])
        parts.append(got)
        time.sleep(0.5)
    out = pd.concat(parts).drop_duplicates("siren")
    out.to_csv(SIRENE_CACHE, sep=";", index=False)
    return out.set_index("siren")


def classify_buyer_row(siren, name, commune, sir_set, grp, cat):
    """-> (type, method). SIREN-based first (commune list, BANATIC, Sirene legal category); name regex only if no valid SIREN."""
    if isinstance(siren, str) and siren:
        if siren in commune.index or siren in sir_set:
            return "commune", "siren_commune_list"
        if siren in grp.index:
            nat = grp.at[siren, "nature"]
            if nat in EPCI_NAT:
                return "intercommunal", "siren_banatic"
            if nat in SYND_NAT:
                return ("energy_syndicate" if grp.at[siren, "c1005"] else "other_syndicate"), "siren_banatic"
        if siren in cat.index:
            c = cat.at[siren, "categoriejuridiqueunitelegale"]
            legal_name = norm(cat.at[siren, "denominationunitelegale"])
            if c in CAT_COMMUNE:
                return "commune", "siren_sirene_category_7210"
            if c in CAT_EPCI:
                return "intercommunal", "siren_sirene_category"
            if c in CAT_SYND:
                if RE_ENERGY_SYND.search(legal_name):
                    return "energy_syndicate", "siren_sirene_category+legal_name_energy"
                return "other_syndicate", "siren_sirene_category"
            return "other", f"siren_sirene_category_{c}"
        return "other", "siren_not_found"
    n = norm(name)
    if not n:
        return "other", "no_id_no_name"
    if RE_ENERGY_SYND.search(n):
        return "energy_syndicate", "name_regex"
    if RE_SYNDICAT.search(n):
        return "other_syndicate", "name_regex"
    if RE_COMMUNE.search(n):
        return "commune", "name_regex"
    if RE_EPCI.search(n):
        return "intercommunal", "name_regex"
    return "other", "name_regex"


def eforms_pick_id(raw):
    """eForms buyer-identifier: JSON list; return first valid (siret, siren) pair; count of valid ids."""
    try:
        lst = json.loads(raw) if raw else []
    except Exception:
        lst = []
    valid = []
    for x in lst:
        s14, s9, st = parse_id(x)
        if s9:
            valid.append((s14, s9))
    return (valid[0] if valid else (None, None)), len(lst), [v[1] for v in valid]


# ----------------------------------------------------------------------------------------------------------
# text rules: price form and volume
# ----------------------------------------------------------------------------------------------------------
NEG_INDEX = re.compile(r"non revisable|sans revision|non indexe|sans indexation|ni revisable|non actualisable|non revisables|prix non variable")
FIXED_PAT = re.compile(r"prix (?:ferme|fixe|fige|bloque|garanti|verrouille)s?\b|tarif(?:s)? (?:ferme|fixe)s?\b|offre (?:a )?prix (?:ferme|fixe)|"
                       r"(?:ferme|fixe) et definitif|prix definitif ferme|fixe sur la duree|\bprix ferme\b|\bferme non revisable")
INDEX_PAT = re.compile(r"\bindex|\brevisables?\b|\brevision|prix de marche|prix spot|\bspot\b|cotation|\bepex\b|prix variable|"
                       r"formule (?:de prix|d actualisation|de revision)|prix evolutif|prix mobile|prix indexe|evolution des prix|"
                       r"tarif reglemente indexe|base sur les prix de marche|marche de gros|\bcal\s?\d{2}\b|cours de bourse")


def price_form_text(text):
    t = norm(text)
    if not t:
        return "unclear", "no_text"
    neg = bool(NEG_INDEX.search(t))
    t2 = NEG_INDEX.sub(" ", t)
    f = bool(FIXED_PAT.search(t2)) or neg
    i = bool(INDEX_PAT.search(t2))
    if f and not i:
        return "fixed", "text_fixed"
    if i and not f:
        return "indexed", "text_indexed"
    if f and i:
        return "unclear", "text_both"
    return "unclear", "text_no_price_word"


def price_form_struct(s):
    """DECP structured field: ferme -> fixed; revisable -> indexed; actualisable alone -> 'updatable' (reported separately)."""
    if not s or (isinstance(s, float) and math.isnan(s)):
        return None
    t = norm(s)
    f, r, a = "ferme" in t, "revisable" in t, "actualisable" in t
    if f and not r and not a:
        return "fixed"
    if r and not f:
        return "indexed"
    if a and not r:
        return "updatable"
    return "mixed"


VOL_RE = re.compile(r"(\d{1,3}(?:[  .]\d{3})+|\d+)(?:[.,](\d+))?\s*(mwh|gwh|kwh|twh)\b", re.I)


RE_THRESH = re.compile(r"inferieur|superieur|moins de|plus de|au moins|plafond|seuil|<|>|<=|>=|\bpdl\b *<|\bpdl\b *>")
RE_PER_YEAR = re.compile(r"/ ?an\b|par an\b|annuel|/ ?annee|par annee|\ban\b|per year|pour l annee|pour l'annee")
RE_TOTAL = re.compile(r"sur la duree|duree totale|duree de l accord|pour la duree|durant la duree|volume maximum|quantite maximum|maximum de")


def volume_from_text_lenient(text):
    """First stated MWh/GWh/kWh figure, no checks (sensitivity only; mixes per-year, per-lot and threshold figures)."""
    if not isinstance(text, str):
        return np.nan
    m = VOL_RE.search(text.lower())
    if not m:
        return np.nan
    ip = re.sub(r"[ \u00a0.]", "", m.group(1))
    return float(ip + ("." + m.group(2) if m.group(2) else "")) * UNIT_MWH[m.group(3).upper()]


def volume_from_text(text, duration_months):
    """Total contract volume (MWh) from a stated volume in the text, or (nan, reason).
    Accepts only a single distinct figure; rejects threshold contexts and the '36 kWh' (36 kVA) slip; per-year figures are
    multiplied by duration/12 and need a duration; figures with no stated period are not used."""
    if not isinstance(text, str):
        return np.nan, None
    t = text.lower()
    found = []
    for m in VOL_RE.finditer(t):
        ip = re.sub(r"[ \u00a0.]", "", m.group(1))
        v = float(ip + ("." + m.group(2) if m.group(2) else ""))
        unit = m.group(3).upper()
        found.append((v, unit, m.start(), m.end()))
    if not found:
        return np.nan, None
    if any(v == 36 and u == "KWH" for v, u, _, _ in found) and len(found) == 1:
        return np.nan, "rejected_36kwh_is_36kva"
    if len(set((v, u) for v, u, _, _ in found)) > 1:
        return np.nan, "rejected_several_figures"
    v, u, st, en = found[0]
    before = norm(t[max(0, st - 45):st]) + " " + t[max(0, st - 45):st].replace("<", " < ").replace(">", " > ")
    after = norm(t[en:en + 14])
    if RE_THRESH.search(before):
        return np.nan, "rejected_threshold_context"
    mwh = v * UNIT_MWH[u]
    if RE_PER_YEAR.search(after) or RE_PER_YEAR.search(norm(t[max(0, st - 30):st])):
        if duration_months == duration_months and duration_months > 0:
            return mwh * duration_months / 12.0, f"text_per_year_x_duration:{v} {u}"
        return np.nan, "rejected_per_year_no_duration"
    if RE_TOTAL.search(norm(t[max(0, st - 60):en + 14])):
        return mwh, f"text_total:{v} {u}"
    return np.nan, "rejected_period_unspecified"


# ----------------------------------------------------------------------------------------------------------
# stage 2: unified contract table
# ----------------------------------------------------------------------------------------------------------
D0, D1 = pd.Timestamp("2018-01-01"), pd.Timestamp("2025-12-31")


def build_table(ref):
    ident, sir, ban = ref
    commune, sir_set, grp = build_ref_maps(ident, sir, ban)
    log = {}
    # ---- TED CAN 2018-2023 (held files)
    ted, tc = load_ted_can()
    log["ted_can_counts_by_file_year"] = tc
    ted["buyer_name"] = ted.buyer_name.fillna("")
    names = ted.buyer_name.str.split("---")
    ted["n_buyers"] = names.map(lambda l: len(set(x.strip().lower() for x in l if x.strip())))
    pid = ted.buyer_id_raw.map(parse_id)
    ted["buyer_siret"] = pid.map(lambda t: t[0])
    ted["buyer_siren"] = pid.map(lambda t: t[1])
    ted["id_status"] = pid.map(lambda t: t[2])
    ted["txt"] = ted.title_text.fillna("")
    elec_txt = ted.txt.map(lambda x: bool(ELEC_WORDS.search(norm(x))))
    sup_ok = ted.txt.map(supply_text_ok)
    log["ted_excluded_works_or_equipment_text"] = int(((ted.type_contract == "U") & (ted.cpv_main_elec | elec_txt) & ~sup_ok).sum())
    keep_ted = (ted.type_contract == "U") & (ted.cpv_main_elec | elec_txt) & sup_ok
    log["ted_rows_before_filter"] = int(len(ted))
    log["ted_excluded_non_supply_type_main_cpv0931"] = int(((ted.type_contract != "U") & ted.cpv_main_elec).sum())
    log["ted_excluded_additional_cpv_only_without_elec_text"] = int(((ted.type_contract == "U") & ~ted.cpv_main_elec & ~elec_txt).sum())
    ted = ted[keep_ted].copy()
    # ---- eForms 2024-2025 (TED Search API, French buyers, any CPV 0931)
    ef, ei = load_eforms()
    log["eforms_api"] = ei
    ef["txt"] = (ef.title_text.fillna("") + " " + ef.desc_text.fillna(""))
    elec_txt = ef.txt.map(lambda x: bool(ELEC_WORDS.search(norm(x))))
    log["eforms_rows_before_filter"] = int(len(ef))
    keep_ef = (ef.type_contract == "U") & (ef.cpv_main_elec | elec_txt.where(~ef.cpv_main_elec, True) & ef.txt.map(lambda x: "electricit" in norm(x)))
    sup_ok = ef.txt.map(supply_text_ok)
    log["eforms_excluded_works_or_equipment_text"] = int((keep_ef & ~sup_ok).sum())
    keep_ef = keep_ef & sup_ok
    log["eforms_excluded_other"] = int((~keep_ef).sum())
    ef = ef[keep_ef].copy()
    picks = ef.buyer_id_raw.map(eforms_pick_id)
    ef["buyer_siret"] = picks.map(lambda t: t[0][0])
    ef["buyer_siren"] = picks.map(lambda t: t[0][1])
    ef["n_ids"] = picks.map(lambda t: t[1])
    ef["all_sirens"] = picks.map(lambda t: t[2])
    ef["id_status"] = np.where(ef.buyer_siren.notna(), "ok", "no_valid_id")
    ef["n_buyers"] = ef[["n_buyers", "n_ids"]].max(axis=1)
    # ---- DECP
    dec_raw = load_decp()
    dec, dinfo = prep_decp(dec_raw)
    log["decp_dedup"] = dinfo
    dec["txt"] = dec.objet.fillna("")
    dtxt_ok = dec.txt.map(lambda x: (not x.strip()) or bool(ELEC_WORDS.search(norm(x))))
    log["decp_excluded_cpv0931_but_object_not_electricity"] = int((~dtxt_ok).sum())
    dsup = dec.txt.map(supply_text_ok)
    log["decp_excluded_works_or_equipment_text"] = int((dtxt_ok & ~dsup).sum())
    dtxt_ok = dtxt_ok & dsup
    dec_excl = dec[~dtxt_ok][["objet"]].head(15).objet.tolist()
    log["decp_excluded_examples"] = dec_excl
    dec = dec[dtxt_ok].copy()
    dec_t = pd.DataFrame({
        "source": "DECP", "notice_id": dec.id.astype(str), "lot_id": "", "buyer_name": dec.buyer_name,
        "buyer_id_raw": dec.buyer_id_raw, "buyer_siret": dec.buyer_siret, "buyer_siren": dec.buyer_siren,
        "id_status": dec.id_status, "notif_date": dec.notif_date, "date_basis": "decp_dateNotification",
        "dispatch_date": to_date(dec.pub), "duration_months": dec.dur_num.where((dec.dur_num >= 1) & (dec.dur_num <= 120)),
        "duration_raw": dec.dur_num, "start_given": dec.start_given, "end_given": pd.NaT, "n_lots_notice": np.nan,
        "title_text": dec.objet.fillna(""), "desc_text": "", "txt": dec.txt, "cpv_main_elec": True, "type_contract": "U",
        "framework": dec.nature.eq("Accord-cadre"), "n_winners": dec.n_titul, "winner": dec.titulaire,
        "struct_price": dec.struct_price, "nature": dec.nature, "central_body": None,
        "value_eur": dec.amount.where(dec.amount > 0), "n_buyers": 1, "procedure": dec.procedure,
        "decp_file": dec.file, "id_accord_cadre": dec.id_accord_cadre, "n_modif": dec.n_modif,
        "value_kind": np.where(dec.nature.eq("Accord-cadre"), "framework_ceiling", "contract_amount"),
        "volume_mwh": np.nan, "volume_basis": None})
    for d_, nm in ((ted, "TED_CAN"), (ef, "EFORMS")):
        d_["source"] = nm
    cols = ["source", "notice_id", "lot_id", "buyer_name", "buyer_id_raw", "buyer_siret", "buyer_siren", "id_status",
            "notif_date", "date_basis", "dispatch_date", "duration_months", "start_given", "end_given", "n_lots_notice",
            "title_text", "desc_text", "txt", "cpv_main_elec", "type_contract", "framework", "n_winners", "winner",
            "struct_price", "nature", "value_eur", "value_kind", "volume_mwh", "volume_basis", "n_buyers",
            "buyer_town_raw"]
    for d_ in (ted, ef, dec_t):
        for c in cols:
            if c not in d_.columns:
                d_[c] = np.nan if c not in ("struct_price", "volume_basis", "buyer_town_raw") else None
    allr = pd.concat([dec_t[cols + ["procedure", "decp_file", "id_accord_cadre", "n_modif", "duration_raw"]],
                      ef[cols + ["all_sirens"]], ted[cols]], ignore_index=True)
    allr["value_eur"] = pd.to_numeric(allr.value_eur, errors="coerce")
    allr.loc[allr.value_eur <= 0, "value_eur"] = np.nan                 # -1, 0 placeholders
    allr["value_implausible"] = allr.value_eur > 1e9                    # e.g. DECP 1e14; kept but excluded from unit prices
    allr["n_buyers"] = allr.n_buyers.fillna(1)
    log["rows_all_sources_before_date_filter"] = {k: int(v) for k, v in allr.source.value_counts().items()}
    allr["notif_date"] = pd.to_datetime(allr.notif_date, errors="coerce")
    allr = allr[allr.notif_date.between(D0, D1)].copy()
    log["rows_after_date_filter_2018_2025"] = {k: int(v) for k, v in allr.source.value_counts().items()}
    # buyer type
    need = sorted(set(x for x in allr.buyer_siren.dropna() if x not in commune.index and x not in sir_set and x not in grp.index))
    cat = fetch_sirene_categories(need)
    log["sirene_category_lookup"] = {"sirens_requested_from_cache_or_api": len(need),
                                     "not_found": int((cat.loc[[x for x in need if x in cat.index]].categoriejuridiqueunitelegale == "NOTFOUND").sum())}
    types = [classify_buyer_row(s, n, commune, sir_set, grp, cat) for s, n in zip(allr.buyer_siren, allr.buyer_name)]
    allr["buyer_type"] = [t[0] for t in types]
    allr["buyer_type_method"] = [t[1] for t in types]
    # volume from text where not given (strict rules, see volume_from_text); eForms quantity field counted as total quantity
    vt = [volume_from_text(x, d) if v != v else (np.nan, None) for x, d, v in zip(allr.txt, allr.duration_months, allr.volume_mwh)]
    vol_new = pd.Series([a for a, _ in vt], index=allr.index)
    vol_why = pd.Series([b for _, b in vt], index=allr.index)
    m = allr.volume_mwh.isna() & vol_new.notna()
    allr.loc[m, "volume_mwh"] = vol_new[m]
    allr.loc[m, "volume_basis"] = vol_why[m]
    allr.loc[allr.volume_basis.fillna("").str.startswith("unit_unrecognised"), "volume_mwh"] = np.nan
    allr["volume_mwh_lenient"] = allr.volume_mwh.where(allr.volume_mwh.notna(), allr.txt.map(volume_from_text_lenient))
    allr.loc[allr.volume_basis.fillna("").str.startswith("unit_unrecognised"), "volume_mwh_lenient"] = np.nan
    allr["volume_text_rejected_reason"] = np.where(allr.volume_mwh.isna() & vol_why.fillna("").str.startswith("rejected"), vol_why, None)
    log["volume_text_rejections"] = {k: int(v) for k, v in allr.volume_text_rejected_reason.value_counts().items()}
    # price form from text (primary), structured DECP field (secondary)
    pf = allr.txt.map(price_form_text)
    allr["price_form_text"] = pf.map(lambda t: t[0])
    allr["price_form_text_rule"] = pf.map(lambda t: t[1])
    allr["price_form_struct"] = allr.struct_price.map(price_form_struct)
    allr = crosssource_dedup(allr, log)
    allr = derive_dates(allr)
    allr["half_year"] = allr.notif_date.map(half_year)
    allr["year"] = allr.notif_date.dt.year
    allr["row_id"] = np.arange(len(allr))
    return allr, log


def crosssource_dedup(allr, log):
    """DECP rows are the master. A TED/eForms row is a duplicate of a DECP row when it has the same buyer SIREN, a
    notification date within 90 days, and values within 3% (both present) or, if a value is missing, dates within 30 days.
    Each DECP row absorbs at most one TED/eForms row. Rows with no SIREN cannot be matched (kept)."""
    allr = allr.copy()
    allr["dup_of"] = np.nan
    allr["dup_rule"] = None
    dec = allr[(allr.source == "DECP") & allr.buyer_siren.notna()]
    by = defaultdict(list)
    for i, r in dec.iterrows():
        by[r.buyer_siren].append(i)
    used = set()
    stats = Counter()
    cand_rows = allr[(allr.source != "DECP") & allr.buyer_siren.notna()].sort_values(["source", "notif_date"])
    for i, r in cand_rows.iterrows():
        best, bs = None, None
        for j in by.get(r.buyer_siren, []):
            if j in used:
                continue
            dd = abs((allr.at[j, "notif_date"] - r.notif_date).days)
            vj, vi = allr.at[j, "value_eur"], r.value_eur
            if vj == vj and vi == vi:
                if dd <= 90 and abs(vj - vi) <= 0.03 * max(vj, vi):
                    score, rule = (0, dd), "value3pct_date90"
                else:
                    continue
            else:
                if dd <= 30:
                    score, rule = (1, dd), "date30_value_missing"
                else:
                    continue
            if bs is None or score < bs:
                best, bs, brule = j, score, rule
        if best is not None:
            used.add(best)
            allr.at[i, "dup_of"] = best
            allr.at[i, "dup_rule"] = brule
            stats[(r.source, brule)] += 1
    log["cross_source_duplicates"] = {f"{k[0]}|{k[1]}": v for k, v in stats.items()}
    # fill master from duplicate where master lacks a field (value, duration, volume, text)
    dups = allr[allr.dup_of.notna()]
    allr["also_in"] = ""
    for i, r in dups.iterrows():
        j = int(r.dup_of)
        allr.at[j, "also_in"] = (allr.at[j, "also_in"] + "+" + r.source).strip("+")
        for c in ("value_eur", "duration_months", "volume_mwh", "volume_basis", "value_kind", "start_given", "end_given"):
            if pd.isna(allr.at[j, c]) and not pd.isna(r[c]):
                allr.at[j, c] = r[c]
                if c == "value_eur":
                    allr.at[j, "value_kind"] = r.value_kind
        if r.title_text and len(str(r.title_text)) > 3:
            allr.at[j, "txt"] = (allr.at[j, "txt"] or "") + " || " + str(r.txt)
    allr["is_duplicate"] = allr.dup_of.notna()
    log["rows_before_cross_dedup"] = int(len(allr))
    out = allr[~allr.is_duplicate].copy()
    log["rows_after_cross_dedup"] = int(len(out))
    # recompute text rules for masters that received extra text
    pf = out.txt.map(price_form_text)
    out["price_form_text"] = pf.map(lambda t: t[0])
    out["price_form_text_rule"] = pf.map(lambda t: t[1])
    return out.reset_index(drop=True)


def derive_dates(d):
    d = d.copy()
    # start: given if plausible (between notification-12m and notification+36m), else computed = notification date
    sg = pd.to_datetime(d.start_given, errors="coerce")
    ok = sg.notna() & (sg >= d.notif_date - pd.DateOffset(months=12)) & (sg <= d.notif_date + pd.DateOffset(months=36))
    d["start_date"] = np.where(ok, sg, d.notif_date)
    d["start_date"] = pd.to_datetime(d.start_date)
    d["start_basis"] = np.where(ok, "given", "computed_as_notification_date")
    d["start_given_implausible"] = sg.notna() & ~ok
    eg = pd.to_datetime(d.end_given, errors="coerce")
    comp = d.start_date + pd.to_timedelta(0, unit="D")
    ends = []
    for s, m in zip(d.start_date, d.duration_months):
        ends.append(s + pd.DateOffset(months=int(round(m))) - pd.Timedelta(days=1) if m == m else pd.NaT)
    comp = pd.Series(ends, index=d.index)
    use_g = eg.notna() & (eg > d.start_date)
    d["end_date"] = np.where(use_g, eg, comp)
    d["end_date"] = pd.to_datetime(d.end_date)
    d["end_basis"] = np.where(use_g, "given", np.where(comp.notna(), "computed_start_plus_duration", "missing"))
    # eForms: duration may be missing while start and end are given
    d["duration_basis"] = np.where(d.duration_months.notna(), "given", "missing")
    m = d.duration_months.isna() & d.end_date.notna() & d.start_date.notna()
    d.loc[m, "duration_months"] = ((d.end_date - d.start_date).dt.days[m] / 30.44).round(1)
    d.loc[m, "duration_basis"] = "derived_from_given_start_and_end"
    d["duration_given"] = d.duration_months.notna()
    d["lot_structure"] = np.where(d.n_lots_notice.fillna(1) > 1, "multi_lot", "single_lot_or_na")
    return d


# ----------------------------------------------------------------------------------------------------------
# stage 3: commune-award links (set a, notice co-buyer lists, syndicate website lists, territory flag)
# ----------------------------------------------------------------------------------------------------------
RE_PREFIX = re.compile(r"^(?:mairie|commune|ville|municipalite|cne|mairie annexe)(?: nouvelle)?(?: de la| de l| du| des| de| d| la| le| les| l)? ")


def strip_commune_name(name):
    n = norm(name)
    m = RE_PREFIX.match(n)
    if not m:
        return None
    n = n[m.end():]
    n = re.sub(r"\b\d{2,3}\b$", "", n).strip()             # trailing department number "(59)"
    return n or None


def dep_of(siren, commune, grp):
    if siren in commune.index:
        d = str(commune.at[siren, "dep_code"])
        return d.zfill(2) if d.isdigit() and len(d) <= 2 else d
    if siren in grp.index:
        d = str(grp.at[siren, "dep"]).split(" - ")[0].strip()
        return d.zfill(2) if d.isdigit() and len(d) <= 2 else d
    return None


def build_links(tab, commune, grp, ban, scout):
    """Return a table of (commune_siren, row_id, via, unit) links."""
    links = []
    stats = Counter()
    # name index of communes: (dep, normalised name) -> list of sirens
    ci = commune.reset_index()
    ci["depn"] = ci.dep_code.astype(str).map(lambda d: d.zfill(2) if d.isdigit() and len(d) <= 2 else d)
    ci["nn"] = ci.com_name.map(norm)
    idx = defaultdict(list)
    for s, d, n in zip(ci.siren, ci.depn, ci.nn):
        idx[(d, n)].append(s)
    # (a) direct buyers: single-buyer rows whose buyer is a commune identified by SIREN
    a = tab[(tab.buyer_type == "commune") & tab.buyer_siren.notna() & (tab.n_buyers <= 1) & tab.buyer_siren.isin(commune.index)]
    for rid, s in zip(a.row_id, a.buyer_siren):
        links.append((s, rid, "direct", s, "siren"))
    stats["set_a_rows"] = len(a)
    # (b1) notice co-buyer lists
    mb = tab[(tab.n_buyers > 1) & tab.source.isin(["TED_CAN", "EFORMS"])]
    stats["multi_buyer_rows"] = len(mb)
    for _, r in mb.iterrows():
        sep = "---" if r.source == "TED_CAN" else " --- "
        names = [x.strip() for x in str(r.buyer_name).split(sep) if x.strip()]
        lead = r.buyer_siren if isinstance(r.buyer_siren, str) else None
        unit = lead or f"notice:{r.notice_id}"
        dep = dep_of(lead, commune, grp) if lead else None
        sirens_known = list(r.all_sirens) if isinstance(r.get("all_sirens"), list) else []
        got = set()
        # eForms: every valid buyer SIREN that is a commune is a verified co-buyer
        for sx in sirens_known:
            if sx in commune.index:
                got.add((sx, "siren_in_notice"))
                if dep is None:
                    dep = dep_of(sx, commune, grp)
        if lead and lead in commune.index:
            got.add((lead, "siren_in_notice"))
        towns = str(r.buyer_town_raw).split("---") if r.source == "TED_CAN" and r.buyer_town_raw else []
        for k, nm in enumerate(names):
            nn = strip_commune_name(nm)
            if not nn:
                continue
            stats["cobuyer_commune_like_names"] += 1
            if dep is None:
                stats["cobuyer_unresolved_no_dept"] += 1
                continue
            cand = idx.get((dep, nn), [])
            if len(cand) != 1:
                stats["cobuyer_unresolved_no_unique_match"] += 1
                continue
            if len(towns) == len(names):
                tn = re.sub(r"\bcedex\b.*|\(\d+\)|\d+", "", norm(towns[k])).strip()
                if tn and tn != nn and not (tn in nn or nn in tn):
                    stats["cobuyer_rejected_town_disagrees"] += 1
                    continue
            got.add((cand[0], "name_dept_unique"))
            stats["cobuyer_resolved_name_dept_unique"] += 1
        for sx, meth in got:
            links.append((sx, r.row_id, "notice_cobuyer", unit, meth))
    # (b2) syndicate website member lists (hand-scouted file)
    nb = ban[ban.cat_membre == "commune"]
    for ent in scout.get("syndicates", []):
        if not ent.get("members"):
            continue
        sg = ent["siren"]
        mem = nb[nb.siren_grp == sg]
        byname = defaultdict(list)
        for s, nme in zip(mem.siren_membre, mem.nom_membre):
            byname[norm(strip_commune_name("commune de " + str(nme)) or norm(nme))].append(s)
            byname[norm(nme)].append(s)
        rows = tab[(tab.buyer_siren == sg)]
        for nm in ent["members"]:
            key = norm(nm)
            cand = set(byname.get(key, []))
            if len(cand) == 1:
                sx = next(iter(cand))
                if sx in commune.index:
                    for rid in rows.row_id:
                        links.append((sx, rid, "syndicate_site", sg, "name_in_banatic_members_unique"))
                    stats["site_members_resolved"] += 1
            else:
                stats["site_members_unresolved"] += 1
    # flagged territory set: members (BANATIC) of an energy syndicate that is a buyer
    syn = tab[(tab.buyer_type == "energy_syndicate") & tab.buyer_siren.isin(grp.index)]
    tmem = nb.groupby("siren_grp").siren_membre.apply(list).to_dict()
    for rid, sg in zip(syn.row_id, syn.buyer_siren):
        for sx in tmem.get(sg, []):
            if sx in commune.index:
                links.append((sx, rid, "territory_flag", sg, "banatic_member"))
    L = pd.DataFrame(links, columns=["commune_siren", "row_id", "via", "unit", "method"]).drop_duplicates()
    return L, dict(stats)


def classify_cohorts(L, tab, via_sets, label, sens_lag_months=0, exclude_subsequent=False):
    """Commune-level classification from the awards linked via the given routes.
    R : an award with supply starting 2022-07-01..2023-06-30 (start = given or notification date + lag)
    L : an award notified before 2021-09-01 whose end (start + duration, or given end) is on/after 2023-12-01
    A commune with both is 'conflict' and belongs to neither cohort."""
    t = tab.set_index("row_id")
    x = L[L.via.isin(via_sets)].copy()
    x = x.join(t[["start_date", "notif_date", "end_date", "nature", "buyer_type", "start_basis"]], on="row_id")
    if exclude_subsequent:
        x = x[x.nature != "Marché subséquent"]
    st = x.start_date + (pd.DateOffset(months=sens_lag_months) if sens_lag_months else pd.Timedelta(0))
    en = x.end_date + (pd.DateOffset(months=sens_lag_months) if sens_lag_months else pd.Timedelta(0))
    x["is_R"] = (st >= "2022-07-01") & (st <= "2023-06-30")
    x["is_L"] = (x.notif_date < "2021-09-01") & (en >= "2023-12-01")
    x["has_date"] = x.notif_date.notna()
    x["has_end"] = x.end_date.notna()
    g = x.groupby("commune_siren").agg(R=("is_R", "any"), L=("is_L", "any"), n_awards=("row_id", "nunique"),
                                       usable=("has_end", "any"), any_date=("has_date", "any"))
    g["cohort"] = np.where(g.R & g.L, "conflict", np.where(g.R, "R", np.where(g.L, "L", "none")))
    # independent buyers: unit of the awards that put the commune in the cohort
    unit_R = x[x.is_R].groupby("commune_siren").unit.apply(set)
    unit_L = x[x.is_L].groupby("commune_siren").unit.apply(set)
    res = {"label": label, "communes_with_any_link": int(len(g)), "communes_with_computable_end": int(g.usable.sum())}
    for co, un in (("R", unit_R), ("L", unit_L)):
        cs = g.index[g.cohort == co]
        units = set().union(*[un[c] for c in cs if c in un.index]) if len(cs) else set()
        res[f"cohort_{co}"] = {"communes": int(len(cs)), "independent_buyers": int(len(units))}
    res["conflict_communes"] = int((g.cohort == "conflict").sum())
    res["none_communes"] = int((g.cohort == "none").sum())
    return g, res, x


# ----------------------------------------------------------------------------------------------------------
# stage 4: first stage on price
# ----------------------------------------------------------------------------------------------------------
W_SPIKE = ("2022-03-01", "2022-12-31")
W_BASE = ("2020-01-01", "2021-06-30")


def cr1_fit(y, x, cl):
    """OLS of y on [1, x] with CR1 cluster-robust variance; returns beta, se, F(=t^2), n, clusters."""
    X = np.column_stack([np.ones(len(y)), x])
    XtX_inv = np.linalg.inv(X.T @ X)
    b = XtX_inv @ X.T @ y
    e = y - X @ b
    codes, uniq = pd.factorize(cl)
    G = len(uniq)
    meat = np.zeros((2, 2))
    for g in range(G):
        idx = codes == g
        sg = X[idx].T @ e[idx]
        meat += np.outer(sg, sg)
    n, k = X.shape
    adj = (G / (G - 1)) * ((n - 1) / (n - k)) if G > 1 and n > k else np.nan
    V = adj * XtX_inv @ meat @ XtX_inv
    se = math.sqrt(V[1, 1]) if V[1, 1] > 0 else np.nan
    return float(b[1]), se, float((b[1] / se) ** 2) if se == se and se > 0 else np.nan, n, G


def first_stage(tab, volcol="volume_mwh"):
    t = tab.copy()
    t["volume_mwh"] = t[volcol]
    t["buyer_key"] = t.buyer_siren.fillna(t.buyer_name.map(norm))
    res = {}
    plan_pop = t.buyer_type.isin(["commune", "intercommunal", "energy_syndicate"])
    elig = (t.value_eur > 0) & (t.value_eur <= 1e9) & (t.volume_mwh > 0) & (t.value_kind != "framework_ceiling")
    t["unit_price"] = np.where(elig, t.value_eur / t.volume_mwh, np.nan)
    res["awards_total"] = int(len(t))
    res["awards_plan_population_3_buyer_types"] = int(plan_pop.sum())
    res["with_value"] = int(t.value_eur.notna().sum())
    res["with_volume"] = int(t.volume_mwh.notna().sum())
    res["with_value_and_volume_any"] = int((t.value_eur.notna() & t.volume_mwh.notna()).sum())
    res["unit_price_computable_eligible_all"] = int(t.unit_price.notna().sum())
    res["unit_price_computable_share_all"] = float(t.unit_price.notna().mean())
    res["unit_price_computable_eligible_plan_pop"] = int(t.unit_price[plan_pop].notna().sum())
    res["unit_price_computable_share_plan_pop"] = float(t.unit_price[plan_pop].notna().mean())
    res["volume_basis_counts"] = {k: int(v) for k, v in t.volume_basis.fillna("none").str.split(":").str[0].str.replace(r"^\d.*", "given_field", regex=True).value_counts().items()}
    # plausibility trim (EUR/MWh): outside [10, 2000] set aside, reported
    ok = t.unit_price.between(10, 2000)
    res["unit_price_outside_10_2000_eur_mwh"] = int((t.unit_price.notna() & ~ok).sum())
    t["unit_price_ok"] = np.where(ok, t.unit_price, np.nan)
    # distribution by half-year
    rows = []
    for hy in [f"{y}H{h}" for y in range(2018, 2026) for h in (1, 2)]:
        v = t.loc[t.half_year == hy, "unit_price_ok"].dropna()
        rows.append({"half_year": hy, "N": int(len(v)), "median": float(v.median()) if len(v) else None,
                     "q25": float(v.quantile(.25)) if len(v) else None, "q75": float(v.quantile(.75)) if len(v) else None,
                     "n_buyers": int(t.loc[(t.half_year == hy) & t.unit_price_ok.notna(), "buyer_key"].nunique())})
    res["by_half_year"] = rows
    sp = t[(t.notif_date >= W_SPIKE[0]) & (t.notif_date <= W_SPIKE[1]) & t.unit_price_ok.notna()]
    bs = t[(t.notif_date >= W_BASE[0]) & (t.notif_date <= W_BASE[1]) & t.unit_price_ok.notna()]
    res["window_spike_2022_03_2022_12"] = {"N": int(len(sp)), "buyers": int(sp.buyer_key.nunique()),
                                          "median": float(sp.unit_price_ok.median()) if len(sp) else None}
    res["window_base_2020_01_2021_06"] = {"N": int(len(bs)), "buyers": int(bs.buyer_key.nunique()),
                                         "median": float(bs.unit_price_ok.median()) if len(bs) else None}
    if len(sp) and len(bs):
        res["median_ratio_spike_over_base"] = float(sp.unit_price_ok.median() / bs.unit_price_ok.median())
    else:
        res["median_ratio_spike_over_base"] = None
    d = pd.concat([sp.assign(z=1.0), bs.assign(z=0.0)])
    if len(sp) >= 2 and len(bs) >= 2 and d.buyer_key.nunique() >= 3:
        b, se, F, n, G = cr1_fit(np.log(d.unit_price_ok.values), d.z.values, d.buyer_key.values)
        res["first_stage_regression"] = {"beta_log_price": b, "se_clustered": se, "F": F, "n": int(n), "clusters": int(G)}
    else:
        res["first_stage_regression"] = {"F": None, "note": "not computable: fewer than 2 awards in one window or fewer than 3 buyers",
                                         "n_spike": int(len(sp)), "n_base": int(len(bs))}
    # context: where unit prices exist by year (all, unrestricted dates)
    res["unit_price_N_by_year"] = {int(k): int(v) for k, v in t[t.unit_price_ok.notna()].groupby("year").size().items()}
    return res, t


# ----------------------------------------------------------------------------------------------------------
# stage 5: covariates, balance, attrition
# ----------------------------------------------------------------------------------------------------------
BAND_MID = {"0 salarié": 0.5, "1 ou 2 salariés": 1.5, "3 à 5 salariés": 4, "6 à 9 salariés": 7.5, "10 à 19 salariés": 14.5,
            "20 à 49 salariés": 34.5, "50 à 99 salariés": 74.5, "100 à 199 salariés": 149.5, "200 à 249 salariés": 224.5,
            "250 à 499 salariés": 374.5, "500 à 999 salariés": 749.5, "1 000 à 1 999 salariés": 1499.5,
            "2 000 à 4 999 salariés": 3499.5, "5 000 à 9 999 salariés": 7499.5, "10 000 salariés et plus": 10000}
BAND_GROUP = {"0 salarié": "0-2", "1 ou 2 salariés": "0-2", "3 à 5 salariés": "3-5", "6 à 9 salariés": "6-9",
              "10 à 19 salariés": "10-19", "20 à 49 salariés": "20-49", "50 à 99 salariés": "50-99",
              "100 à 199 salariés": "100+", "200 à 249 salariés": "100+", "250 à 499 salariés": "100+",
              "500 à 999 salariés": "100+", "1 000 à 1 999 salariés": "100+", "2 000 à 4 999 salariés": "100+",
              "5 000 à 9 999 salariés": "100+", "10 000 salariés et plus": "100+"}


def commune_covariates(ident, sir, ban):
    c = ident.drop_duplicates("siren").copy()
    c = c[c.pop_2021.notna() | c.receipts_2021.notna()].copy()        # communes present in the OFGL 2021 file
    # electricity spending, account 60612, principal budget (cbudg 1), 2019-2021, net debit; missing rows are NOT zeros
    parts = []
    for y in (2019, 2020, 2021):
        a = pd.read_csv(f"{LF}/dgfip_balances/balances_communes_{y}_compte60612.csv", dtype=str, sep=None, engine="python",
                        encoding="utf-8-sig")
        a = a[a.cbudg == "1"].copy()
        a["siren"] = a.siren.str.zfill(9)
        a["amt"] = pd.to_numeric(a.sd, errors="coerce").fillna(0) - pd.to_numeric(a.sc, errors="coerce").fillna(0)
        parts.append(a.groupby("siren").amt.sum().rename(y))
    el = pd.concat(parts, axis=1)
    c = c.merge(el.mean(axis=1).rename("elec_mean_2019_2021").reset_index(), on="siren", how="left")
    c["elec_years_available"] = c.siren.map(el.notna().sum(axis=1))
    c["elec_pc"] = c.elec_mean_2019_2021 / c.pop_2021
    # lighting competence membership (BANATIC): commune is a member of a groupement exercising competence 1030
    m = ban[(ban.cat_membre == "commune") & ban.comp_1030_eclairage_public.isin(["OUI", "délégué", "avec intérêt communautaire"])]
    c["lighting_comp"] = c.siren.isin(set(m.siren_membre)).astype(float)
    c["in_banatic"] = c.siren.isin(set(ban[ban.cat_membre == "commune"].siren_membre)).astype(float)
    sb = sir.drop_duplicates("siren").set_index("siren")
    c["band_label"] = c.siren.map(sb.trancheeffectifsunitelegale)
    c["band_mid"] = c.band_label.map(BAND_MID)
    c["band_group"] = c.band_label.map(BAND_GROUP).fillna("non-employer/unknown")
    c["band_year"] = c.siren.map(sb.anneeeffectifsunitelegale)
    c["log_pop"] = np.log(c.pop_2021.where(c.pop_2021 > 0))
    c["log_receipts"] = np.log(c.receipts_2021.where(c.receipts_2021 > 0))
    c["log_personnel"] = np.log(c.personnel_2021.where(c.personnel_2021 > 0))
    c["log1p_elec_pc"] = np.log1p(c.elec_pc.where(c.elec_pc >= 0))
    c["log_headcount_mid"] = np.log(c.band_mid)
    return c


COVS = ["log_pop", "log_receipts", "log_personnel", "log1p_elec_pc", "lighting_comp", "log_headcount_mid"]
COVS_RAW = {"log_pop": "pop_2021", "log_receipts": "receipts_2021", "log_personnel": "personnel_2021",
            "log1p_elec_pc": "elec_pc", "lighting_comp": "lighting_comp", "log_headcount_mid": "band_mid"}


def std_diffs(cov, g, label):
    """Standardised difference R vs L after region fixed effects: beta on 1{R} in x ~ 1{R} + region dummies, divided by
    the pooled SD of x in the two cohorts. Variables in logs (primary) and in raw units (secondary)."""
    s = g[g.cohort.isin(["R", "L"])].join(cov.set_index("siren"), how="left")
    out = {"label": label, "n_R": int((s.cohort == "R").sum()), "n_L": int((s.cohort == "L").sum()), "vars": {}}
    if out["n_R"] < 2 or out["n_L"] < 2:
        out["note"] = "fewer than 2 communes in a cohort"
        return out
    reg = pd.get_dummies(s.reg_code.fillna("NA"), drop_first=True).astype(float)
    for v in COVS:
        for nm, col in ((v, v), (v + "__raw_units", COVS_RAW[v])):
            d = s[["cohort", col]].join(reg).dropna()
            if len(d) < 6 or d.cohort.nunique() < 2:
                out["vars"][nm] = None
                continue
            y = d[col].values.astype(float)
            Z = d.drop(columns=["cohort", col]).values.astype(float)
            Z = Z[:, Z.std(axis=0) > 0] if Z.shape[1] else Z
            Xm = np.column_stack([np.ones(len(d)), (d.cohort == "R").astype(float).values, Z])
            beta = np.linalg.lstsq(Xm, y, rcond=None)[0]
            bR = beta[1]
            sd = y.std(ddof=1)
            raw_diff = (y[(d.cohort == "R").values].mean() - y[(d.cohort == "L").values].mean()) / sd if sd > 0 else np.nan
            out["vars"][nm] = {"n": int(len(d)), "std_diff_region_fe": float(bR / sd) if sd > 0 else None,
                               "std_diff_unadjusted": float(raw_diff), "mean_R": float(y[(d.cohort == "R").values].mean()),
                               "mean_L": float(y[(d.cohort == "L").values].mean())}
    prim = [abs(v["std_diff_region_fe"]) for k, v in out["vars"].items() if v and not k.endswith("__raw_units") and v["std_diff_region_fe"] == v["std_diff_region_fe"]]
    out["max_abs_std_diff_primary_logs"] = max(prim) if prim else None
    raw = [abs(v["std_diff_region_fe"]) for k, v in out["vars"].items() if v and k.endswith("__raw_units") and v["std_diff_region_fe"] == v["std_diff_region_fe"]]
    out["max_abs_std_diff_raw_units"] = max(raw) if raw else None
    return out


def attrition(cov, g_usable, g_assigned):
    """Share of communes with a usable contract date (set a + verified b, computable end date), by headcount band group."""
    c = cov.copy()
    c["usable"] = c.siren.isin(g_usable)
    c["assigned"] = c.siren.isin(g_assigned)
    order = ["0-2", "3-5", "6-9", "10-19", "20-49", "50-99", "100+", "non-employer/unknown"]
    rows = []
    for b in order:
        s = c[c.band_group == b]
        rows.append({"band": b, "communes": int(len(s)), "usable_contract_date": int(s.usable.sum()),
                     "share_usable": float(s.usable.mean()) if len(s) else None,
                     "assigned_to_R_or_L": int(s.assigned.sum()), "share_assigned": float(s.assigned.mean()) if len(s) else None})
    rows.append({"band": "all", "communes": int(len(c)), "usable_contract_date": int(c.usable.sum()),
                 "share_usable": float(c.usable.mean()), "assigned_to_R_or_L": int(c.assigned.sum()),
                 "share_assigned": float(c.assigned.mean())})
    return rows


# ----------------------------------------------------------------------------------------------------------
# hand check of the price-form text rule
# ----------------------------------------------------------------------------------------------------------
HC_SAMPLE = f"{CON}/hand_check_price_form_sample.csv"
HC_LABELS = f"{CON}/hand_check_price_form_labels.json"


def hand_check(tab):
    t = tab.copy()
    t["text_for_check"] = t.txt.fillna("").str.replace(r"\s+", " ", regex=True).str.strip()
    t["hc_key"] = t.source + "|" + t.notice_id.astype(str) + "|" + t.lot_id.astype(str)
    has = t[t.text_for_check.str.len() >= 20]
    rng = np.random.default_rng(RNG_SEED)
    A = has.iloc[rng.choice(len(has), size=min(40, len(has)), replace=False)]
    B_all = t[t.price_form_text.isin(["fixed", "indexed"])]
    B = B_all.iloc[rng.choice(len(B_all), size=min(40, len(B_all)), replace=False)] if len(B_all) else B_all
    samp = pd.concat([A.assign(sample="A_random_rows_with_text"), B.assign(sample="B_rows_classified_fixed_or_indexed")])
    samp = samp.drop_duplicates("row_id")
    samp[["hc_key", "row_id", "sample", "source", "price_form_text", "price_form_text_rule", "price_form_struct", "text_for_check"]].assign(
        text_for_check=samp.text_for_check.str[:700]).to_csv(HC_SAMPLE, index=False)
    out = {"sample_file": HC_SAMPLE, "rows_with_text_ge_20_chars": int(len(has)), "rows_without_usable_text": int(len(t) - len(has)),
           "n_A": int(len(A)), "n_B": int(len(B)), "B_pool_size": int(len(B_all))}
    if os.path.exists(HC_LABELS):
        lab = json.load(open(HC_LABELS))["labels"]
        for nm, S in (("A", A), ("B", B)):
            pairs = [(r.price_form_text, lab[r.hc_key]) for r in S.itertuples() if r.hc_key in lab]
            n = len(pairs)
            err = sum(1 for a, b in pairs if a != b)
            out[f"{nm}_labelled"] = n
            out[f"{nm}_errors"] = err
            out[f"{nm}_error_rate"] = err / n if n else None
            out[f"{nm}_confusion"] = {f"rule={a}|hand={b}": c for (a, b), c in Counter(pairs).items()}
        # among rows where the hand label is fixed or indexed (what the rule should find): recall
        pairsA = [(r.price_form_text, lab[r.hc_key]) for r in A.itertuples() if r.hc_key in lab]
        pos = [p for p in pairsA if p[1] in ("fixed", "indexed")]
        out["A_hand_labelled_fixed_or_indexed"] = len(pos)
        out["A_of_which_rule_found_correctly"] = sum(1 for a, b in pos if a == b)
    return out


# ----------------------------------------------------------------------------------------------------------
# stage 6: everything -> JSON
# ----------------------------------------------------------------------------------------------------------
def main_build():
    t0 = time.time()
    ref = load_ref()
    ident, sir, ban = ref
    res = {"run_date": "2026-12-05", "plan": "results/revival/R50_LIGHTING_CONTRACT_TIMING_DESIGN_PHASE.md",
           "outcome_data_loaded": "none (no night-light, radiance, switch-off or class-code file is read by this script)",
           "pre_stated_interpretations": {
               "notification_date": "DECP dateNotification; TED CAN contract award date (DT_AWARD) else dispatch date; eForms contract conclusion date else dispatch date",
               "supply_start": "given start date when present and within [-12, +36] months of notification, else computed = notification date",
               "end_date": "given end date, else start + duration in months - 1 day",
               "cohort_R": "commune with an award whose start is in 2022-07-01..2023-06-30",
               "cohort_L": "commune with an award notified before 2021-09-01 whose end is on/after 2023-12-01",
               "both": "a commune in both is 'conflict' and belongs to neither cohort",
               "independent_buyer": "a commune buying alone = itself; a group (notice co-buyers, syndicate list) = the lead/coordinator once",
               "stop_rule_2_population": "awards of the three buyer types commune, intercommunal body, energy syndicate",
               "stop_rule_3_primary": "region-FE standardised difference on log variables (raw units reported); judged on max |diff| across the six covariates",
               "stop_rule_4": "judged on the text rule: PASS needs fixed/(fixed+indexed) >= 2/3 among locked-cohort awards AND at least 30 classified awards; with fewer, 'not decidable' counts as FAIL. The DECP structured price-type field is reported next to it"}}
    # ---- table
    tab, blog = build_table(ref)
    res["build_log"] = blog
    res["structural_siren_insee_check"] = structural_insee_check(ident)
    cols_drop = [c for c in ("all_sirens",) if c in tab.columns]
    tab.drop(columns=cols_drop).to_parquet(f"{CON}/contract_table_2018_2025.parquet", index=False)
    # counts
    ft = tab.copy()
    ft["src_set"] = ft.source + np.where(ft.also_in.fillna("") != "", "+" + ft.also_in, "")
    res["table"] = {
        "rows": int(len(tab)), "distinct_buyer_sirens": int(tab.buyer_siren.nunique()),
        "by_primary_source": {k: int(v) for k, v in tab.source.value_counts().items()},
        "by_source_membership": {k: int(v) for k, v in ft.src_set.value_counts().items()},
        "by_year": {int(k): int(v) for k, v in tab.year.value_counts().sort_index().items()},
        "by_buyer_type": {k: int(v) for k, v in tab.buyer_type.value_counts().items()},
        "by_year_x_buyer_type": {int(y): {k: int(v) for k, v in g.buyer_type.value_counts().items()} for y, g in tab.groupby("year")},
        "by_source_x_buyer_type": {s: {k: int(v) for k, v in g.buyer_type.value_counts().items()} for s, g in tab.groupby("source")},
        "buyer_type_method": {k: int(v) for k, v in tab.buyer_type_method.str.replace(r"_\d{4}$", "", regex=True).value_counts().items()},
        "nature": {str(k): int(v) for k, v in tab.nature.value_counts(dropna=False).items()},
        "lot_structure": {k: int(v) for k, v in tab.lot_structure.value_counts().items()},
        "multi_buyer_rows": int((tab.n_buyers > 1).sum()),
        "id_status_by_source": {s: {k: int(v) for k, v in g.id_status.fillna("na").value_counts().items()} for s, g in tab.groupby("source")},
    }
    cov_fields = {
        "buyer_name": tab.buyer_name.notna() & (tab.buyer_name.astype(str).str.len() > 0),
        "buyer_siren_valid": tab.buyer_siren.notna(), "buyer_siret_14": tab.buyer_siret.notna(),
        "notification_date": tab.notif_date.notna(),
        "duration_given_or_derived": tab.duration_months.notna(),
        "duration_given_in_source": tab.duration_basis.eq("given"),
        "start_given": tab.start_basis.eq("given"), "end_given": tab.end_basis.eq("given"),
        "end_computable": tab.end_date.notna(), "value_eur": tab.value_eur.notna(),
        "value_not_ceiling_not_implausible": tab.value_eur.notna() & tab.value_kind.ne("framework_ceiling") & ~tab.value_implausible,
        "volume_mwh": tab.volume_mwh.notna(), "price_form_text_fixed_or_indexed": tab.price_form_text.isin(["fixed", "indexed"]),
        "price_form_decp_structured": tab.price_form_struct.notna()}
    res["table"]["field_coverage"] = {}
    for k, m in cov_fields.items():
        res["table"]["field_coverage"][k] = {"all": int(m.sum()), "share_all": float(m.mean()),
            "commune": int(m[tab.buyer_type == "commune"].sum()), "intercommunal": int(m[tab.buyer_type == "intercommunal"].sum()),
            "energy_syndicate": int(m[tab.buyer_type == "energy_syndicate"].sum()),
            "plan_population_share": float(m[tab.buyer_type.isin(["commune", "intercommunal", "energy_syndicate"])].mean())}
    res["table"]["duration_months_quartiles_given"] = {k: float(v) for k, v in tab.duration_months.quantile([.1, .25, .5, .75, .9]).items()}
    res["table"]["duration_raw_gt_120_or_le_0_set_missing_decp"] = int(((tab.get("duration_raw") > 120) | (tab.get("duration_raw") <= 0)).sum())
    res["table"]["price_form_text"] = {k: int(v) for k, v in tab.price_form_text.value_counts().items()}
    res["table"]["price_form_text_rule_detail"] = {k: int(v) for k, v in tab.price_form_text_rule.value_counts().items()}
    res["table"]["price_form_struct_decp"] = {str(k): int(v) for k, v in tab.price_form_struct.value_counts(dropna=False).items()}
    cross = pd.crosstab(tab.price_form_text, tab.price_form_struct.fillna("none"))
    res["table"]["price_form_text_x_struct"] = {a: {b: int(cross.at[a, b]) for b in cross.columns} for a in cross.index}
    res["price_form_rules"] = {"FIXED_PAT": FIXED_PAT.pattern, "INDEX_PAT": INDEX_PAT.pattern, "NEG_INDEX_(counts as fixed marker)": NEG_INDEX.pattern,
                               "logic": "text normalised (lower case, accents removed); negated-index phrases count as fixed and are removed; fixed only -> fixed; index only -> indexed; both or neither -> unclear; DECP structured field: ferme -> fixed, revisable -> indexed, actualisable alone -> updatable"}
    res["hand_check_price_form"] = hand_check(tab)
    # ---- links and cohorts
    scout = json.load(open(f"{CON}/syndicate_member_scout.json"))
    commune, sir_set, grp = build_ref_maps(ident, sir, ban)
    L, lstats = build_links(tab, commune, grp, ban, scout)
    res["links"] = {"stats": lstats, "by_via": {k: int(v) for k, v in L.via.value_counts().items()},
                    "by_via_method": {f"{a}|{b}": int(v) for (a, b), v in L.groupby(["via", "method"]).size().items()}}
    L.to_parquet(f"{CON}/commune_award_links.parquet", index=False)
    # syndicate scouting summary + recomputed ranking
    s = tab[(tab.buyer_type == "energy_syndicate") & tab.buyer_siren.notna()].copy()
    s["v"] = s.value_eur.where(s.value_eur <= 1e9)
    rank = s.groupby("buyer_siren").agg(n=("row_id", "size"), value=("v", "sum")).sort_values("value", ascending=False)
    top15 = list(rank.index[:15])
    res["syndicate_scout"] = {"energy_syndicates_with_siren_in_table": int(len(rank)), "top15_sirens_by_value": top15,
                              "scouted_sirens": [e["siren"] for e in scout["syndicates"]],
                              "scouted_equals_top15": set(top15) == set(e["siren"] for e in scout["syndicates"]),
                              "member_lists_found": int(sum(1 for e in scout["syndicates"] if e["members"])),
                              "results": [{"siren": e["siren"], "name": e["name"], "result": e["result"], "opened": e["opened"]} for e in scout["syndicates"]],
                              "protocol": scout["protocol"]}
    cov = commune_covariates(ident, sir, ban)
    cov.to_parquet(f"{CON}/commune_covariates.parquet", index=False)
    sets = {"set_a_direct_buyers": ["direct"], "set_b_verified_notice_cobuyers": ["notice_cobuyer"],
            "set_b_verified_syndicate_site_lists": ["syndicate_site"],
            "set_b_verified_all": ["notice_cobuyer", "syndicate_site"],
            "union_a_plus_verified_b": ["direct", "notice_cobuyer", "syndicate_site"],
            "flagged_territory_only": ["territory_flag"]}
    res["cohorts"] = {}
    G = {}
    for k, v in sets.items():
        g, r, x = classify_cohorts(L, tab, v, k)
        G[k] = (g, x)
        res["cohorts"][k] = r
    # sensitivities for the union set
    res["cohorts_sensitivity_union"] = {}
    for nm, kw in (("supply_start_plus_2_months", {"sens_lag_months": 2}), ("excluding_subsequent_contracts", {"exclude_subsequent": True}),
                   ("start_plus_6_months", {"sens_lag_months": 6})):
        _, r, _ = classify_cohorts(L, tab, sets["union_a_plus_verified_b"], nm, **kw)
        res["cohorts_sensitivity_union"][nm] = r
    _, r, _ = classify_cohorts(L, tab, sets["set_a_direct_buyers"], "a_excl_subsequent", exclude_subsequent=True)
    res["cohorts_sensitivity_a_excl_subsequent"] = r
    # cohort source split of the union: how many R/L communes by source of the contract row
    gU, xU = G["union_a_plus_verified_b"]
    res["union_awards_source_split"] = {}
    for co, flag in (("R", "is_R"), ("L", "is_L")):
        xs = xU[xU[flag]].merge(tab[["row_id", "source"]], on="row_id")
        res["union_awards_source_split"][co] = {k: int(v) for k, v in xs.drop_duplicates("row_id").source.value_counts().items()}
    # ---- first stage
    fs, tab2 = first_stage(tab)
    res["first_stage"] = fs
    fs_len, _ = first_stage(tab, "volume_mwh_lenient")
    res["first_stage_sensitivity_lenient_text_volume"] = {k: v for k, v in fs_len.items() if k not in ("by_half_year", "volume_basis_counts")}
    res["first_stage_sensitivity_lenient_text_volume"]["by_half_year"] = fs_len["by_half_year"]
    res["metered_scout"] = {
        "folder": "/home/user/zdata/fr_lighting/metered_scout/", "source_log": "SOURCES.md in that folder",
        "reached": ["opendata.agenceore.fr (Agence ORE) dataset consommation-annuelle-d-electricite-et-gaz-par-commune, 3,787,334 rows, 2011-2025, MWh by commune x year x operator x sector (x NAF2), 2018 onward finer",
                    "opendata.enedis.fr (data.enedis.fr redirects there) dataset consommation-electrique-par-secteur-dactivite-commune, same structure, 3,763,258 rows"],
        "public_lighting_separate_category": False,
        "note": "sectors are residential, tertiary, industry, agriculture, unknown; NAF2 84 (public administration) is the closest category (13,853 commune-operator rows in 2021, 2018-2021 counts in coverage_counts_2018_2021.json); whether street lighting sits in NAF 84 is NOT VERIFIED",
        "sample_downloaded": "sample_ore_elec_naf84_dept14_2019_2021.json (Calvados, 2019 and 2021, 100 rows per year)",
        "analysis_after_2021_by_cohort": "none"}
    # ---- balance
    res["balance"] = {}
    for k in ("set_a_direct_buyers", "set_b_verified_all", "union_a_plus_verified_b"):
        g, _ = G[k]
        res["balance"][k] = std_diffs(cov, g, k)
    # ---- attrition
    gU_ = G["union_a_plus_verified_b"][0]
    usable = set(gU_.index[gU_.usable])
    assigned = set(gU_.index[gU_.cohort.isin(["R", "L"])])
    res["attrition"] = {"universe": "communes present in the OFGL 2021 file (one row per SIREN)", "headcount_band_reference_year": "2024 (Sirene band; not 2021)",
                        "usable_means": "commune linked to an award (set a or verified b) with a computable end date",
                        "by_band": attrition(cov, usable, assigned)}
    res["attrition"]["band_missing_or_nonemployer_share_of_communes"] = float((cov.band_group == "non-employer/unknown").mean())
    # ---- stop rules
    U = res["cohorts"]["union_a_plus_verified_b"]
    A = res["cohorts"]["set_a_direct_buyers"]
    r1 = {"judged_on": "union of set (a) and verified part of set (b); both cohorts need >= 30 independent buyers and >= 1000 communes",
          "cohort_R_renewed_2022-07..2023-06": U["cohort_R"], "cohort_L_locked_to_2023-12": U["cohort_L"],
          "set_a_alone": {"R": A["cohort_R"], "L": A["cohort_L"]},
          "flagged_territory_set_not_counted": res["cohorts"]["flagged_territory_only"]}
    r1["PASS"] = bool(U["cohort_R"]["independent_buyers"] >= 30 and U["cohort_R"]["communes"] >= 1000 and
                      U["cohort_L"]["independent_buyers"] >= 30 and U["cohort_L"]["communes"] >= 1000)
    rr = fs["first_stage_regression"]
    r2 = {"judged_on": "share of plan-population awards with unit price; ratio of median unit price notified 2022-03..2022-12 over 2020-01..2021-06; buyer-clustered F",
          "share_unit_price_computable_plan_population": fs["unit_price_computable_share_plan_pop"],
          "median_ratio": fs["median_ratio_spike_over_base"], "F": rr.get("F"), "first_stage_regression": rr}
    r2["PASS"] = bool(fs["unit_price_computable_share_plan_pop"] >= 0.5 and fs["median_ratio_spike_over_base"] is not None and
                      fs["median_ratio_spike_over_base"] >= 1.5 and rr.get("F") is not None and rr["F"] > 20)
    bU = res["balance"]["union_a_plus_verified_b"]
    r3 = {"judged_on": "max |standardised difference| after region FE, log variables, union set; raw-unit version and set (a) alone reported",
          "max_abs_union": bU.get("max_abs_std_diff_primary_logs"), "max_abs_union_raw_units": bU.get("max_abs_std_diff_raw_units"),
          "max_abs_set_a": res["balance"]["set_a_direct_buyers"].get("max_abs_std_diff_primary_logs"),
          "n_R_n_L_union": [bU["n_R"], bU["n_L"]]}
    r3["PASS"] = bool(r3["max_abs_union"] is not None and r3["max_abs_union"] < 0.2)
    lock_rows = xU[xU.is_L & xU.commune_siren.isin(gU_.index[gU_.cohort == "L"])].drop_duplicates("row_id")
    lt = tab.set_index("row_id").loc[lock_rows.row_id]
    nf, ni = int((lt.price_form_text == "fixed").sum()), int((lt.price_form_text == "indexed").sum())
    sf, si, su, sm = [int((lt.price_form_struct == k).sum()) for k in ("fixed", "indexed", "updatable", "mixed")]
    r4 = {"judged_on": "text rule: fixed/(fixed+indexed) among unique awards that lock the L-cohort communes; need >= 2/3 and >= 30 classified awards",
          "locked_awards": int(len(lt)), "text_fixed": nf, "text_indexed": ni, "text_unclear": int(len(lt) - nf - ni),
          "text_fixed_share_of_classified": (nf / (nf + ni)) if nf + ni else None,
          "structured_decp": {"fixed": sf, "indexed": si, "updatable": su, "mixed": sm, "none": int(len(lt) - sf - si - su - sm),
                              "fixed_share_of_fixed_plus_indexed": (sf / (sf + si)) if sf + si else None,
                              "fixed_plus_updatable_share_of_all_classified": ((sf + su) / (sf + si + su + sm)) if sf + si + su + sm else None}}
    r4["PASS"] = bool((nf + ni) >= 30 and (nf / (nf + ni)) >= 2 / 3) if nf + ni else False
    res["stop_rules"] = {"rule_1_buyers_and_communes": r1, "rule_2_price_first_stage": r2, "rule_3_balance": r3, "rule_4_fixed_price_share": r4,
                         "all_pass": bool(r1["PASS"] and r2["PASS"] and r3["PASS"] and r4["PASS"])}
    tab2.drop(columns=cols_drop, errors="ignore").to_parquet(f"{CON}/contract_table_2018_2025.parquet", index=False)
    res["runtime_seconds"] = round(time.time() - t0, 1)
    os.makedirs(os.path.dirname(OUT_JSON), exist_ok=True)
    json.dump(res, open(OUT_JSON, "w"), indent=1, default=lambda o: None if (isinstance(o, float) and math.isnan(o)) else (o.item() if hasattr(o, "item") else str(o)))
    print("written", OUT_JSON, res["runtime_seconds"], "s")
    print(json.dumps(res["stop_rules"], indent=1, default=str)[:3000])


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "all"
    if mode in ("fetch", "all"):
        fetch()
    if mode in ("build", "all"):
        main_build()
