# Supplementary Material Cut Under the 8-Page Limit (NOT SUBMITTED)

Per IAES *International Journal of Artificial Intelligence* (IJ-AI) formatting rules, **Title through REFERENCES + Mandatory Statements must fit within 8 pages**. To satisfy the 8-page ceiling without altering fonts, margins, or core experimental tables/figures, the secondary material below was removed from `ijai_manuscript.docx` and archived here for author records or an optional online appendix.

---

## 1. Removed Literature Meta-Audit Table (33 Studies)

- **Origin:** Derived from `docs/lit_audit_template.csv` (33 rows across 2013–2026) and summarized in `ijai_overleaf/main.tex` Table 3 (`tab:lit_taxonomy`).
- **Verification Gap:** In `docs/lit_audit_template.csv`, **23 of 33 rows** carried `needs_human_check = Y` (with `AUTHOR_CHECKLIST.md` noting **18/33** remaining unconfirmed against full texts). Removing the unverified scored table prevents overstating full-text confirmation; Section 3.4 of the submitted manuscript states that an exploratory taxonomy is archived in the project repository rather than scored in the paper.
- **Included Scope (for reference if completed later):**
  - Behavioral Screening (AQ-10 / Q-CHAT-10; 17 rows in CSV, lines 2–18)
  - Multi-Site rs-fMRI (ABIDE; 16 rows in CSV, lines 19–34)

---

## 2. Removed Standalone Subgroup Fairness Table (`generalization_and_fairness.json`)

While the core Adult sex-conditional parity and ABIDE-I site-volume summary are retained concisely in Section 3.3 prose (`11.21 -> 0.88` percentage points on Adult; `0.703 vs. 0.610` AUROC on large vs. smaller ABIDE sites), the full subgroup breakdown was moved out of tables:

### Table S1. Subgroup Conformal Coverage Under Standard vs. Group-Conditional Calibration (`α = 0.10`, nominal 90%)

| Dataset | Subgroup | $n$ | Std Coverage (%) | Std Defer Rate (%) | Group-Cond. Coverage (%) | Group-Cond. Defer Rate (%) |
|---|---|---:|---:|---:|---:|---:|
| Adult (`N=667`) | Female | 320 | 95.94 | 86.25 | 92.81 | 73.13 |
| Adult (`N=667`) | Male | 347 | 84.73 | 27.09 | 91.93 | 55.04 |
| Child (`N=262`) | Female | 80 | 82.50 | 67.50 | 82.50 | 67.50 |
| Child (`N=262`) | Male | 182 | 93.96 | 86.81 | 95.05 | 90.11 |
| Toddler (`N=850`) | Female | 258 | 94.57 | 83.33 | 91.09 | 75.97 |
| Toddler (`N=850`) | Male | 592 | 91.55 | 61.32 | 92.57 | 65.71 |
| ABIDE LOSO (`N=854`) | Female | 140 | 88.57 | 59.29 | 88.57 | 56.43 |
| ABIDE LOSO (`N=854`) | Male | 714 | 87.96 | 64.29 | 88.80 | 65.55 |

### Table S2. ABIDE-I LOSO Site-Volume Stratification (`generalization_and_fairness.json`)

| Site Volume Stratum | $N$ | ASD Prev. (%) | AUROC | Acc. (%) | Sens. (%) | Spec. (%) | ECE (10-bin) |
|---|---:|---:|---:|---:|---:|---:|---:|
| Larger Sites ($n \ge 50$) | 385 | 48.83 | 0.7025 | 64.68 | 64.36 | 64.97 | 0.1764 |
| Smaller Sites ($n < 50$) | 469 | 44.78 | 0.6102 | 59.06 | 55.24 | 62.16 | 0.2541 |

*Note:* ABIDE-I phenotypic metadata (`abide_full_phenotypic.csv`) lacks an Ethnicity/Race field, as noted in Section 3.4 and `generalization_and_fairness.json`.

---

## 3. Cut Figures & Redundant Visual Panels

1. **Cross-Age AQ-10 Transfer Matrix Heatmap** (from `cross_cohort_generalization.csv`): Quantitative endpoints (`0.499–0.581` demographic AUROC, `0.409` Child→Adult without age, `0.999–1.000` item-rule transfer) are reported directly in Section 3.1 prose.
2. **Standalone Decision Curve Analysis (DCA) Curves Plot** (legacy Fig. 5 in `ijai_overleaf`): Replaced cleanly by **Table 6** in the manuscript, retaining exact Youden PPV/NPV, maximum DCA net-benefit gain (`+0.0057` RF, `+0.0007` L2-LR, `0.0000` Adult/Toddler at 2% prevalence), and useful threshold probability $p_t$ ranges.
3. **Standalone Calibration Reliability Curves (`fig4_calibration`)**: Replaced concisely by numerical 15-bin ECE and Platt-calibrated ECE columns in **Table 5** plus summary values (`0.2142 -> 0.0550`, Temperature Scaling `0.0906`, Isotonic `0.0777`).

---

## 4. Compressed Methodological & Legacy Comparison Content

- The Springer-style binary related-work feature matrix (`final_overleaf/main.tex` Table 1) was integrated cleanly into the concise 4-paragraph Section 1 Introduction.
- Detailed equations for ComBat empirical Bayes location-scale regression, Fisher $r$-to-$z$ transformation, and step-by-step minimal battery $k \in \{0, 3, 4, 5, 6, 8, 10\}$ rows (`minimal_battery_ablation.csv`) are summarized in Figure 1(a) and Section 2.1–2.2 prose.
