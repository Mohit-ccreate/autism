# Autism Spectrum Disorder (ASD) Honest Clinical Screening & Brain Connectivity Research Platform

> [!IMPORTANT]
> **CRITICAL CLINICAL & SAFETY DISCLAIMER:**  
> This software is an **academic research and preliminary screening tool**. It **DOES NOT** diagnose Autism Spectrum Disorder (ASD), provide medical advice, or replace an evaluation by a qualified clinician (such as a developmental pediatrician, child psychiatrist, or clinical psychologist using gold-standard instruments like ADOS-2 or ADI-R).  
> The system strictly assesses probabilistic behavioral patterns and neural functional connectivity; it never outputs definitive diagnostic assertions (e.g., asserting or excluding a formal autism diagnosis).

---

## 1. What Is This Project?

This repository contains a **complete, transparent, and reproducible methodological audit and clinical-AI screening benchmark** for Autism Spectrum Disorder (ASD).

Unlike standard machine learning pipelines that report misleading 99%–100% accuracy on questionnaires or inflated cross-site neuroimaging accuracy, this project:
1. **Uncovers target circularity and duplicate inflation** in public UCI and Kaggle autism screening exports (removing 278 duplicate rows across 2,154 raw records, where labels match thresholded item sums $\sum_{i=1}^{10} A_i \ge 7$ or $\ge 4$ in 100.0% of the 1,876 unique profiles).
2. **Evaluates leak-free baselines** including demographics-only controls, top-$k$ minimal item-battery ablations, duplicate-grouped CV ($d=0$), and cross-age AQ-10 transfer.
3. **Implements an honest multi-site neuroimaging benchmark** across the full Autism Brain Imaging Data Exchange (ABIDE-I, $N=854$, 20 site labels across 17 physical centers, CC200 atlas) using **Leave-One-Site-Out (LOSO) Cross-Validation**, 5-seed Random CV, and **label-free fold-internal ComBat harmonization**.
4. **Quantifies statistical significance and scanner confounding** via $B=10{,}000$ within-site label permutations ($p = 0.0001$), Holm-adjusted DeLong and McNemar tests, Friedman multi-site ranking, and 20-class site decodability probes (64.87%–75.76% vs. 19.91% NYU majority-site base rate).
5. **Evaluates fold-isolated probability calibration, Mondrian/group-conditional conformal triage, and Decision Curve Analysis (DCA)** at 10% clinical and 2% community prevalence, plus a preliminary 4-site deep-learning subset ($N=120$) audit for Brain Network Transformers (BNT), ViT, and 2D CNNs.
6. **Delivers a client-side browser PWA (`webapp/`) and Streamlit research platform (`app/`)** with interactive triage simulation, scanner probe diagnostics, calibration curves, and printable consultation summaries.

---

## 2. Non-Negotiable Scientific Rules

1. **Absolute Honesty:** Every reported metric traces directly to logged workspace artifacts (`results/benchmark_leaderboard.json`, `results/site_analysis.json`, `results/uncertainty_main.json`, `results/tautology_audit.json`, `results/paper_facts.json`, `results/ijai_upgrades/*`, and `reports/metrics.json` / `reports/lab_metrics.json`).
2. **Not a Diagnosis:** Language strictly uses screening phrasing (*"your answers show a higher/lower pattern of traits commonly seen in screening; a specialist can tell you more"*).
3. **No Fabricated Data or Features:** Zero synthetic rows. Severity prediction and webcam facial diagnosis are omitted as scientifically invalid on these datasets.
4. **Transparent Negative Findings:** Circular questionnaire accuracy collapse (0.4473–0.5801 AUROC on demographics alone), non-significant ComBat differences ($\Delta = +0.0096$, Holm $p = 1.0000$), ABIDE-I conformal under-coverage under site shift (87.00%–88.64% at 90% nominal), and negligible 2% community DCA net benefit are documented directly.
5. **Verified Sources Only:** All screening instruments (AQ-10, Q-CHAT-10), neuroimaging archives (ABIDE-I / PCP CPAC), and peer-reviewed citations are verified against primary DOI/URL records.
6. **100% Local Privacy:** The browser PWA runs completely client-side with zero external telemetry.
7. **Automated Verification:** Reproducible pipelines and the **44-test `pytest` suite** enforce train/test isolation, schema parity, and statistical consistency.

---

## 3. Real Performance Benchmarks (From `results/*.json` & Final Manuscript)

### Tabular Questionnaire Leakage Ablation (5-Fold CV × 5 Seeds, L2-LR Means)

From `results/tautology_audit.json`, `results/benchmark_leaderboard.json`, and `results/ijai_upgrades/leakage_ablation_tabular_5seed.csv`:

| Cohort ($N_{\text{raw}} \to N_{\text{clean}}$) | Experimental Condition | Eval $N^*$ | AUROC [95% CI] | Acc. (%) | Brier |
|---|---|---|---|---|---|
| **UCI Adult** ($704 \to 667$) | C1: Leaky Score + Global Prep | 1,030 | 1.0000 [1.000, 1.000] | 99.59 | 0.0153 |
| | C2: Items Only ($A_1\dots A_{10}$ + Demo) | 667 | 0.9998 [1.000, 1.000] | 99.10 | 0.0225 |
| | **C3: Leak-Free Demographics Only** | 667 | **0.5801** [0.558, 0.602] | **73.31** | **0.1912** |
| **UCI Adolescent** ($104 \to 97$) | C1: Leaky Score + Global Prep | 126 | 0.9975 [0.995, 0.999] | 97.78 | 0.0491 |
| | C2: Items Only ($A_1\dots A_{10}$ + Demo) | 97 | 0.9894 [0.982, 0.995] | 91.13 | 0.0778 |
| | **C3: Leak-Free Demographics Only** | 97 | **0.5180** [0.465, 0.566] | **53.81** | **0.2482** |
| **UCI Child** ($292 \to 262$) | C1: Leaky Score + Global Prep | 302 | 1.0000 [1.000, 1.000] | 99.60 | 0.0335 |
| | C2: Items Only ($A_1\dots A_{10}$ + Demo) | 262 | 0.9998 [1.000, 1.000] | 99.39 | 0.0449 |
| | **C3: Leak-Free Demographics Only** | 262 | **0.4473** [0.417, 0.478] | **52.67** | **0.2544** |
| **Kaggle Toddler** ($1,054 \to 850$) | C1: Leaky Score + Global Prep | 1,456 | 1.0000 [1.000, 1.000] | 99.78 | 0.0133 |
| | C2: Items Only ($A_1\dots A_{10}$ + Demo) | 850 | 1.0000 [1.000, 1.000] | 99.67 | 0.0224 |
| | **C3: Leak-Free Demographics Only** | 850 | **0.5527** [0.534, 0.572] | **72.68** | **0.1973** |

*\*C1 evaluates un-deduplicated rows with pre-CV global minority oversampling; single-seed C1 Random Forest and LightGBM reach 100.00% across all four cohorts. Interactive PWA demo holdout splits (Adult/Toddler 5-item and unified cross-age baselines) are separately logged in `reports/metrics.json`.*

### Full ABIDE-I Multi-Center Benchmark ($N=854$ across 20 Sites, CC200 Atlas)

From `results/benchmark_leaderboard.json` (`abide_full`), `results/site_analysis.json`, and `results/ijai_upgrades/delong_mcnemar_abide.csv`:

| Model Family | LOSO Acc. | LOSO AUROC [95% CI] | Random-CV Acc. | Random-CV AUROC [95% CI] | Gap (Rand − LOSO) |
|---|---|---|---|---|---|
| **Random Forest** | **65.11%** | **0.7003** [0.6648, 0.7346] | 64.12% | 0.6998 [0.6850, 0.7160] | −0.0005 |
| **LightGBM** | **64.29%** | **0.6992** [0.6654, 0.7353] | 64.82% | 0.7019 [0.6867, 0.7175] | +0.0027 |
| **Extra Trees** | **63.11%** | **0.6867** [0.6495, 0.7217] | 64.40% | 0.6959 [0.6803, 0.7118] | +0.0092 |
| **Heinsfeld Autoencoder** | **62.65%** | **0.6820** [0.6453, 0.7181] | 62.60% | 0.6685 [0.6526, 0.6846] | −0.0135 |
| **Linear SVM** | **63.11%** | **0.6765** [0.6390, 0.7143] | 63.89% | 0.6888 [0.6725, 0.7052] | +0.0124 |
| **Small MLP** | **61.83%** | **0.6671** [0.6289, 0.7026] | 62.55% | 0.6724 [0.6562, 0.6885] | +0.0053 |
| **Logistic Regression (L2, Ref.)** | **61.71%** | **0.6593** [0.6212, 0.6979] | 62.72% | 0.6728 [0.6561, 0.6891] | +0.0135 |
| **Tangent Space Logistic** | **59.72%** | **0.6092** [0.5698, 0.6475] | — | — | LOSO only |

- **Paired Multiplicity Tests vs. L2-LR:** Holm-adjusted DeLong $p = 0.0239$ (Random Forest), $0.0261$ (LightGBM), $0.0261$ (Linear SVM); 20-site Friedman $\chi^2 = 42.37$, $p = 4.42 \times 10^{-7}$.
- **Global Preprocessing Leakage (A1):** Running ComBat + ANOVA + scaling before 5-fold Random CV inflates L2-LR to **0.7378 AUROC** (`[0.7040, 0.7692]`, **67.10% accuracy**).

### Calibration, Conformal Triage & Clinical Utility Summary

From `results/uncertainty_main.json` and `results/ijai_upgrades/` ($\alpha = 0.10$, nominal 90% coverage; ABIDE-I $n_{\text{cal}} = 136\text{--}169$/fold, sum $3,238$):

| Dataset ($N, n_{\text{cal}}$) | Conformal Protocol | Raw ECE | Platt ECE | Marg. Cov. (%) | Class 0 Cov. (%) | Class 1 Cov. (%) | Defer Rate | Dec. Acc. (%) |
|---|---|---|---|---|---|---|---|---|
| **ABIDE LOSO** ($854$, 136–169) | Shared LAC / Disjoint LAC | 0.2142 | 0.0550 | 87.00 / 88.06 | 88.38 (Disj.) | 87.69 (Disj.) | 63.5% | 67.31 |
| | **Mondrian** | 0.2142 | 0.0550 | **88.64** | **88.82** | **88.44** | 63.7% | 68.71 |
| **Adult Demo** ($667$, 106) | Std LAC / **Mondrian** | 0.0621 | 0.0523 | 90.10 / **91.45** | 99.80 / **91.67** | 62.86 / **90.86** | 55.5% / 80.2% | 77.78 / 61.36 |
| **Toddler Demo** ($850$, 136) | Std LAC / **Mondrian** | 0.0331 | 0.0184 | 92.47 / **91.53** | 72.41 / **93.10** | 100.00 / **90.94** | 68.0% / 79.9% | 76.47 / 74.27 |
| **Child Demo** ($262$, 41–42) | Std LAC / **Mondrian** | 0.0691 | 0.1248 | 90.46 / **92.75** | 100.00 / **91.61** | 78.99 / **94.12** | 80.9% / 85.1% | 50.00 / 61.54 |

- **Sex-Conditional Mitigation (Adult Demo):** Narrows Male–Female coverage disparity from 11.21 points (84.73% vs. 95.94%) to 0.88 points (91.93% vs. 92.81%).
- **Bayes Prevalence-Adjusted Clinical Utility (`results/ijai_upgrades/clinical_utility_dca.json`):** At 2% community prevalence, Youden PPV drops to **3.15%** for ABIDE RF (max DCA net-benefit gain $+0.0057$), **2.95%** for ABIDE L2-LR ($+0.0007$), and **3.64%** for Adult Demo ($0.0000$).

### Preliminary 4-Site Subset ($N=120$, Deep Research Lab in `reports/lab_metrics.json`)

| Architecture / Model | Evaluation Protocol | Accuracy [95% CI] | ROC-AUC | Balanced Acc | Scientific & Clinical Findings |
|---|---|---|---|---|---|
| **Logistic Regression (L2) + ComBat** | Leave-One-Site-Out (LOSO) CV | **55.00%** [47.0% – 63.0%] | **0.6098** | **54.67%** | Indistinguishable from chance on $N=120$ (perm $p=0.215$, binom $p=0.315$). |
| **Brain Network Transformer (BNT)** | Leave-One-Site-Out (LOSO) CV | **45.83%** [38.0% – 54.0%] | 0.4883 | 45.86% | Deep attention over 200 ROIs collapses under out-of-site deployment. |
| **Connectivity ViT** | Leave-One-Site-Out (LOSO) CV | 51.67% [43.0% – 60.0%] | 0.4964 | 51.40% | Non-local 14×14 patch attention lacks translation invariance on connectomes. |
| **Small 2D CNN** | Leave-One-Site-Out (LOSO) CV | 51.67% [43.0% – 60.0%] | 0.5612 | 51.80% | Grid convolution violates atlas node permutation invariance. |
| **BNT (Random CV)** | 5-Fold Random Split | 68.33% [59.0% – 77.0%] | 0.7120 | 67.80% | **Scanner Leakage Exploitation:** Memorizes site-specific connectivity signatures. |

### Scientific Safeguards Verification Matrix

From `results/site_analysis.json`, `results/uncertainty_main.json`, and the final manuscript:

| Safeguard Protocol | Target Tested | Verified Result | Reference / Threshold | Status |
|---|---|---|---|---|
| **Full ABIDE Permutation Test** | Within-site label shuffle on $N=854$ ($B=10{,}000$ permutations) | **$p = 0.0001$** ($0/10{,}000$ exceedances) | $p < 0.05$ (Valid non-chance signal) | **PASS** |
| **Harmonization Test (ComBat)** | Paired bootstrap $\Delta$ (Leaky/Transductive vs. In-Fold ComBat) | **$\Delta = +0.0096$** [$−0.0071, 0.0260$] | $p_{\text{raw}} = 0.2620$, **Holm $p = 1.0000$** (Not significant) | **VERIFIED** |
| **Site Hardware Probe** | 20-class scanner decoding (default / tuned / OLS-deconfounded) | **64.87% / 75.76% / 73.54%** | Chance = 19.91% (NYU base rate, $170/854$) | **CONFIRMED** |
| **Conformal Identity Check** | $\text{mean\_set\_size} = 1\cdot s + 2\cdot b + 0\cdot e$ | **Verified ($< 10^{-6}$)** | Must hold algebraically across splits | **PASS** |
| **Head Motion Confound Audit** | Correlation with Mean Framewise Displacement ($N=854$) | **$r = +0.1358$** ($p = 6.87\times 10^{-5}$) | $|r| < 0.15$ | **PASS** |
| **Age Confound Audit** | Correlation with subject age at scan ($N=854$) | **$r = +0.0177$** ($p = 0.6046$) | $|r| < 0.25$ | **PASS** |

---

## 4. Quick Start Guide

### Step 1: Open a Terminal in the Project Directory
```bash
cd <path-to-repo>/autism
```

### Step 2: Activate the Virtual Environment
```powershell
.\venv\Scripts\Activate.ps1
```
*(Windows Command Prompt: `venv\Scripts\activate.bat`; macOS/Linux: `source venv/bin/activate`)*

### Step 3: Run the Complete Pipeline (One Command)
To execute the end-to-end pipeline (ingestion, preprocessing, questionnaire models, ABIDE baseline, research lab, paper draft, and the full 44-test suite):
```bash
python run_all.py
```

### Step 4: Run the Complete Pytest Verification Suite
To run all **44** scientific, clinical, and software integrity tests:
```bash
python -m pytest tests/ -v
```

### Step 5: Launch the Research Demonstration Applications

#### Option A: Streamlit Multi-Page Research Platform
```bash
streamlit run app/Home.py
```
Opens an interactive research workbench at **http://localhost:8501** with Tautology Explorer, Benchmark Leaderboard, Scanner Generalization, Uncertainty Lab, Screening Simulator, Reproducibility, and Audit Checklist modules.

#### Option B: Client-Side Browser PWA (Offline In-Browser Scoring & 3D Brain)
```bash
python -m http.server 8000 --directory webapp
```
Then open **[http://localhost:8000](http://localhost:8000)** in any browser.

---

## 5. Verified Data Lineage & Checksums

| Dataset | File Path | Records (Raw $\to$ Dedup) | Size (Bytes) | SHA-256 Checksum | Source / Citation |
|---|---|---|---|---|---|
| **UCI Adult AQ-10** | `data/uci_adult.csv` | $704 \to 667$ | 56,148 | `657021cddb337358640470cea758b72087bc4519e1234f7bc59c2b0160a0060d` | UCI Repository #426 (Thabtah 2017) |
| **UCI Adolescent AQ-10** | `data/uci_adolescent.csv` | $104 \to 97$ | 8,710 | `4753e2ce2c791c32181ad9413c55b6556828b9578a22d166d0cef7caaf93c89d` | UCI Repository #420 (Thabtah 2017) |
| **UCI Child AQ-10** | `data/uci_child.csv` | $292 \to 262$ | 23,270 | `aff0928863f6c930d4102bda422fb46b4a337356ef431ddfacb3bd07925f2aa2` | UCI Repository #419 (Thabtah 2017) |
| **Toddler Q-CHAT-10** | `data/toddler_qchat10.csv` | $1,054 \to 850$ | 70,146 | `818d604290cdae767f40a1bfcc2ca5634f1ba9ed1c31bfd41aa4b450943d973f` | Kaggle / Thabtah (2018) |
| **ABIDE I CC200 Cache** | `data/abide_cache.npz` | $120$ (4-site subset) | 34,656,831 | `33e743f746e0fe883f7401eb0f7b2639bc3f85af88c997e786332d7f3ef1dfbc` | PCP / Nilearn (Di Martino et al. 2014) |

---

## 6. Project & Folder Structure

```text
autism/
├── app/                           # Streamlit multi-page research platform
│   ├── Home.py                    # Main overview, thesis, and headline metrics
│   └── pages/                     # Interactive exploratory modules (1–7)
├── configs/                       # Pinned YAML experiment configurations
│   ├── main.yaml                  # Global reproducibility seeds, paths, CV
│   └── models.yaml                # Model hyperparameter search grids
├── data/                          # Raw and processed clinical & neuroimaging data
├── docs/                          # Audit templates and demonstration scripts
├── figures/                       # Publication-quality figures (vector PDF + 300-dpi PNG)
├── results/                       # Empirical artifacts & single sources of truth
│   ├── benchmark_leaderboard.json # 8-model ABIDE-I LOSO & Random CV + tabular baselines
│   ├── paper_facts.json           # Machine-readable ledger of verified manuscript values
│   ├── site_analysis.json         # ComBat, B=10,000 permutation, and 20-site probe outputs
│   ├── tautology_audit.json       # Rule recovery & feature ablation audit
│   ├── uncertainty_main.json      # Calibration & conformal prediction diagnostics
│   ├── tables/                    # Exported LaTeX (.tex) and CSV (.csv) tables
│   └── ...                        # Audit summaries, reconciliation logs, and run logs
├── src/                           # Core research Python modules
│   ├── audit/                     # Tautology audit & feature ablation
│   ├── data/                      # Ingestion, cleaning, and deduplication
│   ├── eval/                      # Site generalization, LOSO, ComBat
│   ├── uncertainty/               # Calibration, conformal, selective prediction
│   └── viz/                       # Vector figure generation
├── tests/                         # Automated test suite (44/44 tests passing)
│   ├── test_audit_extension.py    # 17 tests: isolation, ComBat, B=10,000 perm, figures
│   ├── test_lit_meta_audit.py     # 3 tests: literature audit schema & artifacts
│   ├── test_phase1.py             # 5 tests: zero leakage & LOSO integrity
│   ├── test_phase2.py             # 5 tests: non-diagnostic phrasing & risk calibration
│   ├── test_phase3.py             # 6 tests: PWA assets & PSI drift monitoring
│   └── test_phase4_5.py           # 8 tests: deep lab parity & scientific safeguards
├── webapp/                        # Client-side offline browser PWA
├── LICENSE                        # MIT License
├── run_all.py                     # Master execution script
├── run_extended.py                # Extended audit orchestrator
├── Makefile                       # One-command execution targets
├── Dockerfile                     # Reproducible container deployment
├── requirements.txt               # Pinned Python package dependencies
└── README.md                      # Project documentation
```

---

## 7. Automated Quality Gates & Verification

Run the complete **44-test** verification suite:
```bash
python -m pytest tests/ -v
```
All **44 tests** verify:
1. **Audit Extension, Leakage Isolation & Statistical Parity (`tests/test_audit_extension.py`, 17 tests):** Zero train/test overlap, in-fold scaling/imputation, in-fold ComBat isolation, label-shuffle collapse, marginal/synthetic conformal coverage, exact set-size algebraic identity, $B=10{,}000$ permutation resolution, paired bootstrap/difference consistency, schema integrity, and figure/table outputs.
2. **Literature Meta-Audit (`tests/test_lit_meta_audit.py`, 3 tests):** Literature taxonomy CSV schema, counts, JSON summary, and artifact existence.
3. **Core Pipeline Integrity (`tests/test_phase1.py`, 5 tests):** Leakage-free feature guards, split isolation, `reports/metrics.json` integrity, ABIDE LOSO evaluation, and PWA assets.
4. **Clinical Safety & Non-Diagnostic Language (`tests/test_phase2.py`, 5 tests):** Absence of diagnostic assertions, leakage detector flags, UI metric traceability, help links, and calibrated screening risk.
5. **PWA & Drift Monitoring (`tests/test_phase3.py`, 6 tests):** PWA manifest, PSI drift detection, JavaScript syntax, safety rules, and DOM checks.
6. **Deep Lab & Safeguards (`tests/test_phase4_5.py`, 8 tests):** 4-site deep lab metric parity, scientific safeguard controls, multimodal distillation, Colab notebook, PWA panels, and non-diagnostic report phrasing.

---

## 8. License, Data Use Acknowledgments, & Citation

### License
Released under the **MIT License** (see [`LICENSE`](LICENSE)).

### Data Use Acknowledgments
- **ABIDE I:** Autism Brain Imaging Data Exchange (PCP release). We acknowledge the contributing clinical sites and consortium investigators (Di Martino et al., 2014; Craddock et al., 2013). Data usage follows the 1000 Functional Connectomes Project terms.
- **UCI & Kaggle Screening Datasets:** Dr. Fadi Thabtah (UCI Adult #426, Adolescent #420, Child #419; Kaggle Toddler Q-CHAT-10).

### Ethical & Regulatory Disclaimer
> This software is an academic research prototype and preliminary methodology auditor. It is **NOT** a Medical Device (SaMD), does not provide medical advice, and is not cleared or approved by the FDA, EMA, or any regulatory body. It strictly evaluates statistical properties of machine learning models and must never be used for formal diagnostic determinations.

### Citation
```bibtex
@article{patil2026autism,
  title   = {Behavioral Tautologies, Scanner Leakage, and Conformal Calibration in Autism Screening},
  author  = {Patil, Ratna and Agrawal, Mohit and Agrawal, Tanay and Sinkar, Yogita and Bhandare, Shreyash and Bagade, Vibhav},
  journal = {IAES International Journal of Artificial Intelligence (under review)},
  year    = {2026}
}
```
