"""R44a — Parse Oxford Climate Policy Monitor 2026 law-firm surveys (procurement domain) into tool x firm records.
Design: results/revival/R44_PATH1_DESIGN.md (locked before parsing).
Input: $ZD/oxcpm/zips/ (2026 edition) and $ZD/oxcpm/zips2025/ (2025 edition) <jurisdiction>__<firm>.zip; the 2026
survey replaces the 2025 one for the same tool x firm (page tool counts include 2025-surveyed tools carried over). Nested zips are
opened; .doc/.xlsx files are listed as unparsed.
Output: $ZD/oxcpm/cpm_procurement_surveys.parquet (one row per survey) and results/revival/r44a_parse_log.json"""
import os, re, io, json, glob, zipfile, difflib, hashlib
from pathlib import Path
import pandas as pd
ZD = os.environ["ZD"]; OUT = Path(__file__).resolve().parents[2]/"results"/"revival"
def cells(r): return [re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", re.sub(r"</w:p>", " ", c))).strip()
                      for c in re.findall(r"<w:tc(?: [^>]*)?>.*?</w:tc>", r, flags=re.S)]
def rows_of(docx_bytes):
    x = zipfile.ZipFile(io.BytesIO(docx_bytes)).read("word/document.xml").decode("utf8", "ignore")
    return [cells(r) for r in re.findall(r"<w:tr[ >].*?</w:tr>", x, flags=re.S)]
def walk(zbytes, path=""):
    z = zipfile.ZipFile(io.BytesIO(zbytes))
    for n in z.namelist():
        if n.endswith("/"): continue
        b = z.read(n)
        if n.lower().endswith(".zip"): yield from walk(b, path + n + "/")
        else: yield path + n, b
CODE = re.compile(r"^\d+(\.\d+)*$")
def parse(R):
    rec = {}; ans = {}; text = {}; hdr = None
    for i, c in enumerate(R):
        if not c: continue
        if len(c) >= 3 and c[0] == "" and any(h in " ".join(c[1:]) for h in ["Mandatory", "Allowed", "Allow", "Required", "Require"]):
            hdr = [h.lower() for h in c[1:]]; continue   # header row of a 3-column grid (first cell may be blank label)
        if CODE.match(c[0]):
            code = c[0]
            marks = [("x" in v.lower() and len(v) <= 3) for v in c[2:]]
            if len(c) >= 5 and hdr and len(hdr) >= 3:   # code, label, col1, col2, col3
                h = [s for s in hdr if s][-3:]
                if len(h) < 3: h = (h + ["col2", "col3", "col4"])[:3]
                ans[code] = [h[k] for k, m in enumerate(marks[:3]) if m]
            elif len(c) == 3:
                ans[code] = ["x"] if marks and marks[0] else []
            # free-text answer sits in the next row (blank code)
            if i + 1 < len(R) and R[i + 1] and R[i + 1][0] == "" and len(R[i + 1]) == 2:
                text[code] = R[i + 1][1]
    return ans, text
# jurisdiction comes from the survey's own Q2 answer: multi-country firms ship one ZIP listed on several pages
JMAP = {"european union": "european-union", "eu": "european-union", "united kingdom": "united-kingdom-of-great-britain-and-northern-ireland",
        "uk": "united-kingdom-of-great-britain-and-northern-ireland", "united states": "united-states-of-america", "usa": "united-states-of-america",
        "us": "united-states-of-america", "us federal": "united-states-of-america", "korea": "republic-of-korea", "south korea": "republic-of-korea", "republic of korea": "republic-of-korea",
        "tanzania": "united-republic-of-tanzania", "vietnam": "viet-nam", "viet nam": "viet-nam", "uae": "united-arab-emirates", "united arab emirates": "united-arab-emirates",
        "turkey": "turkiye", "türkiye": "turkiye", "costa rica": "costa-rica", "saudi arabia": "saudi-arabia", "south africa": "south-africa", "california": "california",
        **{k: k for k in ["argentina", "australia", "brazil", "canada", "chile", "china", "colombia", "denmark", "egypt", "ethiopia", "france", "germany", "india",
                          "indonesia", "italy", "japan", "kenya", "mexico", "netherlands", "nigeria", "philippines", "poland", "russia", "rwanda", "singapore",
                          "sweden", "thailand"]}}
def has(ans, code, word): return any(word in a for a in ans.get(code, []))
recs, log = [], {"zips": 0, "files": 0, "unparsed": [], "procurement_surveys": 0, "duplicate_files_dropped": 0, "unnumbered_surveys_excluded": []}
seen_md5 = set()
for zf in sorted(glob.glob(f"{ZD}/oxcpm/zips/*.zip")) + sorted(glob.glob(f"{ZD}/oxcpm/zips2025/*.zip")):
    edition = 2025 if "zips2025" in zf else 2026
    jur, firm = os.path.basename(zf)[:-4].split("__", 1); log["zips"] += 1
    for name, b in walk(open(zf, "rb").read()):
        log["files"] += 1
        if not name.lower().endswith(".docx"): log["unparsed"].append(f"{jur}/{name}"); continue
        h = hashlib.md5(b).hexdigest()
        if h in seen_md5: log["duplicate_files_dropped"] += 1; continue   # byte-identical copy (e.g. one ZIP copied under two pages)
        seen_md5.add(h)
        try: R = rows_of(b)
        except Exception as e: log["unparsed"].append(f"{jur}/{name}: {e}"); continue
        ans, text = parse(R)
        if not ans.get("5.3"): continue      # Q5.3 = Public procurement domain marked
        log["procurement_surveys"] += 1
        if sum(1 for c in ans if c.startswith("3.") and ans[c]) == 0:   # (6) auto-numbered grid: codes not in cells -> unparseable
            log["unnumbered_surveys_excluded"].append(name.split("/")[-1]); continue
        tiers = {"supranational": "3.1.7", "national": "3.1.8", "regional": "3.1.9", "local": "3.1.10", "unspecified": "3.1.11", "sectoral": "3.1.12"}
        q2 = text.get("2", "").strip().lower()
        jur_q2 = "california" if "california" in q2 else (JMAP.get(q2) or next((v for k, v in sorted(JMAP.items(), key=lambda kv: -len(kv[0])) if len(k) > 3 and k in q2), None))
        r = {"edition": edition, "jurisdiction": jur_q2 or jur, "jurisdiction_page": jur, "jurisdiction_q2": q2[:60], "firm": (text.get("1", "") or firm).strip(), "firm_zip": firm, "file": name.split("/")[-1], "tool": text.get("3", ""), "src": text.get("4", ""),
             "status_in_force": int(bool(ans.get("7.1"))), "year_adopted": text.get("9", ""),
             "description": text.get("6", "")[:3000]}
        for t, c in tiers.items(): r[f"tier_{t}"] = (ans.get(c) or ["none"])[0]
        r["applies_mandatory"] = int(any(has(ans, c, "mandatory") for c in tiers.values()))
        r["sectors_mandatory"] = ";".join(f"3.3.{k}" for k in range(1, 22) if has(ans, f"3.3.{k}", "mandatory"))
        r["sectors_any"] = ";".join(f"3.3.{k}" for k in range(1, 22) if ans.get(f"3.3.{k}") and not all("not" in a for a in ans[f"3.3.{k}"]))
        req = {blk: sorted(c for c in ans if c.startswith(blk + ".") and has(ans, c, "requir")) for blk in ["3.18", "3.20", "3.29", "3.31", "3.35", "3.37"]}
        allow = {blk: sorted(c for c in ans if c.startswith(blk + ".") and has(ans, c, "allow")) for blk in ["3.18", "3.20", "3.29", "3.31", "3.35", "3.37"]}
        r["perf_required"] = int(bool(ans.get("3.39.3"))); r["perf_allowed"] = int(bool(ans.get("3.39.2")))
        for blk in req: r[f"req_{blk}"] = ";".join(req[blk]); r[f"allow_{blk}"] = ";".join(allow[blk])
        r["env_required"] = int(any(req[b] for b in ["3.18", "3.29", "3.31", "3.35", "3.37"]) or r["perf_required"])
        r["env_allowed_only"] = int(not r["env_required"] and (any(allow[b] for b in allow) or r["perf_allowed"]))
        r["numeric"] = int(any(c in req["3.18"] for c in [f"3.18.{k}" for k in range(1, 7)]) or "3.37.4" in req["3.37"])
        r["optout"] = int(bool(ans.get("3.6.2"))); r["optout_no"] = int(bool(ans.get("3.6.1")))
        r["sanction_any"] = int(any(ans.get(f"3.8.{k}") for k in [1, 2, 3, 4, 5, 6, 7, 10]))
        r["implemented"] = int(bool(ans.get("3.10.2"))); r["enforced"] = int(bool(ans.get("3.12.2")))
        r["answered_cells"] = sum(1 for c in ans if c.startswith("3.") and ans[c])
        for q in ["3.21", "3.32", "3.38", "3.40", "3.19"]: r[f"txt_{q}"] = text.get(q, "")[:2500]
        recs.append(r)
D = pd.DataFrame(recs)
# firm identity from the survey's own Q1 (law firm name); key = first two distinctive words
STOPF = set("llp llc law firm and the de co sc s c ltd limited partners partnership associates abogados advogados attorneys legal".split())
def firm_key(f):
    w = [x for x in re.sub(r"[^a-z]", " ", f.lower().replace("&", " ")).split() if len(x) >= 3 and x not in STOPF]
    return w[0] if w else f.lower()   # first distinctive word (editions vary suffixes: "DWF" / "DWF Group")
ALIAS = {"herrera": "posse"}   # "Herrera Ruiz" (2025 Q1) = Posse Herrera Ruiz (2026 Q1); same ZIP family
D["firm_n"] = D.firm.map(firm_key).replace(ALIAS)
# match tools across firms within jurisdiction by normalised name
def norm(s): return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9 ]", " ", s.lower())).strip()
def src_key(u):
    u = str(u).strip().split()[0] if str(u).strip() else ""
    u = re.sub(r"^(https?://web\.archive\.org)?/web/\d*[a-z_]*/", "", u)
    u = re.sub(r"^https?://(www\.)?", "", u).rstrip("/").lower(); return u[:120]
STOP = set("the of on and for in to a an no law act decree decision regulation national policy public procurement procurements with by period vision".split())
def docnums(name): return set(m.lower() for m in re.findall(r"\d+/\d{2,4}(?:/[A-Za-z0-9-]+)?|\b(?:no\.?|n[o°º]\.?)\s*\d+[a-z0-9/-]*", name, flags=re.I))
def words(name): return set(w for w in norm(name).split() if w not in STOP and len(w) > 2)
D["tool_n"] = D.tool.map(norm); D["src_k"] = D.src.map(src_key); tid = {}; how = {}
for jur, g in D.groupby("jurisdiction"):
    reps = []   # (id, docnums, words, src)
    for i, r in g.iterrows():
        dn, ws = docnums(r.tool), words(r.tool); hit = None
        if dn: hit = next((k for k, d0, w0, s0 in reps if d0 & dn), None)                            # shared legal number
        how[i] = "docnum" if hit else None
        if hit is None and len(r.src_k) > 25:
            hit = next((k for k, d0, w0, s0 in reps if s0 == r.src_k), None)  # same cited text
            if hit: how[i] = "src"
        if hit is None and ws:
            cand = [x for x in reps if not (dn and x[1] and not (dn & x[1]))]   # never merge tools with different legal numbers
            best = max(cand, key=lambda x: len(ws & x[2])/max(1, len(ws | x[2])), default=None)
            if best and len(ws & best[2])/max(1, len(ws | best[2])) >= 0.5: hit = best[0]; how[i] = "words"
        if hit is None: hit = f"{jur}#{len(reps) + 1}"; reps.append((hit, dn, ws, r.src_k)); how[i] = "first"
        tid[i] = hit
D["tool_id"] = D.index.map(tid); D["match"] = D.index.map(how)
# one survey per tool x firm: the 2026 edition replaces the 2025 one
D = D.sort_values("edition", ascending=False).drop_duplicates(["tool_id", "firm_n"]).reset_index(drop=True)
D.to_parquet(f"{ZD}/oxcpm/cpm_procurement_surveys.parquet")
log.update({"surveys": int(len(D)), "tools": int(D.tool_id.nunique()), "jurisdictions": int(D.jurisdiction.nunique()),
            "tools_per_jurisdiction": D.groupby("jurisdiction").tool_id.nunique().to_dict(),
            "firms_per_tool": D.groupby("tool_id").firm.nunique().value_counts().sort_index().to_dict(),
            "median_answered_cells": float(D.answered_cells.median())})
json.dump(log, open(OUT/"r44a_parse_log.json", "w"), indent=1, default=str)
print(json.dumps({k: v for k, v in log.items() if k != "unparsed"}, indent=1, default=str)); print("unparsed:", log["unparsed"][:10])
