# Reproducibility Guide: Autism Screening ML Methodological Audit

This repository contains the complete code, configuration files, and evaluation scripts to reproduce all findings, figures, and tables in the paper:
**"A Methodological Audit and Reproducible Benchmark of Machine Learning for Autism Screening: Behavioral Tautologies, Scanner Generalization, and Uncertainty-Aware Decision Support"** (ICICC-2027 CRC, Springer LNCS).

---

## 1. Environment & Software Stack

Experiments were conducted on Windows 11 / Linux x86_64 using:
- **Python:** 3.11.9
- **Core ML & Statistics:**
  - `scikit-learn`: 1.5.2
  - `torch`: 2.14.0
  - `scipy`: 1.14.1
  - `numpy`: 1.26.4
  - `pandas`: 2.3.3
  - `statsmodels`: 0.14.6
- **Gradient Boosting:**
  - `lightgbm`: 4.7.0
  - `catboost`: 1.2.10
  - `xgboost`: 2.1.4
- **Neuroimaging:**
  - `nilearn`: 0.10.4
  - `nibabel`: 5.4.2
  - `neuroCombat`: 0.2.12

### Setup Virtual Environment
```bash
python -m venv venv
# Windows:
.\venv\Scripts\activate
# Linux/macOS:
source venv/bin/activate

pip install -r requirements.txt
```

---

## 2. Dataset Ingestion & Preprocessing

1. **Behavioral Questionnaires (UCI & Kaggle):**
   - Download `uci_adult.csv`, `uci_adolescent.csv`, `uci_child.csv`, and `toddler_qchat10.csv` into `data/`.
   - Access date: 2026-10-01.

2. **ABIDE-I Resting-State fMRI Connectomes:**
   - Ingest CC200 time-series extracts and phenotypic metadata from the Preprocessed Connectomes Project (PCP):
   ```bash
   python scripts/fetch_full_abide.py
   ```
   - Retains $N = 854$ quality-checked subjects across 20 clinical scanning sites (`data/abide_full_cache.npz`).

---

## 3. Reproduction Commands

### Step A: Behavioral Screening Tautology Audit
Runs rule recovery, threshold sweep, deduplication sensitivity, Tautology Index computation, and group-aware cross-validation:
```bash
python -m src.audit.revision_tautology_audit
# Generates: results/tautology_audit.json, results/dedup_and_threshold_audit.json
```

### Step B: Multi-Site Neuroimaging Benchmark & Harmonization
Executes Leave-One-Site-Out (LOSO) benchmark across 8 models, within-site permutation tests ($B=10,000$), and in-fold vs. leaky ComBat:
```bash
python scripts/run_revision_combat_and_site_analysis.py
# Generates: results/site_analysis.json, results/permutation_null_distribution.npz
```

### Step C: Multi-Configuration Scanner Probe
Executes multi-class site decoding probes (original $k=200$, revision raw $k=500$, in-fold deconfounded, phenotype-only):
```bash
python scripts/run_revision_site_probe.py
# Generates: results/site_probe_results.json, results/site_probe_confusion_matrix.json
```

### Step D: Uncertainty & Conformal Decision Support
Runs split conformal prediction under LOSO, computes per-site Clopper-Pearson coverage bounds, and evaluates disjoint and site-grouped allocations:
```bash
python scripts/run_revision_uncertainty_protocol.py
# Generates: results/uncertainty_main.json
```

### Step E: Literature Meta-Audit Summary
Parses the literature audit template and re-verification blind comparison:
```bash
python scripts/summarize_lit_audit.py
# Generates: results/lit_audit_summary.json, figures/fig9_literature_audit.pdf
```

### Step F: Regenerate All Figures and Tables
Regenerates publication-ready vector figures and LaTeX tables:
```bash
python scripts/generate_revision_figures.py
python scripts/export_tables.py
```

---

## 4. Automated Test Suite

To verify numerical integrity and pipeline assertions (44/44 unit tests):
```bash
pytest tests/ -v
```
