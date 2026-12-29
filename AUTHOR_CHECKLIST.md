# Author Pre-Submission Checklist (`IJAI_Overleaf_Submission.zip`)

**Target Journal:** IAES International Journal of Artificial Intelligence (IJ-AI)  
**Deliverable Archive:** `IJAI_Overleaf_Submission.zip` (files strictly at archive root for direct Overleaf upload)

---

## 1. Automated Verification Summary (Completed)
- **Bibliography (`ijai_overleaf/references.bib`):** All 40 cited entries verified against primary sources (`verification_report.md` + Crossref/EuropePMC lookups for `delong1988` and `vickers2006`). Zero uncited entries, zero missing cite keys, zero placeholder `[Date to confirm]` access dates.
- **Audit Discrepancy Resolutions:**
  - `n_cal` (`3,238` vs `2,732`): Traced directly to `scripts/run_revision_uncertainty_protocol.py` (per-fold calibration slices range `136–169` across 20 LOSO folds, summing to `3,238`; prior `CHANGELOG.md` `2,732` was a stale manual approximation). Per-fold calibration and Mondrian conformal quantiles are strictly isolated per fold in `scripts/ijai_upgrades/02_mondrian_conformal_and_calibration.py`.
  - `benchmark_leaderboard.json` Reconciliation: Updated Table 4 (`tab:abide_leaderboard`) and text to exact canonical values (RF `65.11%`, LightGBM `64.29%`, Extra Trees `63.11%`, Heinsfeld AE `62.65%`, Linear SVM `63.11%`, Small MLP `61.83%`, L2-LR `61.71%`, Tangent Space `59.72%`; Random-CV L2-LR `62.72%`).
  - `traut2022` Claim Qualification: Replaced unsupported `"N=2,100+"` phrasing with EuropePMC/medRxiv-verified wording (`">2,000 individuals across multi-center MRI cohorts"`).
- **Experimental Upgrades (`scripts/ijai_upgrades/` -> `results/ijai_upgrades/`):**
  - `01_leakage_and_taxonomy.py`: Tabular C1/C2/C3 and ABIDE A1/A2/A3 leakage ablations + 33-study leakage taxonomy.
  - `02_mondrian_conformal_and_calibration.py`: Per-fold Temperature/Platt/Isotonic calibration + Standard LAC vs. Mondrian conformal triage.
  - `03_clinical_utility_dca.py`: Bayes prevalence-adjusted PPV/NPV (1%, 2%, 3%, 10%, benchmark) + Decision Curve Analysis (DCA).
  - `04_generalization_and_fairness.py`: Cross-cohort AQ-10 transfer + Sex/Age/Ethnicity/Site-Volume fairness + Sex group-conditional conformal mitigation (ABIDE Ethnicity column absent in `abide_full_phenotypic.csv`, skipped and documented).
  - `05_stats_and_minimal_battery.py`: Exact paired DeLong's test (Holm-adjusted), McNemar's test, 20-site Friedman test, and in-fold minimal item ablation ($k \in \{3,4,5,6,8,10\}$).

---

## 2. Manual Author Actions Required Before Journal Upload
1. **Local Compilation & 12-Page Cap Verification (PASSED — 11 Pages):**
   - Verified locally via `pdflatex` + `bibtex` (MiKTeX 25.12): `main.pdf` compiled cleanly to **11 pages**, strictly within IJ-AI's 12-page limit for original research articles, with **0 `Overfull \hbox` warnings**, **0 BibTeX warnings**, and **40/40 cited references resolved**.
   - Upload `IJAI_Overleaf_Submission.zip` directly to Overleaf (`pdfLaTeX`). Even after inserting real headshots and ORCID links, all 6 biographies sit cleanly on page 11 with 1 full page of headroom.
2. **Author Headshots & Persistent Profile IDs (`BIOGRAPHIES OF AUTHORS`):**
   - Replace the framed `Photo 3x4 cm` placeholders in `main.tex` with real `3x4 cm` high-resolution headshots (`auth1.jpg`..`auth6.jpg`) for all 6 authors.
   - Replace `[To be added before submission]` with each author's verified **ORCID iD** (mandatory per IJ-AI guidelines) and optional Google Scholar / Scopus / WoS links (icons `orcid.png`, `gscholar.png`, `scopus.png`, `wos.png` can be added from `ijai.rar`).
   - Confirm email addresses for all co-authors (`ratna.patil@vit.edu`, `mohit.agrawal24@vit.edu`, etc.).
3. **Literature Meta-Audit Flagged Rows (`docs/lit_audit_template.csv` & Table 3):**
   - Automated EuropePMC/Crossref verification (`scripts/ijai_upgrades/00_verify_lit_and_bib.py`) confirmed **5 of 23** previously flagged entries (`Sollis 2025`, `Vakadkar 2021`, `Nielsen 2013`, `Li 2018`, `Sherkatghanad 2020`). **18 rows** still strictly require manual full-text sign-off (`Hossain 2021`, `Shrivastava 2024`, `Tartarisco 2021`, `Thabtah 2022`, `Katlariwala 2026`, `Thabtah 2020`, `Hadi 2026`, `Abu-Errub 2025`, `Hasan 2023`, `Heinsfeld 2018`, `Abraham 2017`, `Plitt 2015`, `Huang 2020`, `Bi 2018`, `Shao 2023`, `Dvornek 2017`, `Ktena 2018`, `Kan 2022`).
4. **Bibliography Notes (`references.bib`):**
   - All 2026 DOIs (`benammar2026`: `10.3389/fpubh.2026.1881829`, `onyango2026`: `10.7759/cureus.115572`, `bai2026`: `10.3389/fmed.2026.1974555`) resolve via Crossref; note `onyango2026` Crossref metadata omits volume/issue/article ID (`18(9):e115572` confirmed via PubMed/EuropePMC), and 4 `@inproceedings` entries (`guo2017`, `romano2020`, `tibshirani2019`, `liu2024`) lack Crossref publisher DOIs (verified URLs used instead).
5. **Pre-Submission Overlap / Repository Hygiene Check:**
   - Prior conference working drafts (`main.tex`, `final_overleaf.zip`) exist in `https://github.com/Mohit-ccreate/autism`. Ensure the `README.md` clearly distinguishes earlier conference working files from this expanded journal manuscript to prevent automated similarity flags during journal screening.
