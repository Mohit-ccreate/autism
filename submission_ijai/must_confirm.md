# Author Action Items Requiring Confirmation Before Journal Upload (`must_confirm.md`)

All technical facts, verified DOIs, metrics, and formatting rules in `submission_ijai/ijai_manuscript.docx` and `editor_comments.txt` have been checked against source files and live databases. **The items below cannot be resolved by an automated pass and MUST be confirmed/completed by the authors prior to submitting to IAES *International Journal of Artificial Intelligence* (IJ-AI).**

---

## 1. CRITICAL: ICICC-2027 Conference Paper Status & Conflict Check

- **Issue:** The workspace contains an earlier conference version (`final_overleaf.zip`, including `response_to_reviewers.tex` referencing Springer LNCS / ICICC-2027).
- **Publisher Policy Check (IAES IJ-AI / Springer Nature):** A manuscript cannot be concurrently under review or published verbatim elsewhere. If the ICICC-2027 submission was withdrawn or rejected, no dual-publication conflict exists. If the ICICC-2027 camera-ready was accepted or published, you must EITHER withdraw before proceeding OR declare it transparently in `editor_comments.txt` as an **extended journal version** providing substantial new research (~60%+ new scientific methodology and experiments; `<1%` 8-gram textual overlap with `final_overleaf/main.tex`).
- **Action Required:**
  1. Check your ICICC-2027 / EquinOCS portal status (withdrawn, rejected, accepted/in-press, or published with proceedings DOI).
  2. Replace the bracketed notice `[AUTHORS MUST CONFIRM ICICC-2027 SUBMISSION/WITHDRAWAL/EXTENSION STATUS HERE]` in `submission_ijai/editor_comments.txt` (Section 1: Originality & Prior-Version Disclosure).
  3. Notice that five substantial new empirical axes already distinguish this journal manuscript from the conference draft:
     - (i) 8-model ABIDE-I LOSO + 5-seed Random-CV benchmark with Holm-adjusted DeLong, McNemar, and Friedman tests;
     - (ii) Fold-isolated Platt Scaling, Temperature Scaling, and Isotonic calibration evaluation;
     - (iii) Class-conditional Mondrian and sex-stratified conformal triage exposing minority/subgroup under-coverage (`62.86%`, `72.41%`) and non-exchangeability under site shift (`87.00%–88.64%`);
     - (iv) Bayes prior-odds prevalence adjustment (10% clinic, 2% community) and Decision Curve Analysis (DCA) net benefit;
     - (v) Multi-configuration 20-site scanner probing (default vs. tuned vs. OLS-deconfounded vs. phenotypes), minimal behavioral battery ($k$-item redundancy), and cross-age AQ-10 transfer.

---

## 2. GitHub Repository License, Release Tag & Archival (`https://github.com/Mohit-ccreate/autism`)

- **Observed Status:** Live check on the GitHub API confirmed `https://github.com/Mohit-ccreate/autism` is public (`default_branch: main`, commit `252779e`), with **`license: None` and `0` release tags**.
- **Action Required:**
  1. Add an OSI-approved license file (`LICENSE`, e.g., MIT or Apache-2.0) to the repository so reviewers and readers can legally reuse/audit your code.
  2. Create a Git release tag (e.g., `v1.0-ijai`) matching the exact submitted codebase, and optionally mint a persistent Zenodo archive DOI linked to that tag.

---

## 3. Author Portraits, Biographies, ORCIDs, and Editorial Dates (`ijai_manuscript.docx`)

1. **Author Portraits (Page 9 — `BIOGRAPHIES OF AUTHORS`):**
   - Replace the six italicized placeholders `Author Portrait (3 × 4 cm)` in the left column of the Biographies table on Page 9 with crisp `3 × 4 cm` headshot photographs for:
     - Dr. Ratna Patil (`ratna.patil@vit.edu`)
     - Mohit Agrawal (`mohit.agrawal24@vit.edu`)
     - Tanay Agrawal (`tanay.agrawal24@vit.edu`)
     - Ayush Bagde (`ayush.bagde24@vit.edu`)
     - Shreyash Bhandare (`shreyash.bhandare24@vit.edu`)
     - Vibhav Bagade (`vibhav.bagade24@vit.edu`)
2. **Biography Wording & Academic Rank:**
   - Confirm exact academic rank/title for **Ratna Patil** (currently phrased neutrally as `"serves on the faculty of Artificial Intelligence & Data Science"` — update to `"is an Assistant/Associate Professor..."` if appropriate) and confirm all student degree stages (`B.Tech. / undergraduate researchers`) and research descriptions. Keep biographies concise (~2–4 lines each) so Page 9 holds all six cleanly.
3. **ORCID iDs & Corresponding Author Check:**
   - Ensure every author's ORCID iD is registered/verified in the IAES Open Journal Systems (OJS) submission portal alongside corresponding author **Mohit Agrawal** (`mohit.agrawal24@vit.edu`). Also verify **CRediT Author Contribution Matrix (Table 7)** checkmarks (`✓`) with all six co-authors before upload.
4. **`Article history` Placeholder Dates (Page 1):**
   - `Received month dd, yyyy`, `Revised month dd, yyyy`, `Accepted month dd, yyyy` were intentionally preserved from `ijai.docx` because IJ-AI editorial production populates official handling dates upon receipt/acceptance. Confirm no manual edit is desired prior to upload.

---

## 4. Generative AI Disclosure Details (`editor_comments.txt`)

- **Action Required:** In `submission_ijai/editor_comments.txt` (Section 2), fill in the exact bracketed `[AI tool name(s), model version(s), and approximate usage dates]` used by your team (e.g., for codebase refactoring scripts, literature metadata extraction checks, and manuscript editing/formatting). Verify that the scope accurately reflects your real workflow and that all authors take full responsibility for every number, reference, and conclusion.
