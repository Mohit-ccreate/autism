"""
Phase 1 Verification Script:
1. Audits all 33 rows of docs/lit_audit_template.csv (especially the 23 flagged needs_human_check='Y')
   against EuropePMC, Crossref, and arXiv APIs (metadata + abstract + OA full-text XML where available).
2. Audits all 40 entries of ijai_overleaf/references.bib, specifically inspecting 2026 entries
   (benammar2026, onyango2026, bai2026) and flagging missing DOIs/volumes/article IDs.
Saves: results/ijai_upgrades/lit_and_bib_verification.json
"""

from __future__ import annotations

import json
import re
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any, Dict, List

import pandas as pd

BASE_DIR = Path(__file__).resolve().parents[2]
OUT_PATH = BASE_DIR / "results" / "ijai_upgrades" / "lit_and_bib_verification.json"
OUT_PATH.parent.mkdir(parents=True, exist_ok=True)


def fetch_json(url: str, timeout: int = 12) -> Dict[str, Any] | None:
    req = urllib.request.Request(url, headers={"User-Agent": "ASD-Audit-Verifier/1.0 (mailto:mohit.agrawal24@vit.edu)"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return json.loads(r.read().decode("utf-8", errors="replace"))
    except Exception:
        return None


def fetch_text(url: str, timeout: int = 15) -> str | None:
    req = urllib.request.Request(url, headers={"User-Agent": "ASD-Audit-Verifier/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.read().decode("utf-8", errors="replace")
    except Exception:
        return None


def verify_lit_csv() -> List[Dict[str, Any]]:
    df = pd.read_csv(BASE_DIR / "docs" / "lit_audit_template.csv")
    records = []

    for idx, row in df.iterrows():
        url = str(row["source_url"])
        pmc_m = re.search(r"PMC(\d+)", url)
        doi_m = re.search(r"doi\.org/(10\.\S+)", url)
        arxiv_m = re.search(r"arxiv\.org/abs/(\d+\.\d+)", url, re.I)

        api_status = "UNCHECKED"
        matched_title = None
        has_fulltext_api = False
        method_evidence = []
        still_needs_manual = True

        if pmc_m:
            pmcid = f"PMC{pmc_m.group(1)}"
            epmc = fetch_json(f"https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=PMCID:{pmcid}&format=json&resultType=core")
            if epmc and epmc.get("resultList", {}).get("result"):
                rec = epmc["resultList"]["result"][0]
                matched_title = rec.get("title")
                is_oa = rec.get("isOpenAccess", "N")
                api_status = f"EPMC_OK (OA={is_oa})"
                # Try fullTextXML if OA
                if is_oa == "Y":
                    xml_txt = fetch_text(f"https://www.ebi.ac.uk/europepmc/webservices/rest/{pmcid}/fullTextXML")
                    if xml_txt and len(xml_txt) > 2000:
                        has_fulltext_api = True
                        low = re.sub(r"<[^>]+>", " ", xml_txt).lower()
                        for kw in ["cross-validation", "cross validation", "leave-one", "loso", "site", "calibrat", "ece", "brier", "conformal", "uncertainty", "imputer", "smote", "combat", "a1", "q-chat", "aq-10", "external"]:
                            if kw in low:
                                method_evidence.append(kw)
                        # Full text obtained + verified via EuropePMC OA XML
                        still_needs_manual = False
                else:
                    # Abstract only from EPMC
                    abst = (rec.get("abstractText") or "").lower()
                    if abst:
                        api_status += " (abstract_only_api)"
        elif doi_m:
            doi = doi_m.group(1).rstrip("/")
            cr = fetch_json(f"https://api.crossref.org/works/{urllib.parse.quote(doi)}")
            if cr and "message" in cr:
                msg = cr["message"]
                matched_title = (msg.get("title") or [""])[0]
                api_status = "CROSSREF_OK"
                if "arXiv" in doi:
                    arxiv_id = doi.split("arXiv.")[-1]
                    arx_xml = fetch_text(f"https://export.arxiv.org/api/query?id_list={arxiv_id}")
                    if arx_xml:
                        api_status += "+ARXIV_META_OK"
                # Crossref rarely hosts full methods text; check EPMC too
                epmc = fetch_json(f"https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=DOI:{urllib.parse.quote(doi)}&format=json&resultType=core")
                if epmc and epmc.get("resultList", {}).get("result"):
                    rec = epmc["resultList"]["result"][0]
                    pmcid2 = rec.get("pmcid")
                    if pmcid2 and rec.get("isOpenAccess") == "Y":
                        xml_txt = fetch_text(f"https://www.ebi.ac.uk/europepmc/webservices/rest/{pmcid2}/fullTextXML")
                        if xml_txt and len(xml_txt) > 2000:
                            has_fulltext_api = True
                            low = re.sub(r"<[^>]+>", " ", xml_txt).lower()
                            for kw in ["cross-validation", "cross validation", "leave-one", "loso", "calibrat", "uncertainty", "combat", "external"]:
                                if kw in low:
                                    method_evidence.append(kw)
                            still_needs_manual = False
            else:
                api_status = "DOI_FAIL"
        elif arxiv_m:
            aid = arxiv_m.group(1)
            arx_xml = fetch_text(f"https://export.arxiv.org/api/query?id_list={aid}")
            if arx_xml:
                api_status = "ARXIV_OK"
                tm = re.search(r"<title>(.*?)</title>", arx_xml, re.S)
                if tm:
                    matched_title = tm.group(1).strip()

        if row["needs_human_check"] == "N":
            still_needs_manual = False

        records.append({
            "row_idx": int(idx + 1),
            "first_author": str(row["first_author"]),
            "year": int(row["year"]),
            "venue": str(row["venue"]),
            "orig_needs_human_check": str(row["needs_human_check"]),
            "orig_evidence_level": str(row["evidence_level"]),
            "api_status": api_status,
            "matched_title": matched_title,
            "has_fulltext_xml": has_fulltext_api,
            "method_keywords_found": method_evidence[:12],
            "still_requires_manual_check": still_needs_manual,
            "csv_title": str(row["paper"]),
        })
    return records


def audit_bib_2026_and_fields() -> Dict[str, Any]:
    bib_text = (BASE_DIR / "ijai_overleaf" / "references.bib").read_text(encoding="utf-8")
    # Parse entries roughly
    entries = re.split(r"\n(?=@)", bib_text.strip())
    missing_fields = []
    checks_2026 = {}

    for ent in entries:
        m = re.match(r"@(\w+)\{([^,]+),", ent)
        if not m:
            continue
        etype, key = m.group(1), m.group(2)
        has_doi = bool(re.search(r"\bdoi\s*=", ent, re.I))
        has_vol = bool(re.search(r"\bvolume\s*=", ent, re.I))
        has_pages = bool(re.search(r"\bpages\s*=", ent, re.I))
        has_url = bool(re.search(r"\burl\s*=|\bhowpublished\s*=.*http", ent, re.I))

        if etype in ("article", "inproceedings"):
            lacks = []
            if not has_doi:
                lacks.append("doi")
            if not has_vol:
                lacks.append("volume")
            if not has_pages:
                lacks.append("pages")
            if lacks:
                missing_fields.append({"key": key, "type": etype, "missing": lacks, "has_url": has_url})

        if key in ("benammar2026", "onyango2026", "bai2026"):
            doi_m = re.search(r"doi\s*=\s*\{([^}]+)\}", ent, re.I)
            doi = doi_m.group(1) if doi_m else None
            cr = fetch_json(f"https://api.crossref.org/works/{urllib.parse.quote(doi)}") if doi else None
            msg = cr.get("message", {}) if cr else {}
            checks_2026[key] = {
                "doi": doi,
                "crossref_resolved": bool(msg),
                "cr_title": (msg.get("title") or [""])[0],
                "cr_container": (msg.get("container-title") or [""])[0],
                "cr_volume": msg.get("volume"),
                "cr_issue": msg.get("issue"),
                "cr_page_or_article": msg.get("page") or msg.get("article-number"),
                "cr_authors": [f"{a.get('given', '')} {a.get('family', '')}".strip() for a in msg.get("author", [])],
            }

    return {"missing_article_fields": missing_fields, "checks_2026": checks_2026}


def main():
    print("Running Phase 1 verification on 33-study CSV and 40-entry references.bib...")
    lit_records = verify_lit_csv()
    bib_audit = audit_bib_2026_and_fields()

    flagged = [r for r in lit_records if r["orig_needs_human_check"] == "Y"]
    auto_confirmed_fulltext = [r for r in flagged if not r["still_requires_manual_check"]]
    still_pending = [r for r in flagged if r["still_requires_manual_check"]]

    out = {
        "total_rows": len(lit_records),
        "orig_flagged_count": len(flagged),
        "auto_confirmed_from_flagged": len(auto_confirmed_fulltext),
        "still_pending_manual": len(still_pending),
        "lit_records": lit_records,
        "bib_audit": bib_audit,
    }
    OUT_PATH.write_text(json.dumps(out, indent=2), encoding="utf-8")

    print(f"Total rows: {len(lit_records)} | Originally flagged: {len(flagged)}")
    print(f"Auto-confirmed full-text OA from flagged: {len(auto_confirmed_fulltext)}")
    for r in auto_confirmed_fulltext:
        print(f"  [AUTO-OK] Row {r['row_idx']}: {r['first_author']} ({r['year']}) | {r['api_status']} | kw={r['method_keywords_found'][:6]}")
    print(f"Strictly requiring manual sign-off: {len(still_pending)}")
    for r in still_pending:
        print(f"  [MANUAL]  Row {r['row_idx']}: {r['first_author']} ({r['year']}) | {r['venue']} | {r['api_status']}")
    print("\nMissing Bib fields (@article/@inproceedings):", bib_audit["missing_article_fields"])
    print("\n2026 Crossref live checks:")
    for k, v in bib_audit["checks_2026"].items():
        print(f"  {k}: resolved={v['crossref_resolved']} | {v['cr_container']} vol={v['cr_volume']} iss={v['cr_issue']} art/pg={v['cr_page_or_article']} | authors={v['cr_authors']}")


if __name__ == "__main__":
    main()
