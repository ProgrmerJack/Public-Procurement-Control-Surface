"""R81: the 2023 school-bus lottery as drawn. Rebuild of the announced list from the agency's May 2024 state news releases, and the plan's count gate G1-G5.
Executes results/revival/R81_LOTTERY_2023_AS_DRAWN_PLAN.md as limited by the executor brief.

NOT done and not to be done here: any bus outcome (buses awarded, ordered, delivered, operating) or any project status tabulated by arm (announced versus waitlisted).
The award table export is used only for identity matching and the reconciliation counts named in the plan (the 'Project Status' and bus-count columns are never read).

How the releases were obtained (NOT done by this script; it only reads the saved files): plain GET requests (curl, cookie jar, redirects followed, no change of user agent)
to https://www.epa.gov/node/<N> for node numbers 288600-291300, reading the redirect target (slug), then saving each school-bus rebate release unmodified to
/home/user/zdata/school_bus/epa_sel2023/releases/ . The agency's news-release search pages returned a bot-challenge (HTTP 202, empty body, x-amzn-waf-action: challenge)
and were NOT used or bypassed; the agency's sitemap.xml (static) was used to cross-check slugs. See epa_sel2023/SOURCES.md.

Run:  python3 -I scripts/revival/r81_lottery_2023_as_drawn.py
Output: results/revival/r81_lottery_2023_as_drawn.json, results/revival/r81_announced_2023.csv, results/revival/r81_announced_2023.sha256
Downloaded files are untrusted data: they are only read as text, nothing in them is followed or executed.
"""
import csv, hashlib, html, json, re, subprocess, zipfile
from collections import Counter, defaultdict
from pathlib import Path
import pandas as pd

ROOT = Path("/home/user/Public-Procurement-Control-Surface")
ZD = Path("/home/user/zdata/school_bus")
REL = ZD / "epa_sel2023" / "releases"
EXPORT = next((ZD / "epa_awards_export_user" / "raw").glob("*.xlsx"))
WL23 = ZD / "epa" / "derived" / "waitlist_2023_parsed_from_pdf.csv"
PRIO23 = ZD / "epa" / "raw" / "fy23-csb-rebates-prioritized-detailed-list-2023-09.xlsx"
DIRZIP = ZD / "nces" / "raw" / "ccd_lea_029_2122_w_1a_071722.zip"      # CCD LEA directory 2021-22 (as in r54.load_covariates)
REPORT4 = ZD / "epa" / "reports" / "420r25004.pdf"
OIG = ZD / "epa" / "reports" / "_epaoig_20240731-24-e-0050_osre-fy23-0099.pdf"
OUT = ROOT / "results" / "revival"

# ----------------------------------------------------------------------------- helpers copied (not edited) from scripts/revival/r68_award_records.py
def norm(x):
    x = str(x).upper().replace("&", " AND ")
    x = re.sub(r"[^A-Z0-9 ]", " ", x)
    return re.sub(r"\s+", " ", x).strip()


STATE_ABBR = {'ALABAMA': 'AL', 'ALASKA': 'AK', 'ARIZONA': 'AZ', 'ARKANSAS': 'AR', 'CALIFORNIA': 'CA', 'COLORADO': 'CO', 'CONNECTICUT': 'CT', 'DELAWARE': 'DE',
              'DISTRICT OF COLUMBIA': 'DC', 'FLORIDA': 'FL', 'GEORGIA': 'GA', 'HAWAII': 'HI', 'IDAHO': 'ID', 'ILLINOIS': 'IL', 'INDIANA': 'IN', 'IOWA': 'IA',
              'KANSAS': 'KS', 'KENTUCKY': 'KY', 'LOUISIANA': 'LA', 'MAINE': 'ME', 'MARYLAND': 'MD', 'MASSACHUSETTS': 'MA', 'MICHIGAN': 'MI', 'MINNESOTA': 'MN',
              'MISSISSIPPI': 'MS', 'MISSOURI': 'MO', 'MONTANA': 'MT', 'NEBRASKA': 'NE', 'NEVADA': 'NV', 'NEW HAMPSHIRE': 'NH', 'NEW JERSEY': 'NJ', 'NEW MEXICO': 'NM',
              'NEW YORK': 'NY', 'NORTH CAROLINA': 'NC', 'NORTH DAKOTA': 'ND', 'OHIO': 'OH', 'OKLAHOMA': 'OK', 'OREGON': 'OR', 'PENNSYLVANIA': 'PA', 'PUERTO RICO': 'PR',
              'RHODE ISLAND': 'RI', 'SOUTH CAROLINA': 'SC', 'SOUTH DAKOTA': 'SD', 'TENNESSEE': 'TN', 'TEXAS': 'TX', 'UTAH': 'UT', 'VERMONT': 'VT', 'VIRGINIA': 'VA',
              'WASHINGTON': 'WA', 'WEST VIRGINIA': 'WV', 'WISCONSIN': 'WI', 'WYOMING': 'WY', 'AMERICAN SAMOA': 'AS', 'GUAM': 'GU', 'VIRGIN ISLANDS': 'VI',
              'NORTHERN MARIANA ISLANDS': 'MP'}
ALL_JURIS = sorted(set(STATE_ABBR.values()) - {"AS", "GU", "VI", "MP"})        # 50 states + DC + PR


def sha256_file(p):
    h = hashlib.sha256()
    h.update(Path(p).read_bytes())
    return h.hexdigest()


# ----------------------------------------------------------------------------- reading a saved release
def read_html(path):
    t = Path(path).read_text(errors="ignore")
    return t


def blocks(t):
    """Text blocks (one per paragraph / list item / table row) from 'Contact Information' to 'Related Links'."""
    t = re.sub(r"<script.*?</script>|<style.*?</style>", "", t, flags=re.S)
    s = t.find("Contact Information")
    t = t[s:] if s >= 0 else t
    e = t.find("Related Links")
    if e > 0:
        t = t[:e]
    t = re.sub(r"</(p|li|tr|div|h\d|ul|ol|table|br)>|<br\s*/?>", "\n", t)
    t = re.sub(r"</t[dh]>", " | ", t)
    t = html.unescape(re.sub(r"<[^>]+>", "", t))
    return [re.sub(r"\s+", " ", l).strip() for l in t.split("\n") if l.strip()]


def meta(t):
    g = lambda pat: (re.search(pat, t, re.S).group(1) if re.search(pat, t, re.S) else None)
    return {"canonical": g(r'<link rel="canonical" href="([^"]+)"'), "shortlink": g(r'<link rel="shortlink" href="([^"]+)"'),
            "published": (g(r'article:published_time" content="(\d{4}-\d\d-\d\d)') or g(r'DC.date.created" content="([^"]+)"')),
            "title": html.unescape(g(r"<title>(.*?)</title>") or "").replace(" | US EPA", "").strip()}


UNITS = {w: i for i, w in enumerate("zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split())}
TENS = {"twenty": 20, "thirty": 30, "forty": 40, "fifty": 50, "sixty": 60, "seventy": 70, "eighty": 80, "ninety": 90}


def parse_num(s):
    """Return (number or None, qualifier text) for 'over 25', 'six', 'twenty-five', '9', 'a'."""
    s = s.strip().lower()
    q = ""
    m = re.match(r"^(over|more than|nearly|approximately|about|almost|up to|at least)\s+(.*)$", s)
    if m:
        q, s = m.group(1), m.group(2)
    if re.fullmatch(r"\d+", s):
        return int(s), q
    if s in ("a", "an"):
        return 1, q
    parts = re.split(r"[\s-]+", s)
    tot, ok = 0, True
    for p in parts:
        if p in UNITS:
            tot += UNITS[p]
        elif p in TENS:
            tot += TENS[p]
        elif p == "hundred":
            tot = (tot or 1) * 100
        else:
            ok = False
    return (tot if ok else None), q


def usd_to_int(s):
    return int(s.replace(",", "").replace(" ", ""))


DESC_WORDS = {"clean", "electric", "propane", "cng", "new", "zero", "emission", "and", "zero-emission", "school", "bus", "buses", "busses"}
TYPE_WORDS = ("electric", "propane", "cng", "zero-emission", "zero emission", "compressed natural gas")
SEL = re.compile(r"\s(?:has been|have been|was|were)\s+selected\s+")
REST = re.compile(r"^(?:to\s+)?(?:receive|benefit from)\s+\$\s?([\d,]+)\s+(?:in\s+)?(?:rebate\s+funding\s+)?to\s+purchase\s+(.+?)\s+(buses|bus|busses)(?:\s+(?:for|in)\s+(?:the\s+)?(.+?))?\.?$")


def split_num_desc(g):
    toks = g.split()
    idx = len(toks)
    for i, tk in enumerate(toks):
        if tk.lower() in DESC_WORDS:
            idx = i
            break
    return " ".join(toks[:idx]), " ".join(toks[idx:])


def row_from_sentence(s):
    """Standard sentence: '<name> has been selected to receive $X in rebate funding to purchase N <desc> buses [for the <second name>].'"""
    s = s.strip()
    s = re.sub(r"^In [A-Z][A-Za-z ]+, ", "", s)
    m = SEL.search(s)
    if not m:
        return None
    ent = s[:m.start()].strip()
    mm = REST.match(s[m.end():].strip())
    if not mm:
        return None
    usd, g, bw, tail = mm.group(1), mm.group(2), mm.group(3), mm.group(4)
    ntxt, desc = split_num_desc(g)
    n, q = parse_num(ntxt)
    types = [w for w in TYPE_WORDS if w in (desc + " " + bw).lower()]
    well_formed = bool(re.fullmatch(r"\d{1,3}(,\d{3})*", usd.strip()))
    return {"name": ent, "second": (tail or "").strip(), "dollars_printed": "$" + usd, "dollars": usd_to_int(usd) if well_formed else None,
            "dollars_qual": "" if well_formed else "malformed figure as printed (comma groups); not converted", "buses_printed": ntxt, "buses": n, "buses_qual": q,
            "type_text": "; ".join(types), "sentence": s}


# ----------------------------------------------------------------------------- release-specific parsers (all read only what the release prints)
def parse_region6(lines):
    """Region 6 style: 'EPA selected X to receive $N, Y to receive $N, and Z to receive $N.' Dollars per district, buses only as a state total."""
    ln = next((l for l in lines if "EPA selected" in l), None)
    if ln is None:
        return [], None
    seg = ln.split("EPA selected", 1)[1]
    total_sent = re.search(r"(overall[^.]*?\$[\d,]+)[^.]*?(\d+) (?:new and clean|new and|clean|new) ?school buses", ln)
    seg = re.split(r"\.\s+The overall", seg)[0].rstrip(".")
    # single district with buses stated (New Mexico)
    ms = re.match(r"^\s*(?:the\s+)?(.+?)\s+to receive\s+\$([\d,]+)\s+to purchase\s+(\w+)\s+new and clean school buses", seg)
    rows = []
    if ms:
        n, q = parse_num(ms.group(3))
        rows.append({"name": ms.group(1).strip(), "second": "", "dollars_printed": "$" + ms.group(2), "dollars": usd_to_int(ms.group(2)), "dollars_qual": "", "buses_printed": ms.group(3),
                     "buses": n, "buses_qual": q, "type_text": "", "sentence": ln[:400]})
        return rows, total_sent.group(0) if total_sent else None
    for part in re.split(r",\s+", seg):
        part = re.sub(r"^\s*(?:and\s+)?", "", part)
        mp = re.match(r"^(?:the\s+)?(.+?)(?:\s+is)?(?:\s+to receive)?\s+(\$?)\s?([\d]{1,3}(?:,\d{3})+)\s*$", part)
        if not mp:
            rows.append({"name": part, "second": "", "dollars_printed": "", "dollars": None, "dollars_qual": "UNPARSED", "buses_printed": "", "buses": None, "buses_qual": "", "type_text": "", "sentence": part})
            continue
        rows.append({"name": mp.group(1).strip(), "second": "", "dollars_printed": (mp.group(2) + mp.group(3)), "dollars": usd_to_int(mp.group(3)), "dollars_qual": ("" if mp.group(2) else "no dollar sign printed"),
                     "buses_printed": "", "buses": None, "buses_qual": "", "type_text": "", "sentence": part})
    st = re.search(r"overall[^$]*\$([\d,]+)[^.]*?(?:total of|statewide total of)\s+(\d+)", ln)
    return rows, (f"stated state total ${st.group(1)} and {st.group(2)} buses" if st else None)


def parse_ny(t):
    tb = re.search(r"<table.*?</table>", t, flags=re.S).group(0)
    rows = []
    for r in re.findall(r"<tr.*?</tr>", tb, flags=re.S):
        cells = [re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", c))).strip() for c in re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", r, flags=re.S)]
        if len(cells) == 3 and cells[2].startswith("$"):
            d = cells[2].replace("$", "").replace(",", "")
            rows.append({"name": cells[0], "second": "", "dollars_printed": cells[2], "dollars": int(float(d)), "dollars_qual": "", "buses_printed": cells[1], "buses": int(cells[1]), "buses_qual": "",
                         "type_text": "", "sentence": " | ".join(cells)})
    return rows


def parse_single(state, lines, title):
    """Releases for one district, dollars in the headline or body."""
    body = " ".join(lines)
    if state == "DE":
        return [{"name": "Seaford School District", "second": "", "dollars_printed": "$35,000 (headline)", "dollars": 35000, "dollars_qual": "headline only", "buses_printed": "a", "buses": 1, "buses_qual": "",
                 "type_text": "", "sentence": "The rebate will help the Seaford School District, in Sussex County, Delaware, purchase a clean school bus."}]
    if state == "SD":
        return [{"name": "Tripp-Delmont School District 33-5", "second": "", "dollars_printed": "$365,000 (headline)", "dollars": 365000, "dollars_qual": "headline only", "buses_printed": "one", "buses": 1,
                 "buses_qual": "", "type_text": "", "sentence": "The rebates will help Tripp-Delmont School District 33-5 in South Dakota to purchase one clean school bus for its students."}]
    if state == "WY":
        return [{"name": "Sweet Water County School District", "second": "", "dollars_printed": "$50,000 (headline)", "dollars": 50000, "dollars_qual": "headline only", "buses_printed": "two", "buses": 2,
                 "buses_qual": "", "type_text": "", "sentence": "The rebates will help Sweet Water County School District in Wyoming purchase two clean school bus for its students."}]
    if state == "DC":
        return [{"name": "District of Columbia Public Schools", "second": "", "dollars_printed": "more than $6.8 million (headline)", "dollars": None, "dollars_qual": "approximate, headline only", "buses_printed": "25",
                 "buses": 25, "buses_qual": "", "type_text": "", "sentence": "The rebates will help District of Columbia Public Schools purchase 25 clean school busses."}]
    if state == "PR":
        return [{"name": "Puerto Rico Department of Education", "second": "", "dollars_printed": "over $7.6 million", "dollars": None, "dollars_qual": "approximate", "buses_printed": "25", "buses": 25,
                 "buses_qual": "", "type_text": "", "sentence": "The Puerto Rico Department of Education will benefit from over $7.6 million in rebate funding to purchase 25 clean school buses."}]
    raise ValueError(state)


# Assertions that the hard-wired single-district text is present in the saved release (guards against the wrong file)
SINGLE_CHECK = {"DE": ["Seaford School District", "$35,000"], "SD": ["Tripp-Delmont School District 33-5", "$365,000"], "WY": ["Sweet Water County School District", "$50,000"],
                "DC": ["District of Columbia Public Schools purchase 25 clean school busses", "$6.8 million"], "PR": ["Puerto Rico Department of Education will benefit from over $7.6 million", "25 clean school buses"]}


def parse_release(path, state, t):
    lines = blocks(t)
    title = meta(t)["title"]
    flag = []
    if state in SINGLE_CHECK:
        txt = " ".join(lines) + " " + title
        for needle in SINGLE_CHECK[state]:
            assert needle in txt, (state, needle)
        return parse_single(state, lines, title), None, []
    if state in ("TX", "OK", "NM", "LA", "AR"):
        rows, tot = parse_region6(lines)
        return rows, tot, []
    if state == "NY":
        return parse_ny(t), "stated: 47 communities, about $95.7 million, over 350 electric and five propane buses", []
    rows, unparsed = [], []
    for l in lines:
        if re.match(r"^[“\"]", l):
            continue
        if not re.search(r"selected\s+(?:to\s+)?(?:receive|benefit)", l):
            continue
        n_sel = len(SEL.findall(l))
        parts = [l]
        if n_sel > 1:
            parts = re.split(r"(?<=buses)\s+and\s+(?=[A-Z])|(?<=[a-z]\.)\s+(?=[A-Z])", l)
        for p in parts:
            if not SEL.search(p):
                continue
            r = row_from_sentence(p)
            if r is None:
                unparsed.append(p[:300])
            else:
                rows.append(r)
    return rows, None, unparsed


# ----------------------------------------------------------------------------- tiers
def tier_of(dollars, buses, dollars_qual, buses_qual):
    if dollars is None:
        return "not_determinable", "dollars not given as an exact figure (%s)" % (dollars_qual or "none given"), None
    if not buses:
        return "not_determinable", "buses per district not stated in the release (state total only)", None
    dpb = dollars / buses
    arith = f"{dollars:,} / {buses} = {dpb:,.2f}" + (f" (buses printed with '{buses_qual}')" if buses_qual else "")
    if abs(dpb - 345000) < 0.5:
        return "priority_electric_345000", arith, dpb
    if abs(dpb - 200000) < 0.5:
        return "nonpriority_electric_200000", arith, dpb
    if 25000 <= dpb <= 35000:
        return "propane_25000_35000", arith, dpb
    return "mixed_or_other", arith, dpb


# ----------------------------------------------------------------------------- matching
STOP = {"THE", "SCHOOL", "SCHOOLS", "DISTRICT", "PUBLIC", "DIST", "SCH"}
EXPAND = {"ISD": "INDEPENDENT SCHOOL DISTRICT", "CISD": "CONSOLIDATED INDEPENDENT SCHOOL DISTRICT", "USD": "UNIFIED SCHOOL DISTRICT", "SD": "SCHOOL DISTRICT", "HSD": "HIGH SCHOOL DISTRICT",
          "COMM": "COMMUNITY", "CO": "COUNTY", "CTY": "COUNTY", "PBLC": "PUBLIC", "SCHS": "SCHOOLS", "ELEM": "ELEMENTARY", "TWP": "TOWNSHIP", "CONS": "CONSOLIDATED"}


def relax(x):
    toks = norm(x).split()
    out = []
    for tk in toks:
        out.extend(EXPAND.get(tk, tk).split())
    toks = out
    res = []
    for i, tk in enumerate(toks):
        if tk in STOP:
            continue
        if tk == "NO" and i + 1 < len(toks) and toks[i + 1].isdigit():
            continue
        res.append(tk)
    return " ".join(res)


def clean_cand(x):
    x = re.sub(r"^(?:the)\s+", "", x.strip(), flags=re.I)
    return x


def build_indexes(award, directory):
    idx = {}
    for label, df, st, nm, idc in (("award_table_2023", award, "st", "name", "id"), ("directory_ccd_2122", directory, "ST", "LEA_NAME", "LEAID")):
        for kind, f in (("strict", norm), ("relaxed", relax)):
            d = defaultdict(set)
            for s, n, i in zip(df[st], df[nm], df[idc]):
                k = f(n)
                if k:
                    d[(s, k)].add(i)
            idx[(label, kind)] = d
    return idx


STAGES = [("award_table_2023", "strict"), ("directory_ccd_2122", "strict"), ("award_table_2023", "relaxed"), ("directory_ccd_2122", "relaxed")]


def match_row(state, name, second, idx):
    cands = [c for c in (clean_cand(name), clean_cand(second)) if c]
    for src, kind in STAGES:
        f = norm if kind == "strict" else relax
        found = []
        for c in cands:
            ids = idx[(src, kind)].get((state, f(c)), set())
            if ids:
                found.append((c, ids))
        if not found:
            continue
        allids = set().union(*[i for _, i in found])
        if len(allids) == 1 and all(len(i) == 1 for _, i in found):
            return {"status": "matched", "id": next(iter(allids)), "stage": f"{src}/{kind}", "name_used": found[0][0], "cand_ids": ""}
        return {"status": "ambiguous", "id": "", "stage": f"{src}/{kind}", "name_used": found[0][0], "cand_ids": ";".join(sorted(allids))}
    return {"status": "unmatched", "id": "", "stage": "", "name_used": "", "cand_ids": ""}


# ----------------------------------------------------------------------------- main
def main():
    OUT.mkdir(parents=True, exist_ok=True)
    R = {"plan": "results/revival/R81_LOTTERY_2023_AS_DRAWN_PLAN.md", "run_date": "2026-12-06",
         "scope": "Rebuild of the announced list and gate counts G1-G5 only. No bus outcome and no project status tabulated by arm; award table used for identity and reconciliation counts only.",
         "how_found": "see module docstring"}

    # ---- data: award table (identity columns only), directory, waitlist, priority list
    ex = pd.read_excel(EXPORT, dtype=str, usecols=["Funding Year", "School District State", "School District Name", "NCES District ID", "Prioritization"])
    ex.columns = ["fy", "st", "name", "id", "prio"]
    ex["fy"] = ex.fy.str.strip()
    award = ex[ex.fy == "2023"].copy().reset_index(drop=True)
    assert len(award) == 416
    dz = zipfile.ZipFile(DIRZIP)
    directory = pd.read_csv(dz.open("ccd_lea_029_2122_w_1a_071722.csv"), dtype=str, usecols=["LEAID", "ST", "LEA_NAME"], encoding="latin-1")
    dir_state = dict(zip(directory.LEAID, directory.ST))
    n_dash = int((award.st == "-").sum())
    award["st_raw"] = award.st
    award["st"] = [dir_state.get(i, s) if s == "-" else s for s, i in zip(award.st, award.id)]    # one row has state '-' in the export; state taken from the directory by ID
    wl = pd.read_csv(WL23, dtype=str)
    assert len(wl) == 338
    pr = pd.read_excel(PRIO23, sheet_name="Prioritized Districts", header=3, dtype=str)
    pr_ids = set(pr["NCES ID"].str.strip())
    sc = pd.read_excel(PRIO23, sheet_name="Self-Certifiable Districts", header=3, dtype=str)
    sc_ids = set(sc["NCES ID"].str.strip())
    idx = build_indexes(award, directory)
    R["inputs"] = {"award_table_2023_rows": len(award), "award_table_2023_distinct_ids": int(award.id.nunique()), "award_rows_with_state_dash_in_export": n_dash,
                   "directory_rows": len(directory), "waitlist_rows": len(wl), "priority_list_rows_prioritized_sheet": len(pr_ids), "priority_list_ids_self_certifiable_sheet": len(sc_ids)}
    R["normalisation_rules"] = [
        "STRICT (copied from scripts/revival/r68_award_records.py norm()): upper-case; '&' -> ' AND '; every character other than A-Z, 0-9, space -> space; whitespace collapsed. Exact equality of the strings within the state.",
        "RELAXED (used only if strict gives nothing, at the same source): strict, then whole-token abbreviation expansion (ISD -> INDEPENDENT SCHOOL DISTRICT, CISD -> CONSOLIDATED INDEPENDENT SCHOOL DISTRICT, USD -> UNIFIED SCHOOL DISTRICT, SD -> SCHOOL DISTRICT, HSD -> HIGH SCHOOL DISTRICT, "
        "COMM -> COMMUNITY, CO and CTY -> COUNTY, PBLC -> PUBLIC, SCHS -> SCHOOLS, ELEM -> ELEMENTARY, TWP -> TOWNSHIP, CONS -> CONSOLIDATED; the federal directory abbreviates names this way); "
        "then the tokens THE, SCHOOL, SCHOOLS, DISTRICT, PUBLIC, DIST, SCH removed, and the token NO removed when followed by a number. Exact equality of the result within the state.",
        "Candidate names per release row, in order: the name as printed before 'has been selected' (a leading 'The ' dropped), then the second name printed after 'for the' / 'in the' (releases of NC, KY, TN, MS, SC, AL, GA name a contractor or the district there). First the award table's 2023 rows, then the CCD 2021-22 LEA directory (all statuses).",
        "Order of stages: award table strict, directory strict, award table relaxed, directory relaxed. A stage with exactly one distinct ID across the candidates assigns it; a stage with more than one ID is 'ambiguous' and is not assigned (no later stage is tried); no hit at any stage is 'unmatched'.",
        "State is the state of the release (the state in the award table row, with the one row whose export state is '-' given the directory's state for its ID). No fuzzy or edit-distance matching.",
        "Release state is as printed: the Kentucky release lists 'Picayune School District', which is a Mississippi district; it is matched within Kentucky only and will therefore be unmatched."]

    # ---- releases
    files = sorted(REL.glob("*.html"), key=lambda p: int(re.search(r"node(\d+)", p.name).group(1)))
    rel_meta, rows_all, unparsed_all, rel_found = [], [], {}, []
    for p in files:
        node = int(re.search(r"node(\d+)", p.name).group(1))
        tag = re.search(r"node\d+_(.+)_\d{4}-\d\d-\d\d\.html", p.name).group(1)
        t = read_html(p)
        m = meta(t)
        dateline = re.search(r"\(((?:May|June|July|August) \d{1,2}, ?\d{4}) ?\)", " ".join(blocks(t)))
        info = {"file": p.name, "node": node, "tag": tag, "canonical_url": m["canonical"], "node_url": m["shortlink"], "published_date": m["published"], "dateline_in_text": dateline.group(1) if dateline else None,
                "title": m["title"], "bytes": p.stat().st_size, "sha256": sha256_file(p)}
        if tag == "national":
            info["kind"] = "national release (not a state list)"
            rel_meta.append(info)
            continue
        state = STATE_ABBR[tag.replace("_", " ").upper()]
        info["state"] = state
        rows, total_note, unparsed = parse_release(p, state, t)
        info["rows_parsed"] = len(rows)
        info["sum_dollars_exact_rows"] = sum(r["dollars"] for r in rows if r["dollars"] is not None)
        info["total_stated_in_release"] = total_note
        hm = re.search(r"\$([\d.,]+)\s*(million|M|K)?\b", m["title"], re.I)
        if hm:
            v = float(hm.group(1).replace(",", ""))
            v *= {"million": 1e6, "m": 1e6, "k": 1e3}.get((hm.group(2) or "").lower(), 1)
            info["headline_usd_from_title"] = v
            info["rows_sum_over_headline"] = (info["sum_dollars_exact_rows"] / v) if v else None
        info["unparsed_lines"] = unparsed
        # exclusions
        if tag == "american_samoa":
            info["kind"] = "OUTSIDE the 28-31 May 2024 window (published 2024-07/08): saved, not counted in the announced list; text gives American Samoa Department of Education, $2,555,000, seven electric school buses (read by eye, not parsed)"
            info["counted"] = False
        elif node == 289915:
            info["kind"] = "second copy of the Georgia release (node 289914); text identical on the district lines; not counted twice"
            info["counted"] = False
            first = [r for r in rows_all if r["node"] == 289914]
            info["district_lines_identical_to_289914"] = [r["sentence"] for r in first] == [r["sentence"] for r in rows]
        else:
            info["kind"] = "state/territory release"
            info["counted"] = True
        rel_meta.append(info)
        for r in rows:
            r.update({"state": state, "node": node, "file": p.name, "url": m["canonical"], "date": m["published"], "dateline": info["dateline_in_text"], "counted": info["counted"]})
            rows_all.append(r)
        if unparsed:
            unparsed_all[p.name] = unparsed
    counted = [r for r in rows_all if r["counted"]]

    # ---- tier, match, flags
    wl_ids = set(wl.nces_id.str.strip())
    award_ids = set(award.id)
    award_prio = dict(zip(award.id, award.prio))
    id_name = dict(zip(directory.LEAID, directory.LEA_NAME))
    id_name.update(dict(zip(award.id, award.name)))
    out = []
    for r in counted:
        tier, arith, dpb = tier_of(r["dollars"], r["buses"], r["dollars_qual"], r["buses_qual"])
        mt = match_row(r["state"], r["name"], r["second"], idx)
        typ = bool(r["type_text"])
        out.append({"state": r["state"], "district_name_as_printed": r["name"], "second_name_as_printed": r["second"], "dollars_printed": r["dollars_printed"],
                    "dollars": "" if r["dollars"] is None else r["dollars"], "dollars_note": r["dollars_qual"], "buses_printed": r["buses_printed"], "buses": "" if r["buses"] is None else r["buses"],
                    "buses_qualifier": r["buses_qual"], "dollars_per_bus": "" if dpb is None else round(dpb, 2), "tier": tier, "tier_arithmetic": arith,
                    "release_states_bus_type": "yes" if typ else "no", "release_bus_type_text": r["type_text"], "release_url": r["url"], "release_date": r["date"], "release_dateline": r["dateline"] or "",
                    "release_file": r["file"], "district_id": mt["id"], "match_status": mt["status"], "match_stage": mt["stage"], "match_name_used": mt["name_used"], "matched_record_name": id_name.get(mt["id"], "") if mt["id"] else "", "candidate_ids": mt["cand_ids"],
                    "id_in_award_table_2023": ("yes" if mt["id"] in award_ids else "no") if mt["id"] else "", "id_on_waitlist_2023": ("yes" if mt["id"] in wl_ids else "no") if mt["id"] else "",
                    "id_on_2023_priority_list": ("yes" if mt["id"] in pr_ids else "no") if mt["id"] else ""})
    cols = list(out[0].keys())
    csvp = OUT / "r81_announced_2023.csv"
    with open(csvp, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=cols)
        w.writeheader()
        w.writerows(out)
    (OUT / "r81_announced_2023.sha256").write_text(f"{sha256_file(csvp)}  r81_announced_2023.csv\n")
    df = pd.DataFrame(out)

    # ---- releases found, states covered / missing
    state_rels = [i for i in rel_meta if i.get("counted")]
    states_cov = sorted({i["state"] for i in state_rels})
    table_states = sorted(set(award.st))
    R["releases"] = {"files_saved": len(files), "national_release_files": sum(1 for i in rel_meta if i.get("kind", "").startswith("national")),
                     "state_territory_releases_counted": len(state_rels), "duplicate_or_outside_window_saved_not_counted": [i["file"] for i in rel_meta if i.get("counted") is False],
                     "jurisdictions_covered": states_cov, "n_jurisdictions_covered": len(states_cov),
                     "jurisdictions_missing_of_50_states_DC_PR": sorted(set(ALL_JURIS) - set(states_cov)),
                     "missing_that_have_districts_in_award_table_2023": sorted((set(ALL_JURIS) - set(states_cov)) & set(table_states)),
                     "missing_with_no_award_table_2023_row": sorted((set(ALL_JURIS) - set(states_cov)) - set(table_states)),
                     "award_table_2023_states": table_states,
                     "per_release": rel_meta, "unparsed_candidate_lines": unparsed_all}
    R["not_found_how_tried"] = {"florida": ("No release found. Tried: node scan 288600-291300 by plain GET (redirect slug read for each; 404 for unpublished/removed nodes; none of the 301 targets names Florida with school-bus rebates), "
                                           "the agency's static sitemap.xml (73,708 URLs; slug filters on Florida / school / rebate: only the 2012-2014 Florida school-bus rebate releases), the national release and the Region 4 and Florida pages (no links to a state release). "
                                           "The agency's news-release search and listing pages return a bot challenge (HTTP 202, empty body, WAF challenge) and were not used. "
                                           "Nodes 289853, 289861, 289863, 289865, 289868, 289869, 289873, 289898, 289899, 289903, 289906, 289907, 289910, 289918-289922 and 289925 (inside the block of the other state releases) return 404; what they hold is unknown."),
                                "alaska_hawaii_nevada": "No release found by the same routes; none has a row in the award table's 2023 rows. The national release says selections in 47 states plus DC; the releases found cover 46 states plus DC and Puerto Rico."}

    # ---- agency's count
    def pdftext(pth):
        return re.sub(r"\s+", " ", subprocess.run(["pdftotext", "-layout", str(pth), "-"], capture_output=True, text=True, check=True).stdout)
    nat_t = re.sub(r"\s+", " ", " ".join(blocks(read_html(REL / next(f.name for f in files if "national" in f.name)))))
    q_nat = "EPA selected approximately 530 school districts spanning nearly every state, Washington, D.C., and several Tribes and U.S. territories to receive nearly $900 million in funds"
    q_nat2 = "The selections announced today will provide funds to school districts in 47 states and Washington D.C., along with several federally recognized Tribes and U.S. territories."
    q_nat3 = "These rebates will help school districts purchase over 3,400 clean school buses"
    r4 = pdftext(REPORT4)
    q_r4 = "The EPA selected more than 550 school districts spanning nearly every state, Washington, D.C., and several Tribes and U.S. territories."
    oig = pdftext(OIG)
    q_oig = "On May 31, 2024, the EPA announced that it selected approximately 530 applicants to receive nearly $900 million to purchase over 3,400 school buses"
    R["agency_count"] = {"primary_for_G1": {"count": 530, "source": "EPA national news release, 'Biden-Harris Administration Announces Recipients of nearly $900 Million for Clean School Buses Under President's Investing in America Agenda', "
                                                                 "May 29, 2024, https://www.epa.gov/newsreleases/biden-harris-administration-announces-recipients-nearly-900-million-clean-school-buses (saved: " + next(f.name for f in files if "national" in f.name) + ")",
                                            "quote": q_nat, "quote_found_verbatim_in_saved_file": q_nat in nat_t, "also": [q_nat2, q_nat3], "also_found": [q_nat2 in nat_t, q_nat3 in nat_t]},
                         "other_agency_statements": [{"count": "more than 550 school districts (over 3,600 buses)", "source": "EPA, Fourth Report to Congress (EPA-420-R-25-004), 'Selectee Summary', zdata/school_bus/epa/reports/420r25004.pdf",
                                                      "quote": q_r4, "found_verbatim": q_r4 in r4},
                                                     {"count": "approximately 530 applicants", "source": "EPA Office of Inspector General, report 24-E-0050 (2024-07-31), zdata/school_bus/epa/reports/_epaoig_20240731-24-e-0050_osre-fy23-0099.pdf",
                                                      "quote": q_oig, "found_verbatim": q_oig in oig}]}

    # ---- announced list counts
    n_rows = len(df)
    dist_ids = df[df.district_id != ""].district_id.nunique()
    R["announced"] = {"rows_counted": n_rows, "by_state": df.state.value_counts().sort_index().to_dict(), "by_tier": df.tier.value_counts().to_dict(),
                      "dollars_sum_exact_rows_as_printed_incl_Dekalb_GA_8_625_000_000": int(pd.to_numeric(df.dollars, errors="coerce").sum()),
                      "dollars_sum_exact_rows_excluding_rows_over_1M_per_bus": int(pd.to_numeric(df[~(pd.to_numeric(df.dollars_per_bus, errors="coerce") > 1_000_000)].dollars, errors="coerce").sum()),
                      "rows_dollars_malformed_as_printed": df[df.dollars_note.str.startswith("malformed")][["state", "district_name_as_printed", "dollars_printed"]].to_dict("records"), "rows_with_dollars_exact": int((df.dollars != "").sum()), "rows_buses_given": int((df.buses != "").sum()),
                      "rows_release_states_bus_type": int((df.release_states_bus_type == "yes").sum()), "distinct_matched_ids": int(dist_ids),
                      "rows_with_second_name_printed": int((df.second_name_as_printed != "").sum()),
                      "tier_by_state": {s: g.tier.value_counts().to_dict() for s, g in df.groupby("state")},
                      "mixed_or_other_rows": df[df.tier == "mixed_or_other"][["state", "district_name_as_printed", "tier_arithmetic"]].to_dict("records"),
                      "not_determinable_rows": df[df.tier == "not_determinable"][["state", "district_name_as_printed", "dollars_printed", "tier_arithmetic"]].to_dict("records") if len(df[df.tier == "not_determinable"]) < 40 else
                      {"count": int((df.tier == "not_determinable").sum()), "by_state": df[df.tier == "not_determinable"].state.value_counts().to_dict(), "reasons": df[df.tier == "not_determinable"].tier_arithmetic.value_counts().to_dict()}}
    # rows whose printed text looks anomalous
    R["printing_anomalies"] = {"dollars_per_bus_above_1_million": df[pd.to_numeric(df.dollars_per_bus, errors="coerce") > 1_000_000][["state", "district_name_as_printed", "dollars_printed", "buses_printed"]].to_dict("records"),
                               "buses_qualified_with_over": int((df.buses_qualifier != "").sum()), "dollars_without_dollar_sign": int((df.dollars_note == "no dollar sign printed").sum())}

    # ---- matching report
    mt = df.match_status.value_counts().to_dict()
    n_match = mt.get("matched", 0)
    strict_n = int(df.match_stage.str.endswith("/strict").sum())
    R["matching"] = {"status": mt, "by_stage_among_matched": df[df.match_status == "matched"].match_stage.value_counts().to_dict(), "matched_share": n_match / n_rows, "strict_only_share": strict_n / n_rows,
                     "ambiguous": df[df.match_status == "ambiguous"][["state", "district_name_as_printed", "second_name_as_printed", "candidate_ids", "match_stage"]].to_dict("records"),
                     "unmatched": df[df.match_status == "unmatched"][["state", "district_name_as_printed", "second_name_as_printed", "dollars_printed", "buses_printed"]].to_dict("records"),
                     "duplicate_ids_assigned_to_more_than_one_row": {k: int(v) for k, v in df[df.district_id != ""].district_id.value_counts().items() if v > 1}}

    # ---- G1
    G = {}
    need = 0.9 * 530
    G["G1"] = {"rows_found": n_rows, "agency_count": 530, "share": n_rows / 530, "threshold_rows": need, "met": bool(n_rows >= need),
               "also_distinct_ids_and_unmatched_rows_as_rows": n_rows, "against_550": {"share": n_rows / 550, "met": bool(n_rows >= 0.9 * 550)},
               "note": "Rows are one per name as printed (applicants in NC, KY, TN, MS, AL, GA, SC may be contractors or charter organisations, see second_name_as_printed); the agency says 'school districts'."}
    G["G2"] = {"matched": n_match, "rows": n_rows, "share": n_match / n_rows, "threshold": 0.95, "met": bool(n_match / n_rows >= 0.95), "strict_stage_only": {"matched": strict_n, "share": strict_n / n_rows, "met": bool(strict_n / n_rows >= 0.95)},
               "ambiguous": mt.get("ambiguous", 0), "unmatched": mt.get("unmatched", 0)}

    # ---- G3
    ann_ids = set(df[df.district_id != ""].district_id)
    tbl = award.drop_duplicates("id")
    nwl = tbl[~tbl.id.isin(wl_ids)]
    inrel = nwl[nwl.id.isin(ann_ids)]
    notrel = nwl[~nwl.id.isin(ann_ids)]
    G["G3"] = {"award_table_2023_distinct_ids": int(len(tbl)), "on_waitlist": int(tbl.id.isin(wl_ids).sum()), "not_on_waitlist": int(len(nwl)), "of_these_in_releases_by_assigned_id": int(len(inrel)),
               "share": len(inrel) / len(nwl), "threshold": 0.95, "met": bool(len(inrel) / len(nwl) >= 0.95),
               "not_in_any_release_n": int(len(notrel)), "not_in_any_release": notrel[["st", "name", "id", "prio"]].rename(columns={"st": "state", "name": "award_table_name", "id": "nces_id", "prio": "prioritization"}).to_dict("records"),
               "not_in_any_release_by_state": notrel.st.value_counts().to_dict(),
               "table_districts_on_waitlist_ids_listing_note": "see announced_also_on_waitlist for announced rows whose assigned ID is on the waitlist"}
    # unmatched/ambiguous rows could hide table districts: count of table-not-in-release districts that sit in a state with at least one unmatched/ambiguous row
    unm_states = set(df[df.match_status != "matched"].state)
    G["G3"]["of_not_in_release_the_state_has_an_unmatched_or_ambiguous_row"] = int(notrel.st.isin(unm_states).sum())
    G["G3"]["of_not_in_release_the_state_has_no_release"] = int((~notrel.st.isin(states_cov)).sum())

    # ---- announced and waitlist; absent from table
    aw = df[(df.district_id != "") & df.district_id.isin(wl_ids)]
    R["announced_also_on_waitlist"] = {"n_rows": int(len(aw)), "rows": aw[["state", "district_name_as_printed", "district_id"]].to_dict("records")}
    absent = df[(df.district_id != "") & ~df.district_id.isin(award_ids)]
    R["announced_absent_from_award_table_2023"] = {"matched_rows_with_id_not_in_table": int(len(absent)), "unmatched_or_ambiguous_rows_not_assignable": int((df.district_id == "").sum()),
                                                   "count_total_note": "count only; matched rows whose assigned ID is not among the table's 2023 IDs. Rows without an ID are reported separately and are not counted here."}

    # ---- waitlist
    wl["id"] = wl.nces_id.str.strip()
    R["waitlist"] = {"rows": len(wl), "by_priority_flag": wl.prioritized.value_counts().to_dict(), "states": int(wl.state.nunique()),
                     "on_2023_priority_list_by_id": int(wl.id.isin(pr_ids).sum()), "on_priority_list_by_flag": {f: int(wl[wl.prioritized == f].id.isin(pr_ids).sum()) for f in ["Yes", "No"]},
                     "on_self_certifiable_sheet_by_id": int(wl.id.isin(sc_ids).sum())}

    # ---- G4
    pt = df[df.tier == "priority_electric_345000"]
    nt = df[df.tier == "nonpriority_electric_200000"]
    wy = wl[wl.prioritized == "Yes"]
    wn = wl[wl.prioritized == "No"]
    both_p = sorted(set(pt.state) & set(wy.state))
    both_n = sorted(set(nt.state) & set(wn.state))
    G["G4"] = {"priority_tier": {"announced": int(len(pt)), "waitlisted_priority_yes": int(len(wy)), "states_with_both": len(both_p), "state_list": both_p,
                                 "met": bool(len(pt) >= 150 and len(wy) >= 100 and len(both_p) >= 20)},
               "nonpriority_tier": {"announced": int(len(nt)), "waitlisted_priority_no": int(len(wn)), "states_with_both": len(both_n), "state_list": both_n,
                                    "met": bool(len(nt) >= 150 and len(wn) >= 100 and len(both_n) >= 20)},
               "announced_propane_tier": int((df.tier == "propane_25000_35000").sum()), "announced_mixed_or_other": int((df.tier == "mixed_or_other").sum()), "announced_not_determinable": int((df.tier == "not_determinable").sum())}
    G["G4"]["met"] = bool(G["G4"]["priority_tier"]["met"] or G["G4"]["nonpriority_tier"]["met"])

    # ---- G5
    m_ids = df[df.district_id != ""]
    on_list = m_ids.id_on_2023_priority_list == "yes"
    ct = {}
    for tr in ["priority_electric_345000", "nonpriority_electric_200000", "propane_25000_35000", "mixed_or_other", "not_determinable"]:
        g = m_ids[m_ids.tier == tr]
        ct[tr] = {"matched_rows": int(len(g)), "on_priority_list": int((g.id_on_2023_priority_list == "yes").sum()), "not_on_priority_list": int((g.id_on_2023_priority_list == "no").sum())}
    tbl_prio = {}
    for tr in ["priority_electric_345000", "nonpriority_electric_200000"]:
        g = m_ids[(m_ids.tier == tr) & (m_ids.id_in_award_table_2023 == "yes")]
        tbl_prio[tr] = Counter(award_prio[i] for i in g.district_id)
    G["G5"] = {"announced_matched_rows": int(len(m_ids)), "announced_matched_on_priority_list": int(on_list.sum()), "share_of_matched": float(on_list.mean()),
               "announced_all_rows_share_on_list_counting_unmatched_as_not": float(on_list.sum() / n_rows),
               "waitlisted_on_priority_list": int(wl.id.isin(pr_ids).sum()), "waitlisted_share": float(wl.id.isin(pr_ids).mean()),
               "tier_by_priority_list_membership_announced_matched": ct,
               "agreement_priority_tier_and_nonpriority_tier": {"priority_electric_on_list": ct["priority_electric_345000"]["on_priority_list"], "priority_electric_n": ct["priority_electric_345000"]["matched_rows"],
                                                                "nonpriority_electric_not_on_list": ct["nonpriority_electric_200000"]["not_on_priority_list"], "nonpriority_electric_n": ct["nonpriority_electric_200000"]["matched_rows"]},
               "award_table_prioritization_field_by_tier_where_id_in_table": {k: dict(v) for k, v in tbl_prio.items()},
               "waitlist_flag_vs_priority_list": {f: {"n": int((wl.prioritized == f).sum()), "on_list": int(wl[wl.prioritized == f].id.isin(pr_ids).sum())} for f in ["Yes", "No"]}}
    R["gates"] = G
    R["gate_summary"] = {k: ("met" if v["met"] else "not met") for k, v in G.items() if "met" in v}
    R["csv"] = {"path": "results/revival/r81_announced_2023.csv", "rows": n_rows, "sha256": sha256_file(csvp)}
    (OUT / "r81_lottery_2023_as_drawn.json").write_text(json.dumps(R, indent=1, default=str))
    print(json.dumps({"rows": n_rows, "matching": R["matching"]["status"], "gates": R["gate_summary"], "by_tier": R["announced"]["by_tier"]}, indent=1, default=str))


if __name__ == "__main__":
    main()
