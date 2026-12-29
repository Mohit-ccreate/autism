# Change Log & Reconciliation Ledger (`change_log.md`)

This log records every numeric reconciliation, wording calibration, figure redesign, structural edit, and reference fix applied when producing the IJ-AI submission (`submission_ijai/ijai_manuscript.docx`) from `ijai.docx`, `final_overleaf.zip`, and `ijai_overleaf/main.tex` (12-page PDF baseline).

---

## 1. Numeric Reconciliations (Rule G)

| Item | Legacy / Working Draft Value | Reconciled Submission Value | Exact Ground-Truth Source & Root Cause |
|---|---|---|---|
| **RF LOSO Accuracy** | `63.82%` (`final_overleaf/main.tex`) | **`65.11%`** | `results/benchmark_leaderboard.json`: ABIDE RF LOSO (`N=854`, 20 sites) accuracy is `0.651054` (`65.11%`). Legacy value came from an earlier threshold run (`63.82%`). |
| **LightGBM LOSO CI & Acc.** | `[0.6635, 0.7337]`, `63.93%` (`final_overleaf/main.tex`) | **`[0.6654, 0.7353]`**, **`64.29%`** | `results/benchmark_leaderboard.json`: LightGBM LOSO AUROC `0.6992`, 95% bootstrap CI `[0.66538, 0.73533]`, accuracy `0.642857` (`64.29%`). |
| **ABIDE Calibration Pool Sum `n_cal`** | `2,732` (`AUTHOR_CHECKLIST.md` / legacy prose) | **`3,238`** (`136–169` per fold) | `results/uncertainty_main.json` (`n_cal: 3238`) and `mondrian_and_calibration.json` (`per_fold_n_cal_min: 136`, `max: 169`, `sum: 3238`). |
| **Linear SVM Leakage Gap** | `+0.0123` (legacy Fig. 3 annotation) | **`+0.0124`** (`+0.012367`) | `results/benchmark_leaderboard.json`: `random_cv_auroc (0.688842) - loso_auroc (0.676474) = +0.012367`, rounding to `+0.0124`. Recomputed cleanly on Fig. 2. |
| **Mondrian Coverage Disparity** | `"<= 2.5%"` (`ijai_overleaf/main.tex` prose) | **`<= 2.51%`** | `conformal_comparison_table.csv`: Child Mondrian Class 0 (`91.61%`) vs. Class 1 (`94.12%`) yields `2.51%` disparity (Adult `0.81%`, Toddler `2.16%`, ABIDE `0.37%`). |
| **Abstract Screening Accuracy Range** | `"accuracy above 98%"` (12-page draft) | **`"accuracy of 91.13% to 99.78%"`** | Reconciled directly to Table 2 (`leakage_ablation_tabular_5seed.csv`): Adolescent L2-LR C2 = `91.13%`, Toddler L2-LR C1 = `99.78%` (and clarified single-seed C1 RF/LightGBM reached `100.00%` in Table 2 footnote & Sec. 3.1). |
| **Table 2 Caption & Footnote Model** | Mixed L2-LR & single-seed `100.00%` RF claims | Explicit **L2-LR 5-seed mean** table + RF/LightGBM footnote | Prevents reader confusion between Table 2's 5-seed L2-LR rows (`97.78%–99.78%`) and `leakage_ablation_tabular_5seed.csv` single-seed C1 RF/LightGBM (`100.00%`). |
| **Abstract Neuroimaging Mondrian Coverage** | Grouped generically as `"minority coverage > 90.8%"` | Explicitly separated: behavioral **`above 90.8%`** vs. neuroimaging **`88.44% to 88.82%`** | `conformal_comparison_table.csv`: ABIDE-I Mondrian class coverage is `88.82%` (Class 0) and `88.44%` (Class 1), whereas Adult/Toddler/Child exceed `90.8%` (`90.86%`, `90.94%`, `91.61%`). |

---

## 2. Claim & Wording Calibrations (Rules D, H)

- **Verbs Calibrated:** Replaced strong causal/guarantee claims (`"proves"`, `"guarantees validity"`, `"conformal coverage holds"`) with scientifically hedged wording (`"indicates"`, `"is consistent with"`, `"reduces"`, `"exposes under-coverage"`).
- **ABIDE-I Conformal Under-Coverage:** Explicitly framed `87.00%` (shared cal) and `88.06%–88.64%` (disjoint/Mondrian) at nominal `90%` as **~2–3 percentage point under-coverage** consistent with inter-site exchangeability violation (`tibshirani2019`, `barber2023`); noted per-site Clopper–Pearson CIs reflect low small-sample power (`n = 8–170`), not site-conditional validity.
- **ComBat Neutral Result Scope:** Stated clearly that in-fold ComBat shows no statistically significant gain over unharmonized in-fold L2-LR (`Δ = +0.0096`, 95% CI `[-0.0071, +0.0260]`, Holm `p = 1.0000`, CI spanning zero at `N = 854`), avoiding any claim of universal null effect.
- **Behavioral Label Epistemology:** Clarified across Abstract, Method, and Limitations that Kaggle/UCI labels are repository-derived web-screening flags (`∑A1..A10 >= 7` or `>= 4`), not ADOS/ADI-R clinical diagnoses, and noted NICE CG142 (`>= 6`) cutoff divergence.
- **Bayes Prevalence Projection Basis:** Explicitly clarified that `10%` clinic and `2%` community PPV/NPV and DCA metrics in Table 6 are Bayes prior-odds projections applied to benchmark sensitivity/specificity rather than empirical community sampling.
- **Linear Model Non-Invariance:** Explicitly stated that duplicate-grouped CV (`d = 0`) drops Adolescent L2-LR (`97.94% -> 91.75%`), refuting earlier assertions that linear models remain invariant.

---

## 3. Formatting, Template Margins, Visuals & Page-Budget Reductions (Rules A, B, C, D, F, I, M)

- **Template Margins Discrepancy (`ijai.docx` prose vs. XML `sectPr`):**
  - *Observation:* The template instructional prose mentions `2.5 cm left/top and 2 cm right/bottom`, whereas the actual Word `sectPr` XML of `ijai.docx` defines A4 (`11907 × 16840` dxa) with `top=1418`, `right=1418`, `bottom=1418` (`2.50 cm`) and `left=1701` (`3.00 cm`) dxa.
  - *Resolution:* Preserved `ijai.docx`'s exact `sectPr`, headers, footers, Article Info box, CRediT table, and Biographies table verbatim (`never shrink margins or fonts`).
- **8-Page Budget Cuts (Rule I — archived in `submission_ijai/supplementary_not_submitted.md`):**
  - Removed unverified 33-study meta-audit table (`docs/lit_audit_template.csv` had `23/33` `needs_human_check=Y`; `18/33` noted in `AUTHOR_CHECKLIST.md`).
  - Moved full subgroup conformal fairness table (8 sex subgroups + 2 site-size strata) and 3 redundant figures (cross-age heatmap, standalone calibration reliability curves, standalone DCA curves) to `supplementary_not_submitted.md`.
  - Retained four high-value monochrome-safe 300-DPI figures (`Figs. 1–4`, hatched bars, distinct markers, top/bottom non-overlapping legends) and seven unsplit tables (`Tables 1–7`).
- **Acronym, Symbol & Typography Fixes (Rules E, M):**
  - Removed all acronyms and citations from the **Abstract** (`194` words, past tense); removed overlapping words and acronyms from **Title** (10 words) and **Keywords** (6 terms, zero word overlap with Title).
  - Expanded body acronyms at first mention (`UCI`, `ADOS`, `ADI-R`, `CC200`, `CPAC`, `NaN`, `FIQ`, `DSM-IV`, `L2-LR`, `SVM`, `MLP`, `ANOVA`, `OLS`, `NB`, `TP`, `FP`, `CI`, `NYU`, `PPV`, `NPV`, `ML`, `CRediT`).
  - Converted all raw subscript/superscript tokens (`n_cal`, `p_Holm`, `p_t`, `π_tgt`, `π_obs`, `q_0`, `q_1`, `10^-7`) to native Word subscript/superscript runs, and Equations `(1)`–`(2)` to native Word OMML (`Cambria Math`).
  - Enforced strict sequential mentions (`Fig. 1 -> 2 -> 3 -> 4`, `Table 1 -> 2 -> 3 -> 4 -> 5 -> 6 -> 7`, IEEE `[3], [4]` and `[7]–[9]`).
  - Upgraded References from `38` (`~39%` journals) to **`42` strictly verified entries (`25/42 = 59.5%` 2019–2026; `22/42 = 52.4%` 2019–2026 peer-reviewed journals)**.
