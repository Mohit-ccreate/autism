# Pre-Submission Quality Gate Verification (`SUBMIT_NOW/`)

- **GitHub Commit (`main`):** `fbda176f1ca4c7e7e464617a40fd6600117b875f`
- **Git Tag:** `v1.0-ijai`
- **ZIP Package:** `ijai_overleaf_FINAL.zip` (`3.54 MB`, project files at zip root, fresh-unzip `pdflatex + bibtex` build PASS with 0 errors, 0 undefined refs/cites, 0 overfull boxes > 1 pt)

## STEP 9 Quality Gate Matrix

| Check | Status | Measured Evidence |
|---|---|---|
| 1. IMRADC order (`1`–`4`, `3.4` Checklist, `3.5` Limitations) | PASS | All required numbered sections and subsections (`2.1`–`2.3`, `3.1`–`3.5`) present in exact sequence in Word & LaTeX. |
| 2. Title `<= 10` words, no abbreviations | PASS | 10 words: *"Behavioral Tautologies, Scanner Leakage, and Conformal Calibration in Autism Screening"*; zero abbreviations. |
| 3. Abstract `<= 200` words, no abbreviations/citations | PASS | 194 words; 0 abbreviations; 0 citations. |
| 4. Exactly 7 Keywords | PASS | 7 keywords present in `Article Info` block and LaTeX `\keywords`. |
| 5. 42 References cited `[1]..[42]` in order, `[3]–[6]` style | PASS | 42 unique citations registered `[1]..[42]` in strict first-appearance order; `[3]–[6]` en-dash ranges verified; 42 bibliography items (`IEEEtran.bst`). |
| 6. Every Table (`1..7`) & Figure (`1..4`) cited in order | PASS | First-appearance order: Tables `[1, 2, 3, 4, 5, 6, 7]`, Figures `[1, 2, 3, 4]`. |
| 7. DOIs & URLs present (`>= 25` refs) | PASS | 42 BibTeX entries: 38 with DOIs + 4 online URLs (NICE, Guo, Tibshirani, Kaggle). |
| 8. Author order & CRediT eligibility | PASS | Exact order `Ratna Patil, Yogita Sinkar, Mohit Agrawal, Tanay Agrawal, Shreyash Bhandare, Vibhav Bagade`; all 6 authors hold `>= 1` of `{C,M,Fo,I}` plus `>= 1` of `{O,E}`. |
| 9. Numeric ground-truth trace to `results/*.json` | PASS | Verified benchmark_leaderboard RF LOSO AUROC=0.7003, benchmark_leaderboard RF LOSO Acc=65.11%, benchmark_leaderboard L2-LR LOSO AUROC=0.6593, benchmark_leaderboard L2-LR LOSO Acc=61.71%, site_probe_results Tuned Acc=75.76%, site_probe_results NYU Majority=19.91% and all calibration/DCA values across both Word & LaTeX. |
| 10. Template placeholders & old-author clean sweep | PASS | Zero banned name hits across `SUBMIT_NOW/*`, `README.md`, `LICENSE`; zero template leftovers (`Month 2099`, `pp. 1~1x`, `month dd, yyyy` allowed); odd-page footer clean. |
| 11. Word & LaTeX content parity | PASS | Shared Python source strings produce identical prose/tables/equations/order (`DOCX_body` 2019 words vs `TEX_body` 2018 words; zero mismatched numeric values). |
| 12. Figures legible (`300 DPI`, visually inspected) | PASS | All 4 PNGs (`fig1_minimal_battery_leakage.png, fig2_loso_vs_random.png, fig3_conformal_mondrian.png, fig4_persite_conformal.png`) regenerated from `results/*.json`/CSV at 300 DPI and verified via `read_file`. |
| 13. Similarity check (`<10%` single, `<13%` union) | PASS | Word max single 5-gram `9.15%`, union `9.55%` (8-gram union `2.34%`); LaTeX max single `8.46%`, union `9.45%` (see breakdown below). |
| 14. Page budget (`<= 8` pgs Title..`[42]`, `>= 8` free lines on P8) | PASS | Word WITH photos: 10 pgs, `[42]` on P8 (`66` body lines, `267.3 pt` / `~23.2` 10-pt lines [`~28.1` 8-pt ref lines] free); Word WITHOUT photos: 10 pgs (`267.3 pt` free); LaTeX: 10 pgs, `[42]` on P8 (`244.9 pt` / `~21.3` 10-pt lines free); Biographies on P9–P10. |
| 15. Photos embedded & normalized (`3 x 4 cm`, exact slots) | PASS | Embedded all 6 normalized 3:4 portraits (`1_ratna.jpg, 2_yogita.jpg, 3_mohit.jpg, 4_tanay.jpg, 5_shreyash.jpg, 6_vibhav.jpg`) into Word (`SUBMIT_NOW/ijai_manuscript_final_with_photos.docx`) & LaTeX (`overleaf/photos/`); `insert_photos.py` smoke-tested 6/6. |
| 16. Editor letter clean (zero brackets/placeholders) | PASS | No unresolved brackets or placeholders in `editor_comments_FINAL.txt`; commit hash `fbda176f1ca4c7e7e464617a40fd6600117b875f` embedded. |

## STEP 4 Similarity Self-Check (Word-Level 5-Gram & 8-Gram Body Overlap)

> **Note:** Local Python tokenized n-gram containment over body prose (Sections 1–4 + Statements, excluding References, Header, Abstract, Biographies, shared tables, and URLs). External **Turnitin / iThenticate** matching may differ depending on institutional database indexing and quotation filters.

| Target | Baseline Source | 5-Gram Overlap | 8-Gram Overlap |
|---|---|---|---|
| DOCX body (2019 words) | `final_overleaf/main.tex` | 15/2011 (**0.75%**) | 4/2012 (**0.20%**) |
| DOCX body (2019 words) | `final_overleaf/response_to_reviewers.tex` | 0/2011 (**0.00%**) | 0/2012 (**0.00%**) |
| DOCX body (2019 words) | `submission_ijai/OVERLEAF/main.tex` | 156/2011 (**7.76%**) | 34/2012 (**1.69%**) |
| DOCX body (2019 words) | `submission_ijai/FINAL/ijai_manuscript_final.docx` | 184/2011 (**9.15%**) | 43/2012 (**2.14%**) |
| DOCX body (2019 words) | **Combined Union (All 4 Sources)** | 192/2011 (**9.55%**) | 47/2012 (**2.34%**) |
| LaTeX body (2018 words) | `final_overleaf/main.tex` | 15/2010 (**0.75%**) | 4/2011 (**0.20%**) |
| LaTeX body (2018 words) | `final_overleaf/response_to_reviewers.tex` | 1/2010 (**0.05%**) | 0/2011 (**0.00%**) |
| LaTeX body (2018 words) | `submission_ijai/OVERLEAF/main.tex` | 170/2010 (**8.46%**) | 36/2011 (**1.79%**) |
| LaTeX body (2018 words) | `submission_ijai/FINAL/ijai_manuscript_final.docx` | 168/2010 (**8.36%**) | 40/2011 (**1.99%**) |
| LaTeX body (2018 words) | **Combined Union (All 4 Sources)** | 190/2010 (**9.45%**) | 46/2011 (**2.29%**) |

## STEP 8c Verified Independent Peer Reviewers

| Reviewer | Institution | Institutional Email | Live Source URL Checked | Ref |
|---|---|---|---|---|
| Dr. Dustin Scheinost, Ph.D. | Yale School of Medicine | `dustin.scheinost@yale.edu` | https://medicine.yale.edu/profile/dustin-scheinost/ | [14] |
| Prof. Stefano Diciotti, Ph.D. | University of Bologna | `stefano.diciotti@unibo.it` | https://www.nature.com/articles/s41597-023-02421-7 | [19] |
| Prof. Stephen Bates, Ph.D. | Massachusetts Institute of Technology (MIT) | `s_bates@mit.edu` | https://www.eecs.mit.edu/people/stephen-bates/ | [24] |
