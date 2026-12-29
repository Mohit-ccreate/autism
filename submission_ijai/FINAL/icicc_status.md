# ICICC-2027 Publication Status Investigation (`icicc_status.md`)

**Assessed Title:** *A Methodological Audit and Reproducible Benchmark of Machine Learning for Autism Screening: Behavioral Tautologies, Scanner Generalization, and Uncertainty-Aware Decision Support*  
**Assessed Authors:** Ratna Patil, Mohit Agrawal, Tanay Agrawal, Ayush Bagde, Shreyash Bhandare, Vibhav Bagade  
**Inspection Date:** December 5, 2026  

## Verdict: **UNDETERMINED**

---

## 1. Evidence Inspected in Local Workspace Files & Git History

1. **`final_overleaf/README_REPRODUCE.md`** (lines 3–4): Identifies the codebase as reproducing all findings, figures, and tables for `"A Methodological Audit and Reproducible Benchmark of Machine Learning for Autism Screening: Behavioral Tautologies, Scanner Generalization, and Uncertainty-Aware Decision Support" (ICICC-2027 CRC, Springer LNCS)`.
2. **`final_overleaf/CHANGELOG.md`** (lines 1–6): Dated `November 2026`, titled `CHANGELOG: ICICC-2027 Camera-Ready (CRC) Submission` with `Target Venue: ICICC-2027, Springer Lecture Notes in Computer Science (LNCS)`.
3. **`final_overleaf/TODO_FOR_AUTHOR.md`** (lines 1–33): Lists Springer EquinOCS / ICICC-2027 submission steps with all checkboxes still unchecked (`- [ ]`), including `"Submit the compiled PDF and source archive (final_overleaf.zip) via the Springer EquinOCS submission system"` and dataset access date confirmations (`[Date to confirm]`).
4. **`final_overleaf/response_to_reviewers.md`** & **`response_to_reviewers.tex`** (lines 1–11): Addressed to `Reviewers and the Meta-Reviewer` for `ICICC-2027 Camera-Ready (CRC) Submission, Springer LNCS`, indicating that peer review comments were received and a camera-ready revision package was drafted.
5. **`ICICC2027_Autism_CRC.zip`**: Contains 9 Springer LNCS template files (`llncs.cls`, `splncs04.bst`, `samplepaper.tex`, `samplepaper.pdf`, etc.) timestamped `2026-11-24`.
6. **Git History (`git log`)**: Revision commits on `paper-revision` span `2026-10-11` (`252779e`) through `2026-11-17` (`f00bfaf refactor(revision): complete peer-review revision pass and add verified references`), followed by `2026-12-05` (`667430a` / tag `v1.0-ijai`).

---

## 2. Live Web & Bibliographic Registry Searches (December 5, 2026)

| Source Queried | Query Scope | Result & URL |
|---|---|---|
| **ICICC Official Site** | `site:icicc-conf.com` for title, `"Ratna Patil"`, `"Mohit Agrawal"`, proceedings | **0 matching paper/author records.** Confirmed ICICC 2027 (10th conference) is scheduled for **February 5–6, 2027** (`https://www.icicc-conf.com`). |
| **Springer Nature Link** | `site:link.springer.com` for exact title & `"Ratna Patil" "autism screening"` | **0 matching publications.** |
| **DBLP** | `site:dblp.org` & `https://dblp.org/search/publ/api` | **0 matching records** for the title or author-paper combination. |
| **Google Scholar** | `site:scholar.google.com` for exact title & `"Ratna Patil" "Mohit Agrawal" autism` | **0 matching records.** |
| **Crossref API** | `https://api.crossref.org/works?query.title=...` | **0 matching DOIs** for either title. |
| **OpenAlex API** | `https://api.openalex.org/works?search=...` | **0 matching works** for either title. |

---

## 3. Rationale for `UNDETERMINED` Classification

Public academic indices, publisher platforms, and the conference website show **no published record** as of December 5, 2026 (and the ICICC-2027 conference event itself is scheduled for February 5–6, 2027). However, the local `final_overleaf/` camera-ready files and `response_to_reviewers.*` demonstrate that an earlier Springer LNCS manuscript underwent an ICICC-2027 review cycle. Because the authors' private Springer EquinOCS submission portal records (whether the camera-ready paper was formally accepted/signed vs. withdrawn/declined prior to publication) cannot be accessed from local files or public APIs, the definitive administrative status is **`UNDETERMINED`**. Authors must confirm EquinOCS status directly to select Letter A (`unpublished/withdrawn`) or Letter B (`accepted/in-press/published extended version`).
