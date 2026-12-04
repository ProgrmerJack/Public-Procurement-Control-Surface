"""R41 step 1 — link PSDS project summaries (GOV.UK; Phases 1, 2, 3a, 3b, 3c) to DEC buildings (UPRN). Plan:
results/revival/R41_PSDS_DEC_PLAN.md. This step opens no outcome variable (DEC energy or CO2 columns are not read).
Matching rule (fixed before outcomes are viewed; fix F1 applied after the first linkage count, still before any
outcome was read: the recipient name was in the searched text and recipient/organisation names matched whole estates):
  * A DEC address part (address1/2/3) matches if, after normalising (lower case, punctuation removed), it has >= 2 words
    and >= 10 characters and appears as a whole phrase in the recipient's summary text.
  * Location: the DEC building's region (LAD -> region, ONS LAD23_RGN23 lookup) must equal the region heading of the
    summary. [Deviation from the plan, which said local authority: non-council recipients have no LA in the summary.]
  * Generic phrases (town hall, civic centre, leisure centre, primary school, ...) count only when the recipient is a
    council whose name contains the DEC local-authority name.
  * F1: search the project text only; drop phrases that are (part of) any recipient organisation name or contain an
    organisation word (council, NHS, trust, university, police, ...).
  * F2 (also before outcomes): the phrase must contain a building-type noun and must not end in a street word; more
    generic phrases added (building a, office building, visitor centre, upper school, sports centre, ...).
  * F3 (before outcomes): generic phrases are dropped entirely; the 20-link hand check found 2-3 wrong links, all from
    generic phrases (a school building matched "sports centre"; a Jobcentre matched "civic centre").
  * All UPRNs whose address part matches the named site are linked (a named hospital site can hold several DEC
    buildings).
Treatment (post) year = first DEC assessment-end year after the phase's delivery deadline: Phase 1 and 2 -> 2023
(deadline March 2022), 3a -> 2024 (March 2023), 3b -> 2026 (final drawdown March 2025), 3c -> 2027 (no post data).
Output: $ZD/uk_nhs/psds/r41_links.csv and printed counts. Gate: >= 150 linked buildings with >= 2 pre-years and >= 1
post-year, else stop."""
import os, re, html, json, glob
import numpy as np, pandas as pd
ZD = os.environ["ZD"]; P = f"{ZD}/uk_nhs/psds"
POST = {"1": 2023, "2": 2023, "3a": 2024, "3b": 2026, "3c": 2027}
GENERIC = {"town hall", "civic centre", "leisure centre", "sports centre", "primary school", "high school", "community centre",
           "fire station", "police station", "main building", "health centre", "swimming pool", "council offices", "county hall",
           "infant school", "junior school", "library", "the library", "main hospital", "general hospital", "district hospital",
           "new building", "sports hall", "main block", "building a", "building b", "office building", "visitor centre", "upper school",
           "lower school", "main hospital building", "main building block", "the old building", "sixth form centre", "sports centre", "the hospital", "the school", "teaching block", "science block", "the old school"}
def norm(s): return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9 ]", " ", str(s).lower().replace("’", "'").replace("'", ""))).strip()
def parse(ph):
    s = open(f"{P}/p{ph}_summ.html", encoding="utf-8").read(); s = s[s.find("<main"):] if "<main" in s else s
    s = s[:s.find("</main>")] if "</main>" in s else s
    toks = re.findall(r'(<h2[^>]*id="([^"]+)"[^>]*>.*?</h2>)|(<h3[^>]*>(.*?)</h3>)|(<p>\s*<strong>(.*?)</strong>\s*</p>)|(<p>(.*?)</p>)', s, flags=re.S)
    recs, region, cur = [], None, None
    for t in toks:
        if t[0]: region = t[1].replace("-", " ")
        elif t[2] or t[4]:
            name = html.unescape(re.sub("<[^>]+>", "", t[3] or t[5])).strip()
            cur = {"phase": ph, "region": region, "recipient": name, "text": ""}; recs.append(cur)
        elif t[6] and cur is not None:
            cur["text"] += " " + html.unescape(re.sub("<[^>]+>", " ", t[7]))
    return [r for r in recs if r["text"].strip()]
recs = [r for ph in ["1", "2", "3a", "3b", "3c"] for r in parse(ph)]
S = pd.DataFrame(recs); S["ntext"] = " " + S.text.map(norm) + " "   # project text only: recipient names are organisations, not buildings
S["is_council"] = S.recipient.str.contains(r"council|borough|county|city of|london borough", case=False)
print("summaries parsed:", S.groupby("phase").size().to_dict())
lk = pd.DataFrame(json.load(open(f"{ZD}/uk_geo/lad_rgn.json"))["features"]); lk = pd.json_normalize(lk["attributes"])
rg = dict(zip(lk.LAD23CD, lk.RGN23NM.str.lower()))
cols = ["uprn", "address1", "address2", "address3", "local_authority", "local_authority_label", "property_type", "or_assessment_end_date", "country"]
D = pd.concat([pd.read_csv(f, usecols=cols, low_memory=False) for f in sorted(glob.glob(f"{ZD}/uk_dec/certificates-20*.csv"))])
D = D[(D.country == "England") & D.uprn.notna()].copy(); D["yr"] = pd.to_datetime(D.or_assessment_end_date, errors="coerce").dt.year
D["region"] = D.local_authority.map(rg)
yrs = D.dropna(subset=["yr"]).groupby("uprn").yr.agg(lambda x: sorted(set(int(v) for v in x)))
B = D.sort_values("or_assessment_end_date").drop_duplicates("uprn", keep="last")
print("DEC England buildings:", len(B), "| without region:", int(B.region.isna().sum()))
S["region_n"] = S.region.str.replace("greater london", "london").str.replace("the humber", "the humber")
links = []
ORGS = set(S.recipient.map(norm))   # any recipient organisation name (all regions) is not a building name
BLD = re.compile(r"\b(hospital|infirmary|school|college|academy|centre|center|hall|library|museum|house|station|depot|pool|lido|baths|offices|office|unit|clinic|surgery|theatre|gallery|court|lodge|building|block|wing|pavilion|arena|stadium|church|chapel|crematorium|hostel|barracks|prison|campus|annexe|annex|hub|institute|observatory|laboratory|laboratories|tower)\b")
STREET = re.compile(r"\b(road|street|lane|avenue|way|drive|close|crescent|terrace|place|gardens|grove|hill road|park road|rd|st|ave)\b$")
ORG_WORDS = re.compile(r"\b(council|nhs|trust|university|police|fire and rescue|constabulary|academy trust|borough|county)\b")
for reg, sg in S.groupby("region_n"):
    bb = B[B.region == reg]
    for _, b in bb.iterrows():
        for part in [b.address1, b.address2, b.address3]:
            n = norm(part)
            if len(n) < 10 or len(n.split()) < 2: continue
            if n in ORGS or any(n in o for o in ORGS if len(o) >= len(n)) or ORG_WORDS.search(n): continue
            if not BLD.search(n) or STREET.search(n) or n in {"town centre", "city centre", "main campus", "campus west", "campus east"}: continue   # F2: building names only, no streets or places
            hit = sg[sg.ntext.str.contains(" " + n + " ", regex=False)]
            if hit.empty: continue
            if n in GENERIC: continue   # F3: generic phrases dropped entirely (2 of 2 errors in the 20-link check came from them)
            for _, h in hit.iterrows():
                links.append({"uprn": b.uprn, "matched_phrase": n, "phase": h.phase, "recipient": h.recipient, "region": reg,
                              "property_type": b.property_type, "la": b.local_authority_label, "post_year": POST[h.phase]})
L = pd.DataFrame(links).drop_duplicates(["uprn", "phase"])
L["years"] = L.uprn.map(yrs); L["n_pre"] = [sum(y < p - 0 for y in ys) if isinstance(ys, list) else 0 for ys, p in zip(L.years, L.post_year)]
L["n_post"] = [sum(y >= p for y in ys) if isinstance(ys, list) else 0 for ys, p in zip(L.years, L.post_year)]
L.drop(columns=["years"]).to_csv(f"{P}/r41_links.csv", index=False)
first = L.sort_values("post_year").drop_duplicates("uprn")
ok = first[(first.n_pre >= 2) & (first.n_post >= 1)]
print("linked buildings:", L.uprn.nunique(), "| recipients:", L.recipient.nunique(), "| by phase:", first.phase.value_counts().to_dict())
print("GATE: buildings with >=2 pre and >=1 post years:", len(ok), "by phase:", ok.phase.value_counts().to_dict(), "| hospitals:",
      int(ok.property_type.astype(str).str.contains("Hospital", case=False).sum()))
print(ok.matched_phrase.value_counts().head(25).to_string())
