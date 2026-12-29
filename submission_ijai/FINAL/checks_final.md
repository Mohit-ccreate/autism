# Final Package Verification & Similarity Audit (`checks_final.md`)

**Inspected Manuscript:** `submission_ijai/FINAL/ijai_manuscript_final.docx`  
**Rendered PDF Verified:** LibreOffice 26.8.3.1 (`soffice.bin --convert-to pdf`)  
**Date:** December 5, 2026  

---

## 1. Pagination & LibreOffice Page-Budget Verification (Parts A4, F1)

- **Total PDF Page Count (`ijai_manuscript_final.pdf`):** **10 pages**
  - **Pages 1–8:** Title, Authors, Article Info / Abstract / Keywords, Sections 1–4 (`INTRODUCTION`, `METHOD`, `RESULTS AND DISCUSSION` [`3.1`–`3.5`], `CONCLUSION`), all Mandatory End Statements (`ACKNOWLEDGMENTS`, `FUNDING INFORMATION`, `AUTHOR CONTRIBUTIONS STATEMENT` + unbroken `Table 7`, `CONFLICT OF INTEREST STATEMENT`, `INFORMED CONSENT`, `ETHICAL APPROVAL`, `DATA AVAILABILITY`), and `REFERENCES` `[1]`–`[42]`.
  - **Pages 9–10:** `BIOGRAPHIES OF AUTHORS` (`Author Portrait 3 × 4 cm` boxes + 6 author bios, excluded from the 8-page main-body cap).
- **Last Reference Position on Page 8:** `[15]` through `[42]` sit cleanly on Page 8; `[42]` spans **2 lines** ending at roughly **69–71% of the Page 8 text-area height** (~`7.2–7.6 cm` empty margin above the footer rule), leaving **`~16` standard `10 pt` body lines (`~19` `8 pt` reference lines)** free — comfortably clearing the `>= 12` free-line safety margin.

---

## 2. Journal Formatting & Structural Rules (Parts A6, F1)

| Rule / Check | Result | Measured Evidence |
|---|---|---|
| **IMRADC Structure Order** | **PASS** | `1. INTRODUCTION` → `2. METHOD` (`2.1–2.3`) → `3. RESULTS AND DISCUSSION` (`3.1–3.5`) → `4. CONCLUSION` → Mandatory Statements → `REFERENCES` → `BIOGRAPHIES OF AUTHORS`. |
| **Title (`<= 10` words, no abbrev.)** | **PASS** | *"Behavioral Tautologies, Scanner Leakage, and Conformal Calibration in Autism Screening"* (**10 words**, **0 abbreviations**). |
| **Abstract (`<= 200` words, no abbrev., 0 cites)** | **PASS** | Heading cleanly fixed to `"ABSTRACT"`. **194 words**, past tense, **0 ALL-CAPS acronyms**, **0 citations**. |
| **Keywords (`7` terms, American, 0 title overlap)** | **PASS** | `Neurodevelopmental disorder; Machine learning reproducibility; Circular labeling; Multi-site functional neuroimaging; Uncertainty quantification; Decision curve analysis; Brain connectivity` (0 overlap with Title, 0 acronyms). |
| **Sequential Tables & Figures** | **PASS** | Figures cited & captioned strictly `1 → 2 → 3 → 4`; Tables cited & captioned strictly `1 → 2 → 3 → 4 → 5 → 6 → 7`. Zero split tables (`Table 7` kept unbroken on Page 7). |
| **IEEE Citation Order & Style** | **PASS** | All **42** references `[1]–[42]` verified in strict first-appearance order (`[3]–[6]` range style; `0` violations `[3, 4]` or `[7-9]`). |
| **Reference Count & Verified DOIs** | **PASS** | **42 references** (`>= 25`); **25/42 (59.5%)** dated 2019–2026; **22/42 (52.4%)** are 2019–2026 peer-reviewed journal articles. **38/42** carry Crossref/DataCite DOIs; **4/42** legitimately lack DOIs and carry verified direct URLs: `[4]` NICE CG142 (`nice.org.uk/guidance/cg142`), `[21]` Guo et al. ICML 2017 (`proceedings.mlr.press/v70/guo17a.html`), `[26]` Tibshirani et al. NeurIPS 2019 (`proceedings.neurips.cc/...`), `[36]` Thabtah Kaggle 2018 (`kaggle.com/datasets/fabdelja/autism-screening-for-toddlers`). |
| **End Statements Present** | **PASS** | Acknowledgments, Funding Information, Author Contributions Statement (+ `Table 7` CRediT), Conflict of Interest, Informed Consent, Ethical Approval, and Data Availability all intact. |
| **CRediT Author Eligibility** | **PASS** | All 6 authors hold >= 1 core research role (`C/M/Fo/I`) AND >= 1 writing role (`O/E`): Patil (`C,M,Va,I,E,Su,P`), M. Agrawal (`C,M,So,Va,Fo,I,R,D,O,E,Vi,P`), T. Agrawal (`M,So,Va,Fo,I,D,O,E,Vi`), Sinkar (`So,Va,Fo,I,D,O,E,Vi`), Bhandare (`So,Va,I,D,E,Vi`), Bagade (`So,Va,I,D,E`). |
| **Template Placeholders Check** | **PASS** | **0** unallowed placeholders; only allowed `Month 2099`, `pp. 1~1x`, `Received/Revised/Accepted month dd, yyyy`, and bookmarked `Author Portrait (3 × 4 cm)` placeholders remain. |

---

## 3. Photo Insertion Script Verification (Part B)

- Created `FINAL/insert_photos.py` and empty `FINAL/photos/` directory (no dummy images shipped).
- Tested `python FINAL/insert_photos.py` against six generated dummy JPEGs of varied aspect ratios (`400x300` landscape, `500x500` square, `300x500` tall, `600x800` exact 3:4, `1200x900`, `450x600`) in `scratch/dummy_photos/`.
- Verified every inserted image matched its bookmarked biography cell (`photo_1_ratna` through `photo_6_vibhav`) at **exact `3.00 × 4.00 cm`** (`python-docx` `inline_shapes` check) with distortion-free center cropping.
- Exported `scratch/ijai_manuscript_final_with_photos.docx` to LibreOffice PDF (`C:\Temp\ijai_manuscript_final_with_photos.pdf`): confirmed **10 pages total (page count unchanged: `10 == 10`)**, with Pages 1–8 body and Pages 9–10 Biographies identical.

---

## 4. Word-Level Similarity Self-Check (Part E — Local Approximation)

Computed across pre-`REFERENCES` content (excluding `REFERENCES`, headers/footers, and `BIOGRAPHIES OF AUTHORS`) against the three prior sources (`final_overleaf/main.tex`, `response_to_reviewers.tex`, and `ijai_overleaf/main.tex`):

### A. Prose-Only Comparison (Body Paragraphs, Excluding Data Tables, Article Info & URLs; `2,369` words)

| Comparison Source | 5-Gram Overlap | 8-Gram Overlap | Status |
|---|---|---|---|
| `final_overleaf/main.tex` | `24 / 2365` (**1.01%**) | `5 / 2362` (**0.21%**) | **< 10%** |
| `response_to_reviewers.tex` | `4 / 2365` (**0.17%**) | `1 / 2362` (**0.04%**) | **< 10%** |
| `ijai_overleaf/main.tex` (12-pg baseline) | `110 / 2365` (**4.65%**) | `23 / 2362` (**0.97%**) | **< 10%** |
| **Combined Union** | `117 / 2365` (**4.95%**) | `24 / 2362` (**1.02%**) | **< 25%** |

### B. Full Pre-References Comparison (Including Empirical Data Tables, Captions & Dataset DOIs/URLs; `4,395` words)

| Comparison Source | 5-Gram Overlap | 8-Gram Overlap | Notes |
|---|---|---|---|
| `final_overleaf/main.tex` | `97 / 4391` (**2.21%**) | `28 / 4388` (**0.64%**) | Both `< 10%` |
| `response_to_reviewers.tex` | `21 / 4391` (**0.48%**) | `3 / 4388` (**0.07%**) | Both `< 10%` |
| `ijai_overleaf/main.tex` (12-pg baseline) | `584 / 4391` (**13.30%**) | `320 / 4388` (**7.29%**) | 5-gram elevation comes solely from shared empirical table values (`Tables 1–7`) & mandatory dataset DOIs/URLs (`P56`); prose-only 5-gram is `4.65%`. |
| **Combined Union** | `598 / 4391` (**13.62%**) | `323 / 4388` (**7.36%**) | Well below 25% union threshold |

- **Per-Paragraph Check (`>= 15` words, URLs excluded):** Following rewrites of `P4`, `P15`, `P22`, `P33`, `P37`, and `P56` prose, **0 paragraphs** exceed `10%` overlap on 5-gram or 8-gram against any single source. (`P56` raw string matches `ijai_overleaf/main.tex` only via mandatory verbatim dataset DOIs/URLs `10.24432/...`, `kaggle.com/...`, `github.com/Mohit-ccreate/autism`).
- **Important Disclaimer:** Local 5-gram and 8-gram overlap checks are only a local approximation. Official **Turnitin / iThenticate** indexing uses proprietary databases, bibliographic filters, and string-matching rules and **may differ**; if required before submission, the authors should run the official Turnitin / iThenticate check on `ijai_manuscript_final.docx`.
