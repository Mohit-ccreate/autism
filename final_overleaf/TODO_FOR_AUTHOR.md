# TODO_FOR_AUTHOR.md — Action Items for Author Prior to Final Submission

This document lists all action items, verification checks, and editorial tasks that require direct author confirmation before uploading to the Springer EquinOCS / ICICC-2027 portal.

---

## 1. Designated Corresponding Author & Metadata Confirmation
- [ ] **Corresponding Author:** In `final_overleaf/main.tex` (line 28), confirm whether Mohit Agrawal is the designated corresponding author, or update the `\thanks{Corresponding author: ...}` tag to the designated author.
- [ ] **Author Order & Affiliations:** Verify the spelling of all six author names, departmental affiliation, and institutional email addresses in `main.tex`.
- [ ] **ORCID Identifiers:** If desired, add `\orcidID{XXXX-XXXX-XXXX-XXXX}` blocks next to author names for any author wishing to display their ORCID.

## 2. Dataset Access Date Confirmation
- [ ] In `final_overleaf/references.bib`, three UCI entries and one Kaggle entry currently have note placeholders:
  - `uci_adult`: `note = {Accessed: [Date to confirm]}`
  - `uci_adolescent`: `note = {Accessed: [Date to confirm]}`
  - `uci_child`: `note = {Accessed: [Date to confirm]}`
  - `thabtah2018toddler`: `note = {Accessed: [Date to confirm]}`
  *Please replace `[Date to confirm]` with the actual month/year you downloaded these datasets (e.g., `Accessed: October 2024` or `Accessed: March 2025`).*

## 3. Overleaf Final Compilation & Page Budget Verification
- [ ] Upload `final_overleaf.zip` to Overleaf (select **"New Project" $\to$ "Upload Project"**).
- [ ] Set the Overleaf compiler to **pdfLaTeX** and TeX Live version to **2024** or **2025**.
- [ ] Verify that `main.tex` compiles cleanly with zero errors.
- [ ] **Page Limit Check:** Confirm that the compiled document is strictly within the Springer ICICC-2027 page limit (strictly $\le 14$ pages, estimated at ~13.5 pages).
- [ ] Verify that all 17 vector figure PDFs render with crisp typography and legible fonts at single/double column widths.

## 4. Turnitin / iThenticate Similarity Check
- [ ] Run the compiled PDF through Turnitin / iThenticate prior to final submission.
- [ ] Ensure similarity is strictly below 15% (with standard bibliography exclusions). All prose across all sections has been uniquely drafted to prevent self-plagiarism or boilerplate flags.

## 5. EquinOCS Camera-Ready Upload
- [ ] Submit the compiled PDF and source archive (`final_overleaf.zip`) via the Springer EquinOCS submission system.
- [ ] Upload the detailed response letter (`response_to_reviewers.pdf` compiled from `response_to_reviewers.tex` or `response_to_reviewers.md`).
