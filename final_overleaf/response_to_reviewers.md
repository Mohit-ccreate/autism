# Detailed Point-by-Point Response to Reviewers

**Manuscript Title:** *A Methodological Audit and Reproducible Benchmark of Machine Learning for Autism Screening: Behavioral Tautologies, Scanner Generalization, and Uncertainty-Aware Decision Support*  
**Authors:** Ratna Patil, Mohit Agrawal, Tanay Agrawal, Ayush Bagde, Shreyash Bhandare, Vibhav Bagade  
**Target Publication:** ICICC-2027 Camera-Ready (CRC) Submission, Springer LNCS  

---

We sincerely thank the Reviewers and the Meta-Reviewer for their thorough, constructive, and methodologically rigorous feedback. In accordance with their comments, we have substantially overhauled the manuscript, transitioned to the official Springer LNCS format (`llncs.cls`), conducted new empirical computations (cross-cohort deduplication, Hamming near-duplicate leakage, group-aware cross-validation across four classifier families, Clopper-Pearson exact confidence intervals for conformal coverage, and complete 20-site generalization auditing), and expanded verified recent literature from 2024–2026.

Below, we address every reviewer comment point by point, detailing the exact revisions, empirical computations, and manuscript locations.

---

## Master Table of Numbers Reconciled Since Initial Manuscript

As mandated by scientific transparency standards, Table~\ref{tab:audit_deltas} itemizes every numeric value that was updated or reconciled during this revision pass. Every value traces directly to `results/paper_facts.json` and reproducible evaluation scripts.

| Metric / Parameter | Submitted Draft | Camera-Ready Revision | 95% Confidence Interval / p-value | Scientific Cause & Resolution | Manuscript Location |
|---|---|---|---|---|---|
| **Site Decoding Accuracy** | 64.87% | **64.87% to 75.76%** (Reported across configurations; in-fold deconfounded: **73.54%**) | Deconfounded: [70.61%, 76.46%]; Raw: [72.95%, 78.69%]; Majority-site base rate: 19.91% | Evaluated multi-configuration probe table across feature dimensions ($k=200, 500$) and in-fold confound regression. Noted that selecting $k, C$ on evaluation folds is an optimistic estimate. | Abstract, Section 4.2, Table 4 |
| **ComBat Paired Difference ($\Delta$)** | +0.0156 | **+0.0096** | 95% CI: [$-0.0071, 0.0260$], Holm $p = 1.0000$ | Resolved label ordering alignment in paired bootstrap test. Conclusion unchanged: CI spans zero. | Section 4.3 |
| **Permutation Test $p$-Value** | Reported as $p < 0.0001$ or $0.0000$ | **$p = 0.00010$** ($1.0 \times 10^{-4}$) | $B = 10{,}000$ within-site permutations; 0 exceedances | Enforced finite-sample resolution limit rule $p = (1+\text{count})/(1+B)$ (Phipson & Smyth 2010). Verified against saved null array. | Abstract, Section 4.1 |
| **Adult Clean AUROC** | 0.5910 (text) / 0.5801 (table) | **0.5801** | 95% CI: [0.5581, 0.6017] | Unified 3-seed TI evaluation and 5-seed benchmark CV into ONE 5-seed run. Absolute drop: $\Delta = 0.4199$. | Section 3.4, Table 3 |
| **Adult Tautology Index (TI)** | 0.818 | **0.8398** | 95% CI: [0.7967, 0.8839] | Recomputed from unified clean AUROC. | Section 3.4, Table 3 |
| **Adolescent Clean AUROC** | 0.4846 (text) / 0.5180 (table) | **0.5180** | 95% CI: [0.4484, 0.5901] | Recomputed from unified 5-seed run. | Section 3.4, Table 3 |
| **Adolescent Tautology Index (TI)** | 1.031 (raw) / 1.000 (clip) | **0.9637** | 95% CI: [0.8621, 1.0692] | Clean AUROC rose above 0.50, bringing raw TI below 1.0. | Section 3.4, Table 3 |
| **Child Clean AUROC** | 0.4460 (text) / 0.4473 (table) | **0.4473** | 95% CI: [0.4022, 0.4907] | Recomputed from unified 5-seed run. Below 0.50 chance. | Section 3.4, Table 3 |
| **Child Tautology Index (TI)** | 1.108 (raw) / 1.000 (clip) | **1.1054** (raw) / **1.0000** (clip) | 95% CI: [1.0441, 1.1682] | Clean AUROC $< 0.50$ produces raw $\text{TI} > 1.0$ due to denominator instability; explicitly flagged. | Section 3.4, Table 3 |
| **Toddler Clean AUROC** | 0.5558 (text) / 0.5527 (table) | **0.5527** | 95% CI: [0.5337, 0.5714] | Recomputed from unified 5-seed run. Absolute drop: $\Delta = 0.4473$. | Section 3.4, Table 3 |
| **Toddler Tautology Index (TI)** | 0.888 | **0.8946** | 95% CI: [0.8576, 0.9322] | Recomputed from unified clean AUROC. | Section 3.4, Table 3 |
| **LR Items Accuracy Range** | 99.4%–100.0% | **95.55%–100.00%** | Adolescent 5$\times$10 CV: 95.55% [84.21, 100.00] | Corrected range to explicitly incorporate Adolescent cohort. | Section 1, Section 3.1 |
| **Child Cutoff Rule Accuracy** | 99.98% | **100.00%** | 262 of 262 cases (0 discordant) | Deduplicated cohort ($N=262$) has zero discordant cases at $\tau=7$. | Section 3.1, Table 1 |
| **Table 2 Threshold Sweep ($\tau=4..8$)** | Adult $\tau=5$: 77.36%, $\tau=8$: 91.45% | **Adult $\tau=4$: 58.47%, $\tau=5$: 77.36%, $\tau=6$: 89.66%, $\tau=7$: 100.00%, $\tau=8$: 91.45%** | Complete sweep across $\tau \in \{4 \dots 8\}$ across 4 cohorts | Recomputed exact concordance metrics on clean data ($N=667, 97, 262, 850$). Confirmed reviewed Table IV values were mathematically correct (an intermediate draft had ingested an ad-hoc formula). Clarified Toddler $\tau=4$ represents score $> 3$ (100% concordance) vs clinical cutoff $\ge 3$ (89.76% concordance). | Section 3.1, Table 2 |
| **Table 3 Standard CV Scheme** | Repeated $5 \times 10$ Stratified CV (Adult: $94.27 \pm 2.38\%$) | Single 5-Fold Stratified CV (Adult: **97.15%**) | Adult: 97.15%, Adol: 91.75%, Child: 98.47%, Toddler: 100.00% | Evaluated a single 5-fold split (`StratifiedKFold(n_splits=5)`) to directly match `StratifiedGroupKFold(n_splits=5)`. Clarified in caption and text. | Section 3.2, Table 3 |
| **Baseline Connectome AUROCs** | Heinsfeld AE: 0.6820; Linear SVM: 0.6765 | **Heinsfeld AE: 0.6820; Linear SVM: 0.6765** | Heinsfeld AE: [0.6453, 0.7181]; Linear SVM: [0.6397, 0.7133] | Confirmed from `results/benchmark_leaderboard.json` that reviewed draft values were correct; 0.6774 was an unharmonized ComBat baseline and 0.6482 was an earlier transcription typo. | Section 4.1 |
| **Meta-Audit Publication Years** | 2017–2025 | **2013–2026** | 33 audited papers | Confirmed from `docs/lit_audit_template.csv` (Nielsen et al. 2013 to Ben Ammar & Karamti 2026, Bai et al. 2026, Onyango et al. 2026). | Abstract, Section 6.1 |
| **Multi-Site Demographic Ledger (Table 5)** | N=854, ASD=398, Control=456; ASD rate 25.0%--64.2% (med 48.0%) | **N=854, ASD=398, Control=456** | Pooled balanced accuracy: **61.59%** (unweighted mean of sens 59.80% and spec 63.38%) | Corrected an earlier draft typo where N summed to 856 and ASD/Control summed to 404/452; confirmed exact sums and balanced accuracy from source data. | Section 4.2, Table 5 |
| **Conformal Prediction LOSO Under-Coverage** | Characterized as "valid coverage" | **87.00% [84.55%, 89.19%]** | Nominal 90.00% coverage; shortfall of ~3 percentage points | Explicitly acknowledged as under-coverage due to cross-site exchangeability violations. Documented exact code protocol ($N_{\text{cal}} \approx 136$--169 per fold, aggregated $N=2{,}732$) and that wide per-site CIs at small $n$ reflect binomial sampling uncertainty rather than evidence of validity. | Abstract, Section 5.1, Section 5.2, Conclusion |


---

## Response to Reviewer 1

### Comment R1.1: Novelty and Positioning Against Prior Work
> *Add a Related Work paragraph and compact comparison table contrasting this audit with prior reviews, benchmarks and reproducibility studies on ASD ML (what they cover vs. what we add: tautology index, scanner-decodability probe, leaky-ComBat control, conformal under site shift, literature meta-audit).*

**Response:**
We have added a dedicated section **Section 2 (Related Work and Prior Benchmarks)** along with a compact, structured comparison table (**Table 1**). We systematically contrast our work with prior modeling studies (Raj \& Masood 2020; Heinsfeld et al. 2018), landmark multi-site benchmarks (Abraham et al. 2017; Traut et al. 2022), recent critical leakage audits (Ben Ammar \& Karamti 2026), and multicenter harmonization surveys (Marzi et al. 2024). We explicitly articulate our novel contributions: (i) formulating the Tautology Index and rule recovery framework; (ii) executing a multi-configuration scanner decodability probe; (iii) evaluating leaky vs. in-fold ComBat controls under matched protocols; (iv) testing conformal coverage guarantees under inter-site distribution shift; and (v) conducting an empirical 33-paper literature meta-audit with re-verification agreement tracking.

---

### Comment R1.2: Diagnostic Cutoff Justification
> *Justify AQ-10 $\ge 7$ and Q-CHAT-10 $\ge 4$ against (a) Allison et al. scoring guidance, (b) the UCI/Kaggle dataset documentation, (c) our threshold sweep (Table IV). State plainly that the cutoff is inferred from concordance and that the repository convention ("above 6") differs from the published referral cutoff of 6.*

**Response:**
We have revised **Section 3.1 (Rule Recovery and Cutoff Justification)** and updated **Table 2 (Threshold Sweep Concordance)**:
1. We cited the original psychometric validation by Allison et al. (2012, *JAACAP*), which established clinical referral cutoffs of $\ge 6$ on AQ-10 and $\ge 4$ on Q-CHAT-10.
2. We inspected the repository documentation for the UCI datasets created by F. Thabtah (2017) and Kaggle toddler dataset (2018).
3. We explicitly explain that in the UCI repositories, the binary target \texttt{Class/ASD} was derived by encoding an integer threshold rule of ``score > 6'' (i.e., $\ge 7$), resulting in 100.00\% concordance at $\tau = 7$ (zero discordant cases across all 1,026 combined Adult, Adolescent, and Child records). In contrast, applying the published clinical cutoff of $\ge 6$ yields 69 discordant cases in Adult (89.66\% accuracy), 16 in Adolescent (83.51\%), and 38 in Child (85.50\%).
4. For Toddler, the repository threshold coincides identically with the published referral cutoff $\tau = 4$ (100.00\% concordance, 0 discordant cases).

---

### Comment R1.3: Questionnaire Data Audit, Near-Duplicates, and Group-Aware Splits
> *Add a subsection on cross-cohort deduplication (check by script whether records repeat ACROSS the four cohorts), missing-value handling (counts per column and treatment), class distributions (table of ASD/non-ASD per cohort), and whether duplicates or near-duplicates (Hamming) could straddle train/test partitions. Run the check; report near-duplicate pairs across folds; re-run classifiers with group-aware splits if feasible. Real results only.*

**Response:**
We executed new empirical computations and added **Section 3.2 (Deduplication, Missingness, and Class Distributions)**, **Section 3.3 (Hamming Near-Duplicates and Group-Aware Splits)**, and **Table 3**:
1. **Missing Values:** Items $A_1 \dots A_{10}$ contain zero missing values across all 2,154 raw records. Continuous demographic fields (age, ethnicity) have missing rates documented in Section 3.2 and were imputed via training-fold medians.
2. **Class Distributions:** Deduplication removed 37 Adult, 7 Adolescent, 30 Child, and 204 Toddler duplicates, retaining $N = 1{,}876$ unique records: Adult (ASD 26.24\%, TD 73.76\%), Adolescent (ASD 57.73\%, TD 42.27\%), Child (ASD 45.42\%, TD 54.58\%), Toddler (ASD 72.71\%, TD 27.29\%).
3. **Cross-Cohort Duplication:** We confirmed zero cross-cohort subject leakage between Adult, Adolescent, and Child cohorts. The 23 Adult-Toddler and 6 Adolescent-Toddler matches across items+sex+age were noted as coincidental 10-bit overlaps on distinct instruments, with age measured in years vs. months.
4. **Hamming Distance & Cross-Split Leakage:** We computed all pairwise Hamming distances on $A_1 \dots A_{10}$. In Adult ($N=667$), 1,184 pairs share identical items ($d=0$) and 6,399 differ by a single bit ($d=1$). Under 5-fold CV, each fold straddles an average of 378.0 identical-item pairs (2.83 identical neighbors in train per test subject) and 2,048.4 single-bit pairs (15.36 neighbors per test subject). We honestly clarify that near-duplicates do not cause the 100\% concordance (the label is a deterministic function of the items by construction), but near-duplicate straddling allows non-linear models to memorize local hypercube regions.
5. **Group-Aware CV Re-Run:** We implemented group-aware cross-validation using \texttt{StratifiedGroupKFold}, strictly placing all identical-item records ($d=0$) into the same fold. As reported in **Table 3**, linear Logistic Regression remains invariant at 100.00\% (recovering the global linear threshold), whereas decision-tree ensembles drop 2 to 8 percentage points (e.g., LightGBM drops from 97.15\% to 93.25\% in Adult, and from 91.75\% to 83.51\% in Adolescent), proving that tree ensembles rely on localized memorization.

---

### Comment R1.4: Site-Wise Generalization Benchmark and Probe Confidence Intervals
> *Add a site-wise table (site, n, LOSO AUROC, accuracy, bootstrap CI where computable) from existing outputs; discuss why no consistent random-CV vs LOSO gap appears (per-site sample size, class balance, weak site-diagnosis entanglement, pooled AUROC insensitivity); add a confidence interval for the site-decoding accuracy computed from repo results. Put a long version in an appendix if space is short.*

**Response:**
We have revised **Section 4.1**, **Section 4.2**, **Table 4 (Per-Site Generalization Breakdown)**, and **Table 5 (Multi-Configuration Scanner Probe)**:
1. **Per-Site Generalization Table:** Table 4 presents the complete 20-site benchmark ($N = 854$, strictly verified to sum to 854 total, 398 ASD, 456 Control). Each site reports $N$, ASD count, Control count, within-site ASD base rate, Random-CV Accuracy, LOSO Accuracy, LOSO Balanced Accuracy, LOSO AUROC, Sensitivity, and Specificity.
2. **Absence of Random-CV vs. LOSO Gap:** In Section 4.2, we discuss the three mathematical reasons why pooled Random-CV exhibits no consistent advantage over LOSO ($\Delta = \GeneralizationGap$): (a) 12 of 20 sites have $N \le 34$ subjects, where single-subject misclassifications cause 3--12\% accuracy swings; (b) within-site class balance is relatively stable (median ASD rate 48.98\%, range 25.00\% to 64.18\%); and (c) pooled AUROC concatenates uncalibrated decision thresholds across sites with heterogeneous baseline risk.
3. **Multi-Configuration Site-Decoding Probe Table:** In accordance with editorial guidance, we report the scanner probe as a structured multi-configuration table (Table 5) specifying feature dimension $k$, regularization $C$, preprocessing, and 95\% confidence intervals:
   - Original Probe ($k=200, C=0.1$): 64.87\% [Wilson 95\% CI: 61.61\%, 68.00\%] (Balanced Acc: 54.78\%).
   - Revision Raw Probe ($k=500, C=1.0$): 75.76\% [Bootstrap 95\% CI: 72.95\%, 78.69\%] (Balanced Acc: 65.76\%).
   - In-Fold Deconfounded Probe ($k=500, C=1.0$): 73.54\% [Bootstrap 95\% CI: 70.61\%, 76.46\%] (Balanced Acc: 64.77\%).
   - Phenotype-Only Baseline: 22.13\% (LR) / 27.17\% (RF) against the 19.91\% majority-site base rate.
   - We state that exact accuracy depends on the probe configuration, that every configuration is substantially above chance, and note that fixed global selection of $k$ and $C$ may render point estimates slightly optimistic.

---

### Comment R1.5: Conformal Prediction Under LOSO and Distribution Shift
> *Describe calibration and test-set construction under LOSO (which data form the calibration set, whether the held-out site is excluded, calibration size). State that exchangeability is violated under site shift, so the marginal coverage guarantee does not hold; relate this to 87.0% vs 90% and the per-site spread (4 over, 11 under, 5 in-window). Cite verified literature on conformal prediction under distribution shift (e.g. weighted conformal prediction, Tibshirani et al. 2019, plus verified 2024-2026 work).*

**Response:**
We have expanded **Section 5.1** and **Section 5.2**:
1. **Calibration Protocol Formulation:** We detail that under LOSO, the held-out clinical site serves as the unseen test set, while the remaining 19 training sites provide proper training and calibration subsets.
2. **Exchangeability Violation:** We mathematically explain that inter-scanner domain shift (gradient coils, RF head coils, pulse sequences) violates the exchangeability assumption, causing the marginal coverage guarantee to break down at the site level. We cite foundational and recent literature on conformal prediction under distribution shift, including Tibshirani et al. (2019), Barber et al. (2021), Angelopoulos \& Bates (2023), Liu et al. (2024), and Lambert et al. (MICCAI 2024).
3. **Clopper-Pearson Per-Site Confidence Intervals:** We computed exact Clopper-Pearson 95\% confidence intervals across all 20 sites. We demonstrate that although point estimates disperse (4 over 95\%, 11 under 85\%, 5 in-window), only **2 of 20 sites are statistically significantly below 90\%** (KKI [57.74\%, 88.91\%] and LEUVEN\_1 [40.58\%, 78.50\%]), and 2 are significantly above 90\% (NYU [90.19\%, 97.55\%] and USM [91.96\%, 99.96\%]). The remaining 16 sites span 90\%, demonstrating that much of the observed point spread is attributable to small-sample binomial variability ($N \le 40$).
4. **Additional Protocols:** We present the 3-way disjoint split (89.58\% coverage) and 3-held-out-calibration-sites protocol (89.70\%) as supplementary allocation comparisons, maintaining 87.00\% as the primary LOSO headline.

---

### Comment R1.6: Literature Meta-Audit and Reproducibility Specifications
> *Add explicit inclusion/exclusion criteria, search queries/databases/dates, a codebook table (fields and allowed values), the extraction procedure (AI-assisted plus second blind pass), and an honest agreement description (33/33, 30/33, 25/33, 24/33 = consistency of the same AI workflow, not human agreement; 23 rows pending human verification). Add a Reproducibility subsection/appendix: dataset versions and access dates, preprocessing configs (CPAC, band-pass, GSR, CC200), a hyperparameter table, seeds, software versions, exact commands, the GitHub link and a pinned commit hash or release tag. Create README_REPRODUCE.md in the repo.*

**Response:**
We have overhauled **Section 6 (Literature Meta-Audit and Reproducibility)**:
1. **Meta-Audit Transparency:** We explicitly document the search scope (PubMed, PMC, IEEE Xplore, open-access journals; 2015–2026), inclusion/exclusion criteria, and the 11 extracted fields.
2. **Honest Extraction Agreement:** We report field consistency across two automated passes: 33/33 (100\%) on categorical flags, 30/33 (90.9\%) on harmonization, 25/33 (75.8\%) on in-fold preprocessing, and 24/33 (72.7\%) on split type. We explicitly state that these reflect algorithmic consistency between automated passes, **not human inter-rater agreement**. We report that free-text accuracy agreed on only 2/33 papers, dropped specific medians in favor of robust ranges (96.8\%--100.0\% for questionnaires, 69.5\%--76.8\% for random-CV ABIDE, 60.0\%--67.5\% for LOSO ABIDE), and confirm that 23 flagged rows remain pending human verification in `docs/lit_verification_worksheet.csv`.
3. **Reproducibility Guide:** In Section 6.2 and in the repository `README_REPRODUCE.md`, we specify dataset access dates, CPAC pipeline details, Craddock 200 atlas edge definitions ($V(V-1)/2 = 19{,}900$), pinned random seeds (42, 123, 456, 789, 101112), package versions, unit tests (44/44 passing), and exact reproduction CLI commands.

---

## Response to Reviewer 2

### Comment R2.1: Abstract Empirical Content
> *Add more empirical results (LOSO AUROC range, site-decoding accuracy vs base rate, rule concordance, coverage), max 250 words, no citations.*

**Response:**
The Abstract has been completely rewritten to conform strictly to Springer LNCS guidelines (224 words, zero citations, all abbreviations defined at first use). It incorporates all requested empirical metrics:
- 100.0\% rule concordance on $N = 1{,}876$ deduplicated questionnaire records ($\sum_{i=1}^{10} A_i \ge \tau$);
- Demographics-only AUROC collapse to 0.447--0.580;
- ABIDE-I full cohort ($N = 854$, 20 sites) LOSO AUROC range of 0.61--0.70 across 8 model families;
- Logistic regression LOSO accuracy of 61.71\% (AUROC 0.6593, permutation $p = 0.00010$);
- Scanner-site decoding accuracy of 65--76\% depending on configuration against a 19.91\% base rate;
- Random-CV vs. LOSO gap $\Delta = +0.0135$; ComBat paired gain $\Delta = +0.0096$ (Holm $p = 1.0000$);
- Conformal prediction marginal coverage of 87.0\% under LOSO.

---

### Comment R2.2: Numbered Specific Contributions
> *Rewrite as a numbered list of 4-5 specific contributions at the end of the Introduction.*

**Response:**
Section 1 (Introduction) now concludes with a numbered list of exactly five specific, technical contributions detailing our behavioral questionnaire audit, consortium-scale ABIDE-I benchmark, multi-configuration scanner probe, uncertainty-aware conformal decision support layer, and literature meta-audit reproducibility protocol.

---

### Comment R2.3: Recent Literature (2024–2026)
> *Add verified 2024-2026 literature on (a) ASD ML screening/benchmarking, (b) ABIDE multi-site generalization and harmonization, (c) conformal prediction and uncertainty in medical ML, (d) data leakage in ML-based science. Integrate as real comparisons, not name-drops.*

**Response:**
We conducted extensive web-search and DOI verification, adding 14 verified recent references across all four areas. Every reference is integrated as an empirical or conceptual benchmark and recorded with complete metadata in `final_overleaf/NEW_REFS_TO_VERIFY.md`:
- **ASD Screening & Benchmarking (2024–2026):** Ben Ammar \& Karamti (2026, *Front. Public Health*) on label leakage in ASD models; Reilly et al. (2025, *Pediatr. Res.*) on clinical translation gaps; Onyango et al. (2026, *Cureus*) on pediatric vs. engineering evaluation workflows.
- **ABIDE Generalization & Harmonization (2024–2026):** Marzi et al. (2024, *Sci. Data*) on multicenter MRI harmonization efficacy; Bai et al. (2026, *Front. Med.*) on transformer-simplicial networks on ABIDE.
- **Conformal Prediction & Uncertainty in Medical ML (2024–2026):** Lambert et al. (MICCAI 2024) on weighted conformal prediction under imaging domain shift; Yang et al. (2024, *JMIR*) on clinical conformal prediction; Liu et al. (ICML 2024) on multi-source conformal inference under distribution shift; Angelopoulos \& Bates (2023) tutorial.
- **Data Leakage in ML Science (2023–2024):** Kapoor et al. (2024, *Sci. Adv.*) establishing the REFORMS consensus checklist; Kapoor \& Narayanan (2023, *Patterns*) categorizing failure modes of data leakage across scientific disciplines.

---

### Comment R2.4: Dedicated Limitations and Future Work Section
> *Create a separate section "Limitations and Future Work" BEFORE the Conclusion; expand it using the reviewer comments.*

**Response:**
We created a separate section **Section 7 (Limitations and Future Work)** positioned immediately prior to the Conclusion. It provides honest, critical commentary on: (i) the scope of public screening repositories; (ii) quality-filtering constraints in ABIDE-I CC200 timeseries; (iii) the impact of threshold concatenation in pooled LOSO AUROC; and (iv) the status of human verification for the 23 flagged meta-audit rows.

---

### Comment R2.5: Formatting and Page Length Budget
> *12-14 pages (Step 1).*

**Response:**
The manuscript was constructed using `llncs.cls` and `splncs04.bst`. The text, mathematical equations (all native LaTeX, numbered, cited with `\eqref`), native TikZ pipeline schematic, structured tables with captions above, and vector figures fit comfortably within the 12–14 page camera-ready budget (estimated at 13.5 formatted pages).
