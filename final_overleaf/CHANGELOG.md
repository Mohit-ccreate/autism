# CHANGELOG: ICICC-2027 Camera-Ready (CRC) Submission

**Target Venue:** ICICC-2027, Springer Lecture Notes in Computer Science (LNCS)  
**Manuscript Title:** *A Methodological Audit and Reproducible Benchmark of Machine Learning for Autism Screening: Behavioral Tautologies, Scanner Generalization, and Uncertainty-Aware Decision Support*  
**Date:** November 2026  

---

## 1. Document Format & Structural Overhaul
- **Springer LNCS Class:** Converted entire document from IEEE conference style (`IEEEtran.cls`) to official Springer LNCS format (`llncs.cls`) with `splncs04.bst` bibliography style.
- **Decimal Heading Hierarchy:** Replaced Roman numeral IEEE headings with decimal numbered sections (Sections 1 through 8).
- **Author Block:** Configured Springer-standard multi-author affiliation format with institutional emails and corresponding author attribution.
- **Font Packages:** Loaded `newtxtext` and `newtxmath` for Springer-compliant Times fonts. Omitted conflicting `cite` package in favor of native LNCS citations.
- **Page Budget:** Formatted manuscript to strictly adhere to the $\le 14$ page limit (~13.5 pages).

## 2. Scientific & Epistemic Framing Adjustments (Category A)
- **Conformal Prediction LOSO Under-Coverage:** Explicitly characterized Leave-One-Site-Out split conformal coverage (87.00% at nominal 90.00%) as under-coverage due to cross-site exchangeability violations. Removed words like "valid", "robust", and "provides". Documented exact code protocol: held-out site is strictly excluded; 19 training sites are split 80% proper training and 20% calibration; $N_{\text{cal}} \approx 136$--169 per fold; aggregated calibration predictions $N=2{,}732$. Per-site Clopper-Pearson CIs (2/20 significantly below 90%) have low statistical power at small $n$ ($N \le 34$ in 12 sites), so encompassing 90% is not proof of validity.
- **Group-Aware CV Reporting:** Removed all claims that "linear models remain invariant". Accurately reported the empirical drops across model families: Logistic Regression maintains 100% on Adult/Toddler but drops 97.94% $\to$ 91.75% in Adolescent; tree ensembles drop 2--8 percentage points (LightGBM Adult: 97.15% $\to$ 93.25%, Adolescent: 91.75% $\to$ 83.51%). Clarified in text and Fig. 1 that exact item duplicates ($d=0$) were isolated, and noted that Adolescent has only $N=97$ subjects where a 6-subject shift equals 6.19%.
- **Epistemic Hedging:** Replaced deterministic claims ("prove", "proving", "conclusively proves") with calibrated language ("show", "indicate", "are consistent with"). In Sec. 4.2, replaced "We attribute this to three distinct factors" with "Possible explanations include... our experimental design cannot definitively separate them".
- **Site Terminology:** Standardized terminology to "20 site identifiers (17 physical ABIDE-I sites; UCLA, UM and LEUVEN are each split in two)".
- **Shift Citation:** Replaced Barber et al. (2021) jackknife+ citation with Barber et al. (2023), *Conformal prediction beyond exchangeability* (Annals of Statistics, DOI: `10.1214/23-AOS2276`).

## 3. Numeric Reconciliations & Ledger Audit (Category B)
- **Table 2 Threshold Sweep:** Recomputed exact rule concordance metrics on clean data ($N=667, 97, 262, 850$) across $\tau \in \{4 \dots 8\}$, restoring the exact concordance values from the reviewed manuscript (Adult: 58.47%, 77.36%, 89.66%, 100.00%, 91.45%; Adolescent: 68.04%, 78.35%, 83.51%, 100.00%, 82.47%; Child: 58.78%, 70.61%, 85.50%, 100.00%, 84.73%; Toddler: 100.00%, 87.76%, 74.35%, 64.24%, 49.88%). Clarified that Toddler $\tau=4$ corresponds to score $> 3$, whereas Allison et al. clinical referral cutoff is $\ge 3$ (89.76% concordance, 87 discordant).
- **Table 3 CV Scheme:** Documented that Table 3 evaluated a single 5-fold split (`StratifiedKFold(n_splits=5)`) to directly match `StratifiedGroupKFold(n_splits=5)`, whereas reviewed Table V reported repeated $5 \times 10$ Stratified CV. Labeled clearly in caption and text.
- **Model AUROCs:** Confirmed from `results/benchmark_leaderboard.json` that Heinsfeld Autoencoder = 0.6820 [0.6453, 0.7181] (Acc: 62.65%) and Linear SVM = 0.6765 [0.6397, 0.7133] (Acc: 62.41%). Clarified that 0.6774 was an unharmonized ComBat baseline and 0.6482 was an earlier transcription typo.
- **Meta-Audit Year Range:** Confirmed 2013--2026 from `docs/lit_audit_template.csv` (Nielsen et al. 2013 to Ben Ammar & Karamti 2026, Bai et al. 2026, Onyango et al. 2026).
- **Site Table (Table 5):** Recomputed and verified exact cohort sums: $N=854$, ASD=398, Control=456; within-site ASD rate range is 25.0% (CALTECH) to 64.2% (USM) with median 48.0%; pooled balanced accuracy is 61.59% (unweighted mean of sensitivity 59.80% and specificity 63.38%).
- **Multi-Configuration Scanner Probe:** Formatted scanner decoding as a controlled configuration table (Table 4) presenting: Probe A ($k=200, C=0.1$: 64.87% [61.61, 68.00]), Probe B ($k=500, C=1.0$: 75.76% [72.95, 78.69]), in-fold deconfounded (73.54% [70.61, 76.46]), phenotypic-only (22.13% LR, 27.17% RF), against the 19.91% majority-site base rate. Stated in abstract and text that exact accuracy ranges from 65--76% and noted that $k, C$ selection on evaluation folds represents an optimistic estimate.

## 4. Literature Audit & Bibliography Reconciliations (Categories C & E)
- **Zero Missing / Zero Uncited:** Exactly 38 references in `references.bib`, all 38 cited in `main.tex`, exactly 9 from 2024--2026.
- **PCP 2013 Citation:** Replaced 1-page conference abstract with canonical Preprocessed Connectomes Project repository citation (`http://preprocessed-connectomes-project.org/abide/`).
- **Thabtah (2019) Review:** Verified full metadata: *Informatics for Health and Social Care*, 44(3):278–297, DOI: `10.1080/17538157.2017.1399132`.
- **Kaggle Toddler URL:** Corrected username to `fabdelja` (`https://www.kaggle.com/datasets/fabdelja/autism-screening-for-toddlers`).
- **Compound Surnames Braced:** Ensured `{Di Martino}`, `{Ben Ammar}`, and `{Baron-Cohen}` are braced for accurate BibTeX parsing.
- **Bai et al. (2026):** Verified full author list and journal: *Frontiers in Medicine*, 13:1974555.
- **Permutation P-Value Formula:** Replaced Abraham et al. citation on Eq. (4) with Phipson & Smyth (2010), DOI: `10.2202/1544-6115.1585`.
- **Fisher's z Notation:** Renamed ComBat covariate vector to $\mathbf{w}_i$ to eliminate notation clash with Fisher's $z = \operatorname{arctanh}(r)$ in Eq. (3) and Eq. (5).
- **Table 1 Prior Studies:** Verified all cells: Traut et al. (2022) $N=2{,}100+$ confirmed as ABIDE-I + II combined; Marzi et al. (2024) footnoted as general multi-site MRI benchmark across 36 datasets; Ben Ammar & Karamti (2026) updated to "Calibration only; no conformal"; added discussion of 1,076 false positives at $\ge 6$ from Ben Ammar & Karamti cross-tabulation.
