# Read Me First — IJ-AI Final Submission Guide (`README_FIRST.md`)

**Target Journal:** IAES *International Journal of Artificial Intelligence* (IJ-AI)  
**Final Manuscript:** `submission_ijai/FINAL/ijai_manuscript_final.docx`  
**Verified Pagination (LibreOffice PDF):** Pages 1–8 (`Title` through `REFERENCES [42]` with ~16–19 free lines remaining on Page 8); Pages 9–10 (`BIOGRAPHIES OF AUTHORS`).  

---

## Summary of Automated Completions

- **Manuscript & Rules (`checks_final.md`):** Heading `ABSTRACT (10 PT)` cleaned to `ABSTRACT`; Section 3.4 split cleanly into `3.4. Practical Audit Checklist` and `3.5. Limitations`; `4. CONCLUSION` calibrated with like-for-like metric comparisons; all 42 verified references cited sequentially in `[3]–[6]` style (`52.4%` 2019–2026 peer-reviewed journals); all CRediT roles verified; prose-only 8-gram overlap `0.21%` / `0.04%` / `0.97%` (`1.02%` combined).
- **ICICC-2027 Status (`icicc_status.md`):** **`UNDETERMINED`** — Web/Crossref/OpenAlex/DBLP/Scholar searches returned 0 published records as of December 5, 2026 (ICICC-2027 is scheduled for February 5–6, 2027), while local `final_overleaf/` camera-ready files show a conference review cycle was prepared. **How to choose your letter:** *If the ICICC-2027 paper is accepted, in press, or published on EquinOCS, use `editor_comments_B_extended.txt`; otherwise (withdrawn, rejected, or unpublished), use `editor_comments_A_original.txt`.*
- **GitHub Repository (`D1`):** Write access confirmed — added MIT `LICENSE` (`Copyright (c) 2026` all six authors), committed (`667430a` on branch `paper-revision`), created annotated tag `v1.0-ijai`, pushed both `paper-revision` and `v1.0-ijai` to `https://github.com/Mohit-ccreate/autism`, and updated `DATA AVAILABILITY` inside `ijai_manuscript_final.docx` to cite `(branch paper-revision, tag v1.0-ijai)`. All Data Availability DOIs/URLs resolved cleanly.
- **Author Portraits (`insert_photos.py`):** Tested with six generated dummy portraits of mixed aspect ratios in `scratch/`; center-cropped to exact `3.00 × 4.00 cm` with zero distortion and **zero page-count change (`10` pages unchanged)**.
- **Zenodo Metadata (`zenodo.json`):** Prepared locally for optional release archival after acceptance; not uploaded.

---

## ONLY THESE REMAIN FOR THE AUTHORS

1. **Choose `editor_comments_A_original.txt` or `editor_comments_B_extended.txt`:** Check your private Springer EquinOCS ICICC-2027 portal status (*published or accepted → B [fill the publisher permission bracket]; otherwise → A*), and confirm the bracketed AI-tool date range / `[none / list]` line in Section 2 of your chosen letter.
2. **Drop six author photos into `FINAL/photos/` and run `insert_photos.py`:** Save headshots named `1_ratna.jpg`, `2_mohit.jpg`, `3_tanay.jpg`, `4_yogita.jpg`, `5_shreyash.jpg`, and `6_vibhav.jpg` inside `submission_ijai/FINAL/photos/`, then run `python insert_photos.py` inside `submission_ijai/FINAL/` to generate `ijai_manuscript_final_with_photos.docx`.
3. **Optionally run Turnitin / iThenticate on the final DOCX:** Verify official publisher similarity screening on `ijai_manuscript_final.docx` (or `ijai_manuscript_final_with_photos.docx`) prior to portal upload.
4. **Upload to the IJ-AI portal using `portal_fields.txt`:** Upload `ijai_manuscript_final_with_photos.docx`, paste your chosen editor letter (`A` or `B`), and copy title, abstract, 7 keywords, author emails/affiliations, statements, and the 3 recommended reviewers from `portal_fields.txt`.
