"""
Upgrade Script 03: Epidemiological Prevalence-Adjusted PPV/NPV & Decision Curve Analysis (DCA)
Evaluates realistic clinical utility of leak-free ABIDE-I LOSO & Tabular screening models
across benchmark sample prevalence and community/specialty base rates (1%, 2%, 3%, 10%).

Saves:
  - results/ijai_upgrades/clinical_utility_dca.json
  - results/ijai_upgrades/prevalence_ppv_npv_table.csv
  - results/ijai_upgrades/dca_summary_table.csv
  - ijai_overleaf/figures/fig_clinical_utility_dca.pdf (.png)
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any, Dict, List, Tuple

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.feature_selection import SelectKBest, f_classif
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score, roc_curve
from sklearn.model_selection import StratifiedKFold
from sklearn.preprocessing import StandardScaler

BASE_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = BASE_DIR / "data"
OUT_DIR = BASE_DIR / "results" / "ijai_upgrades"
FIG_DIR = BASE_DIR / "ijai_overleaf" / "figures"
OUT_DIR.mkdir(parents=True, exist_ok=True)
FIG_DIR.mkdir(parents=True, exist_ok=True)

sys.path.insert(0, str(BASE_DIR / "src"))
from audit.revision_tautology_audit import DEMO_COLS, ITEM_COLS, RAW_FILES
from train_abide import parametric_combat_fit, parametric_combat_transform
from uncertainty.calibration import TemperatureScaler


def load_raw_clean(cohort: str) -> pd.DataFrame:
    df = pd.read_csv(RAW_FILES[cohort])
    if cohort == "toddler":
        df = df.rename(columns={
            "Sex": "sex", "Jaundice": "jaundice", "Family_mem_with_ASD": "family_asd",
            "Class/ASD Traits ": "target", "Class/ASD": "target"
        })
        for i in range(1, 11):
            df[f"A{i}"] = pd.to_numeric(df[f"A{i}"], errors="coerce").fillna(0).astype(int).clip(0, 1)
        df["age"] = pd.to_numeric(df["Age_Mons"], errors="coerce") / 12.0
        df["sex"] = df["sex"].astype(str).str.strip().str.lower().map(lambda x: 1 if x in ["m", "male", "1"] else 0)
        df["jaundice"] = df["jaundice"].astype(str).str.strip().str.lower().map(lambda x: 1 if x in ["yes", "y", "1"] else 0)
        df["family_asd"] = df["family_asd"].astype(str).str.strip().str.lower().map(lambda x: 1 if x in ["yes", "y", "1"] else 0)
        df["target"] = df["target"].astype(str).str.strip().str.upper().map(lambda x: 1 if x in ["YES", "1", "TRUE"] else 0)
    else:
        df = df.rename(columns={
            "A1_Score": "A1", "A2_Score": "A2", "A3_Score": "A3", "A4_Score": "A4", "A5_Score": "A5",
            "A6_Score": "A6", "A7_Score": "A7", "A8_Score": "A8", "A9_Score": "A9", "A10_Score": "A10",
            "gender": "sex", "jundice": "jaundice", "austim": "family_asd",
            "Class/ASD": "target", "Class/ASD Traits ": "target"
        })
        for i in range(1, 11):
            df[f"A{i}"] = pd.to_numeric(df[f"A{i}"], errors="coerce").fillna(0).astype(int).clip(0, 1)
        df["target"] = df["target"].astype(str).str.strip().str.upper().map(lambda x: 1 if x in ["YES", "1", "TRUE"] else 0)
        df["age"] = pd.to_numeric(df["age"], errors="coerce")
        df["sex"] = df["sex"].astype(str).str.strip().str.lower().map({"m": 1, "male": 1, "f": 0, "female": 0}).fillna(0).astype(int)
        df["jaundice"] = df["jaundice"].astype(str).str.strip().str.lower().map({"yes": 1, "1": 1, "no": 0, "0": 0}).fillna(0).astype(int)
        df["family_asd"] = df["family_asd"].astype(str).str.strip().str.lower().map({"yes": 1, "1": 1, "no": 0, "0": 0}).fillna(0).astype(int)
    return df.drop_duplicates(subset=ITEM_COLS + ["age", "sex", "target"]).reset_index(drop=True)


def bayes_ppv_npv(sens: float, spec: float, prev: float) -> Tuple[float, float]:
    denom_pos = sens * prev + (1.0 - spec) * (1.0 - prev)
    denom_neg = spec * (1.0 - prev) + (1.0 - sens) * prev
    ppv = (sens * prev / denom_pos) if denom_pos > 0 else 0.0
    npv = (spec * (1.0 - prev) / denom_neg) if denom_neg > 0 else 0.0
    return float(ppv), float(npv)


def prevalence_shift_probs(p_raw: np.ndarray, pi_src: float, pi_tgt: float) -> np.ndarray:
    """Prior odds shift (Bayes update for target population prevalence)."""
    eps = 1e-7
    p = np.clip(p_raw, eps, 1.0 - eps)
    odds_src = p / (1.0 - p)
    ratio = (pi_tgt / (1.0 - pi_tgt)) / (pi_src / (1.0 - pi_src))
    odds_tgt = odds_src * ratio
    return odds_tgt / (1.0 + odds_tgt)


def compute_dca_curve(y_true: np.ndarray, y_prob: np.ndarray, thresholds: np.ndarray, target_prev: float | None = None):
    """
    Compute Net Benefit over threshold grid.
    If target_prev is provided, reweights samples via Bayes prior adjustment to reflect
    performance under a target epidemiology base rate.
    """
    pi_obs = float(np.mean(y_true))
    if target_prev is not None:
        probs_eval = prevalence_shift_probs(y_prob, pi_obs, target_prev)
        w = np.where(y_true == 1, target_prev / pi_obs, (1.0 - target_prev) / (1.0 - pi_obs))
        w = w / np.sum(w) * len(y_true)
        pi_eff = target_prev
    else:
        probs_eval = y_prob
        w = np.ones(len(y_true))
        pi_eff = pi_obs

    n_tot = float(np.sum(w))
    nb_model = []
    nb_all = []
    for pt in thresholds:
        pred = (probs_eval >= pt).astype(float)
        tp = float(np.sum(w * ((pred == 1) & (y_true == 1))))
        fp = float(np.sum(w * ((pred == 1) & (y_true == 0))))
        odds = pt / (1.0 - pt)
        nb_m = (tp / n_tot) - (fp / n_tot) * odds
        nb_a = pi_eff - (1.0 - pi_eff) * odds
        nb_model.append(float(nb_m))
        nb_all.append(float(nb_a))
    return np.array(nb_model), np.array(nb_all), float(pi_eff)


def collect_clean_calibrated_preds(seed: int = 42) -> Dict[str, Tuple[np.ndarray, np.ndarray]]:
    out = {}
    # ABIDE LOSO (temperature calibrated strictly per fold)
    cache = np.load(DATA_DIR / "abide_full_cache.npz", allow_pickle=True)
    mats = cache["matrices"]
    triu_idx = np.triu_indices(200, k=1)
    X_vec = np.array([m[triu_idx] for m in mats])
    y = cache["target"].astype(int)
    sites = cache["site"]

    y_all, p_all, p_rf_all = [], [], []
    for held_site in np.unique(sites):
        te_mask = (sites == held_site)
        tr_mask = ~te_mask
        X_tr_h, cm = parametric_combat_fit(X_vec[tr_mask], sites[tr_mask], None)
        X_te_h = parametric_combat_transform(X_vec[te_mask], sites[te_mask], None, cm)
        y_tr_pool, y_te = y[tr_mask], y[te_mask]

        rng = np.random.default_rng(seed)
        perm = rng.permutation(len(X_tr_h))
        n_cal = int(len(X_tr_h) * 0.20)
        cal_idx, fit_idx = perm[:n_cal], perm[n_cal:]

        sel = SelectKBest(score_func=f_classif, k=min(250, X_tr_h.shape[1]))
        sc = StandardScaler()
        X_fit = sc.fit_transform(sel.fit_transform(X_tr_h[fit_idx], y_tr_pool[fit_idx]))
        X_cal = sc.transform(sel.transform(X_tr_h[cal_idx]))
        X_te = sc.transform(sel.transform(X_te_h))

        clf = LogisticRegression(C=0.1, max_iter=1000, random_state=seed)
        clf.fit(X_fit, y_tr_pool[fit_idx])
        p_cal = clf.predict_proba(X_cal)[:, 1]
        p_te = clf.predict_proba(X_te)[:, 1]
        ts = TemperatureScaler().fit(y_tr_pool[cal_idx], p_cal)
        p_te_ts = ts.predict_proba(p_te)

        # Top ABIDE LOSO model: full-train Random Forest (AUROC 0.7003 matching Table 4)
        sel_full = SelectKBest(score_func=f_classif, k=min(250, X_tr_h.shape[1]))
        sc_full = StandardScaler()
        X_tr_full = sc_full.fit_transform(sel_full.fit_transform(X_tr_h, y_tr_pool))
        X_te_full = sc_full.transform(sel_full.transform(X_te_h))
        rf = RandomForestClassifier(n_estimators=100, max_depth=6, random_state=seed)
        rf.fit(X_tr_full, y_tr_pool)
        p_te_rf = rf.predict_proba(X_te_full)[:, 1]

        y_all.extend(y_te.tolist())
        p_all.extend(p_te_ts.tolist())
        p_rf_all.extend(p_te_rf.tolist())
    out["abide_loso"] = (np.array(y_all), np.array(p_all))
    out["abide_loso_rf"] = (np.array(y_all), np.array(p_rf_all))

    # Tabular cohorts (demographics only, temperature calibrated strictly per fold)
    for cohort in ["adult", "child", "toddler"]:
        df = load_raw_clean(cohort)
        X = df[DEMO_COLS].values.astype(float)
        yc = df["target"].values.astype(int)
        skf = StratifiedKFold(n_splits=5, shuffle=True, random_state=seed)
        rng = np.random.default_rng(seed)
        y_c, p_c = [], []
        for tr_idx, te_idx in skf.split(X, yc):
            perm = rng.permutation(len(tr_idx))
            n_cal = max(10, int(len(tr_idx) * 0.20))
            cal_sub, fit_sub = tr_idx[perm[:n_cal]], tr_idx[perm[n_cal:]]
            imp = SimpleImputer(strategy="median")
            sc = StandardScaler()
            X_fit = sc.fit_transform(imp.fit_transform(X[fit_sub]))
            X_cal = sc.transform(imp.transform(X[cal_sub]))
            X_te = sc.transform(imp.transform(X[te_idx]))

            clf = LogisticRegression(C=0.1, max_iter=1000, random_state=seed)
            clf.fit(X_fit, yc[fit_sub])
            p_cal = clf.predict_proba(X_cal)[:, 1]
            p_te = clf.predict_proba(X_te)[:, 1]
            ts = TemperatureScaler().fit(yc[cal_sub], p_cal)
            y_c.extend(yc[te_idx].tolist())
            p_c.extend(ts.predict_proba(p_te).tolist())
        out[cohort] = (np.array(y_c), np.array(p_c))

    return out


def make_figure(ppv_rows: List[Dict[str, Any]], dca_curves: Dict[str, Any], thresholds: np.ndarray):
    plt.rcParams.update({
        "font.family": "sans-serif", "font.size": 9.5,
        "axes.titlesize": 10.5, "axes.labelsize": 9.5, "legend.fontsize": 8.2,
    })
    fig, axes = plt.subplots(1, 2, figsize=(10.2, 4.2), constrained_layout=True)

    # Panel A: Prevalence-Adjusted PPV curves across base rates
    ax = axes[0]
    df_p = pd.DataFrame(ppv_rows)
    styles = {
        "abide_loso_rf": ("ABIDE-I LOSO (RF)", "#56B4E9", "P", "-"),
        "abide_loso": ("ABIDE-I LOSO (L2-LR)", "#0072B2", "o", "-"),
        "adult": ("Adult Clean Demo (LR)", "#009E73", "s", "--"),
        "toddler": ("Toddler Clean Demo (LR)", "#D55E00", "^", "-."),
        "child": ("Child Clean Demo (LR)", "#CC79A7", "D", ":"),
    }
    for ds, (label, col, mk, ls) in styles.items():
        sub = df_p[df_p["dataset"] == ds].sort_values("target_prevalence")
        ax.plot(sub["target_prevalence"] * 100, sub["ppv"] * 100, label=label, color=col, marker=mk, ls=ls, lw=1.8, markersize=5)

    ax.set_xscale("log")
    ax.set_xticks([1, 2, 3, 10, 30, 50])
    ax.get_xaxis().set_major_formatter(matplotlib.ticker.ScalarFormatter())
    ax.set_xlabel("True Population ASD Prevalence (%, log scale)")
    ax.set_ylabel("Positive Predictive Value (PPV, %)")
    ax.set_title("(a) Bayes Prevalence-Adjusted PPV (Youden Cutoff)")
    ax.set_ylim(0, 85)
    ax.grid(True, which="both", alpha=0.25)
    ax.legend(loc="upper left")

    # Panel B: Decision Curve Analysis (ABIDE-I LOSO Benchmark vs 10% Clinic + Adult Clean)
    ax2 = axes[1]
    ax2.axhline(0.0, color="black", lw=1.2, ls="-", label="Refer None")
    ax2.plot(thresholds * 100, dca_curves["abide_benchmark"]["nb_all"], color="#666666", ls=":", lw=1.2, label=f"Refer All (ABIDE {dca_curves['abide_benchmark']['effective_prevalence']:.1%} prev.)")
    ax2.plot(thresholds * 100, dca_curves["abide_benchmark"]["nb_model"], color="#0072B2", ls="-", lw=2.0, label=f"ABIDE LOSO ({dca_curves['abide_benchmark']['effective_prevalence']:.1%} prev.)")
    ax2.plot(thresholds * 100, dca_curves["adult_benchmark"]["nb_model"], color="#009E73", ls="--", lw=1.8, label=f"Adult Clean Demo ({dca_curves['adult_benchmark']['effective_prevalence']:.1%} prev.)")
    ax2.plot(thresholds * 100, dca_curves["abide_prev10"]["nb_model"], color="#D55E00", ls="-.", lw=1.8, label="ABIDE Reweighted (10.0% prev.)")
    ax2.plot(thresholds * 100, dca_curves["abide_prev02"]["nb_model"], color="#CC79A7", ls="-", lw=1.5, label="ABIDE Reweighted (2.0% prev.)")

    ax2.set_xlabel("Decision Threshold Probability $p_t$ (%)")
    ax2.set_ylabel("Net Benefit (True Positives per Subject)")
    ax2.set_title("(b) Decision Curve Analysis (Net Benefit)")
    ax2.set_xlim(1, 75)
    ax2.set_ylim(-0.08, 0.35)
    ax2.grid(True, alpha=0.25)
    ax2.legend(loc="upper right", fontsize=7.8)

    fig.savefig(FIG_DIR / "fig_clinical_utility_dca.pdf", bbox_inches="tight")
    fig.savefig(FIG_DIR / "fig_clinical_utility_dca.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


def main():
    print("Running Script 03: Epidemiological PPV/NPV & Decision Curve Analysis...")
    preds = collect_clean_calibrated_preds(seed=42)

    prevalences = [0.01, 0.02, 0.03, 0.10]
    ppv_rows = []
    op_summary = {}

    for ds_name, (y_t, p_p) in preds.items():
        sample_prev = float(np.mean(y_t))
        fpr, tpr, thresh = roc_curve(y_t, p_p)
        youden_idx = int(np.argmax(tpr - fpr))
        youden_thr = float(thresh[youden_idx])
        sens_y = float(tpr[youden_idx])
        spec_y = float(1.0 - fpr[youden_idx])

        # Also check fixed 0.50 operating point
        pred50 = (p_p >= 0.50).astype(int)
        tp50 = int(np.sum((pred50 == 1) & (y_t == 1)))
        tn50 = int(np.sum((pred50 == 0) & (y_t == 0)))
        sens_50 = float(tp50 / np.sum(y_t == 1))
        spec_50 = float(tn50 / np.sum(y_t == 0))

        op_summary[ds_name] = {
            "n": int(len(y_t)),
            "sample_prevalence": sample_prev,
            "auroc": float(roc_auc_score(y_t, p_p)),
            "youden_threshold": youden_thr,
            "youden_sens": sens_y,
            "youden_spec": spec_y,
            "thr50_sens": sens_50,
            "thr50_spec": spec_50,
        }

        for prev in prevalences + [sample_prev]:
            ppv, npv = bayes_ppv_npv(sens_y, spec_y, prev)
            ppv_rows.append({
                "dataset": ds_name,
                "operating_point": "youden",
                "threshold": youden_thr,
                "sens": sens_y,
                "spec": spec_y,
                "sample_prevalence": sample_prev,
                "target_prevalence": float(prev),
                "is_benchmark_prev": bool(abs(prev - sample_prev) < 1e-6),
                "ppv": ppv,
                "npv": npv,
            })

    thresholds = np.linspace(0.01, 0.75, 75)
    dca_curves = {}
    dca_rows = []
    configs = [
        ("abide_benchmark", "abide_loso", None),
        ("abide_prev10", "abide_loso", 0.10),
        ("abide_prev02", "abide_loso", 0.02),
        ("abide_rf_benchmark", "abide_loso_rf", None),
        ("abide_rf_prev10", "abide_loso_rf", 0.10),
        ("abide_rf_prev02", "abide_loso_rf", 0.02),
        ("adult_benchmark", "adult", None),
        ("adult_prev02", "adult", 0.02),
        ("toddler_benchmark", "toddler", None),
    ]
    for cfg_name, ds_key, tgt_p in configs:
        yt, pp = preds[ds_key]
        nb_m, nb_a, pi_eff = compute_dca_curve(yt, pp, thresholds, tgt_p)
        useful_mask = (nb_m > np.maximum(0.0, nb_a))
        useful_thrs = thresholds[useful_mask]
        max_nb_gain = float(np.max(nb_m - np.maximum(0.0, nb_a)))
        dca_curves[cfg_name] = {
            "nb_model": nb_m.tolist(),
            "nb_all": nb_a.tolist(),
            "effective_prevalence": pi_eff,
            "useful_threshold_min": float(useful_thrs[0]) if len(useful_thrs) else None,
            "useful_threshold_max": float(useful_thrs[-1]) if len(useful_thrs) else None,
            "max_net_benefit_over_baselines": max_nb_gain,
        }
        dca_rows.append({
            "config": cfg_name,
            "dataset": ds_key,
            "effective_prevalence": pi_eff,
            "useful_pt_min": dca_curves[cfg_name]["useful_threshold_min"],
            "useful_pt_max": dca_curves[cfg_name]["useful_threshold_max"],
            "max_nb_gain": max_nb_gain,
            "nb_at_pt_05": float(nb_m[np.argmin(np.abs(thresholds - 0.05))]),
            "nb_at_pt_10": float(nb_m[np.argmin(np.abs(thresholds - 0.10))]),
            "nb_at_pt_20": float(nb_m[np.argmin(np.abs(thresholds - 0.20))]),
            "nb_at_pt_30": float(nb_m[np.argmin(np.abs(thresholds - 0.30))]),
            "nb_at_pt_50": float(nb_m[np.argmin(np.abs(thresholds - 0.50))]),
        })

    pd.DataFrame(ppv_rows).to_csv(OUT_DIR / "prevalence_ppv_npv_table.csv", index=False)
    pd.DataFrame(dca_rows).to_csv(OUT_DIR / "dca_summary_table.csv", index=False)
    with open(OUT_DIR / "clinical_utility_dca.json", "w", encoding="utf-8") as f:
        json.dump({"operating_points": op_summary, "dca_summary": dca_rows}, f, indent=2)

    make_figure(ppv_rows, dca_curves, thresholds)

    print("\n--- Prevalence-Adjusted PPV/NPV (Youden) ---")
    for r in ppv_rows:
        if r["target_prevalence"] in [0.01, 0.02, 0.10] or r["is_benchmark_prev"]:
            print(f"  {r['dataset']:10s} | prev={r['target_prevalence']:.1%} | PPV={r['ppv']:.2%}, NPV={r['npv']:.2%}")
    print("\n--- DCA Summary ---")
    for r in dca_rows:
        print(f"  {r['config']:20s} | prev={r['effective_prevalence']:.1%} | useful p_t=[{r['useful_pt_min']}, {r['useful_pt_max']}] | max_gain={r['max_nb_gain']:.4f}")


if __name__ == "__main__":
    main()
