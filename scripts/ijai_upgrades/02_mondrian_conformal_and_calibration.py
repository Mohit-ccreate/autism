"""
Upgrade Script 02: Per-Fold Mondrian & Split Conformal Prediction + Post-Hoc Calibration
Strictly zero cross-fold leakage: conformal quantiles and calibration maps (Temperature,
Platt, Isotonic) are fit strictly on each fold's calibration split and evaluated ONLY
on that fold's held-out test split before aggregating across N subjects.

Saves:
  - results/ijai_upgrades/mondrian_and_calibration.json
  - results/ijai_upgrades/conformal_comparison_table.csv
  - results/ijai_upgrades/calibration_diagnostics_table.csv
  - ijai_overleaf/figures/fig_calibration_and_mondrian.pdf (.png)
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
from scipy import stats
from sklearn.feature_selection import SelectKBest, f_classif
from sklearn.impute import SimpleImputer
from sklearn.isotonic import IsotonicRegression
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, brier_score_loss
from sklearn.model_selection import StratifiedKFold
from sklearn.preprocessing import StandardScaler

BASE_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = BASE_DIR / "data"
OUT_DIR = BASE_DIR / "results" / "ijai_upgrades"
FIG_DIR = BASE_DIR / "ijai_overleaf" / "figures"
OUT_DIR.mkdir(parents=True, exist_ok=True)
FIG_DIR.mkdir(parents=True, exist_ok=True)

sys.path.insert(0, str(BASE_DIR / "src"))
from audit.revision_tautology_audit import DEMO_COLS, ITEM_COLS
from train_abide import parametric_combat_fit, parametric_combat_transform
from uncertainty.calibration import (
    TemperatureScaler,
    clinical_triage_policy,
    compute_adaptive_ece,
    compute_ece,
    mondrian_conformal,
    split_conformal_prediction,
)


def load_raw_clean(cohort: str) -> pd.DataFrame:
    from audit.revision_tautology_audit import RAW_FILES
    df = pd.read_csv(RAW_FILES[cohort])
    if cohort == "toddler":
        df = df.rename(columns={
            "Sex": "sex", "Jaundice": "jaundice", "Family_mem_with_ASD": "family_asd",
            "Class/ASD Traits ": "target", "Class/ASD": "target", "Qchat-10-Score": "leakage_score"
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
    df = df.drop_duplicates(subset=ITEM_COLS + ["age", "sex", "target"]).reset_index(drop=True)
    return df


def clopper_pearson_ci(k: int, n: int, alpha: float = 0.05) -> Tuple[float, float]:
    if n == 0:
        return 0.0, 1.0
    lo = 0.0 if k == 0 else float(stats.beta.ppf(alpha / 2.0, k, n - k + 1))
    hi = 1.0 if k == n else float(stats.beta.ppf(1.0 - alpha / 2.0, k + 1, n - k))
    return lo, hi


def eval_per_fold_calibration_and_conformal(
    fold_tuples: List[Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, str]],
    dataset_name: str,
) -> Dict[str, Any]:
    """
    fold_tuples: list of (y_cal, prob_cal, y_te, prob_te, fold_label)
    Applies post-hoc calibration and conformal prediction strictly per fold before aggregating.
    """
    all_y_te, all_p_raw, all_p_ts, all_p_platt, all_p_iso = [], [], [], [], []
    n_cals = []

    sets_lac_raw_10, sets_mond_raw_10 = [], []
    sets_lac_ts_10, sets_mond_ts_10 = [], []
    sets_lac_raw_05, sets_mond_raw_05 = [], []

    for y_cal, p_cal, y_te, p_te, _ in fold_tuples:
        n_cals.append(len(y_cal))
        # Post-hoc calibrators fit strictly on fold y_cal, p_cal
        ts = TemperatureScaler().fit(y_cal, p_cal)
        p_cal_ts = ts.predict_proba(p_cal)
        p_te_ts = ts.predict_proba(p_te)

        eps = 1e-7
        p_cal_c = np.clip(p_cal, eps, 1 - eps)
        p_te_c = np.clip(p_te, eps, 1 - eps)
        logit_cal = np.log(p_cal_c / (1 - p_cal_c)).reshape(-1, 1)
        logit_te = np.log(p_te_c / (1 - p_te_c)).reshape(-1, 1)
        platt = LogisticRegression(C=1e6, solver="lbfgs")
        platt.fit(logit_cal, y_cal)
        p_te_platt = platt.predict_proba(logit_te)[:, 1]

        iso = IsotonicRegression(out_of_bounds="clip", y_min=0.0, y_max=1.0)
        iso.fit(p_cal, y_cal)
        p_te_iso = iso.predict(p_te)

        all_y_te.extend(y_te.tolist())
        all_p_raw.extend(p_te.tolist())
        all_p_ts.extend(p_te_ts.tolist())
        all_p_platt.extend(p_te_platt.tolist())
        all_p_iso.extend(p_te_iso.tolist())

        # Per-fold conformal sets (zero cross-fold leakage)
        sets_lac_raw_10.extend(split_conformal_prediction(y_cal, p_cal, y_te, p_te, alpha=0.10)["prediction_sets"])
        sets_mond_raw_10.extend(mondrian_conformal(y_cal, p_cal, y_te, p_te, alpha=0.10)["prediction_sets"])
        sets_lac_ts_10.extend(split_conformal_prediction(y_cal, p_cal_ts, y_te, p_te_ts, alpha=0.10)["prediction_sets"])
        sets_mond_ts_10.extend(mondrian_conformal(y_cal, p_cal_ts, y_te, p_te_ts, alpha=0.10)["prediction_sets"])
        sets_lac_raw_05.extend(split_conformal_prediction(y_cal, p_cal, y_te, p_te, alpha=0.05)["prediction_sets"])
        sets_mond_raw_05.extend(mondrian_conformal(y_cal, p_cal, y_te, p_te, alpha=0.05)["prediction_sets"])

    y_arr = np.array(all_y_te, dtype=int)
    cal_metrics = {}
    for m_name, p_arr in [
        ("uncalibrated", np.array(all_p_raw)),
        ("temperature_scaling", np.array(all_p_ts)),
        ("platt_scaling", np.array(all_p_platt)),
        ("isotonic_regression", np.array(all_p_iso)),
    ]:
        cal_metrics[m_name] = {
            "ece_15bin": float(compute_ece(y_arr, p_arr, n_bins=15)),
            "adaptive_ece_15bin": float(compute_adaptive_ece(y_arr, p_arr, n_bins=15)),
            "brier": float(brier_score_loss(y_arr, p_arr)),
            "probs": p_arr.tolist(),
        }

    def summarize_sets(pred_sets: List[List[int]], probs: np.ndarray, alpha: float) -> Dict[str, Any]:
        cov = np.array([1 if yt in ps else 0 for yt, ps in zip(y_arr, pred_sets)])
        c1_mask = (y_arr == 1)
        c0_mask = (y_arr == 0)
        k_marg = int(cov.sum())
        k_c1 = int(cov[c1_mask].sum())
        k_c0 = int(cov[c0_mask].sum())

        marg_ci = clopper_pearson_ci(k_marg, len(y_arr))
        c1_ci = clopper_pearson_ci(k_c1, int(c1_mask.sum()))
        c0_ci = clopper_pearson_ci(k_c0, int(c0_mask.sum()))

        triage = clinical_triage_policy(y_arr, probs, pred_sets)
        sizes = [len(ps) for ps in pred_sets]
        pos_mask = np.array([ps == [1] for ps in pred_sets])
        neg_mask = np.array([ps == [0] for ps in pred_sets])
        ppv_pos = float(np.mean(y_arr[pos_mask] == 1)) if pos_mask.sum() > 0 else None
        npv_neg = float(np.mean(y_arr[neg_mask] == 0)) if neg_mask.sum() > 0 else None

        return {
            "alpha": alpha,
            "nominal_coverage": 1.0 - alpha,
            "n_test": int(len(y_arr)),
            "marginal_coverage": float(cov.mean()),
            "marginal_ci": [marg_ci[0], marg_ci[1]],
            "class_1_coverage": float(cov[c1_mask].mean()),
            "class_1_ci": [c1_ci[0], c1_ci[1]],
            "class_0_coverage": float(cov[c0_mask].mean()),
            "class_0_ci": [c0_ci[0], c0_ci[1]],
            "coverage_disparity": float(abs(cov[c1_mask].mean() - cov[c0_mask].mean())),
            "mean_set_size": float(np.mean(sizes)),
            "frac_empty": float(np.mean([s == 0 for s in sizes])),
            "frac_singleton": float(np.mean([s == 1 for s in sizes])),
            "frac_both": float(np.mean([s == 2 for s in sizes])),
            "triage_defer_rate": float(triage["triage_review_burden"]),
            "screen_positive_rate": float(triage["screen_positive_rate"]),
            "screen_negative_rate": float(triage["screen_negative_rate"]),
            "decided_accuracy": triage["accuracy_on_decided"],
            "deferred_accuracy": triage["accuracy_on_triage_cases"],
            "singleton_pos_ppv": ppv_pos,
            "singleton_neg_npv": npv_neg,
        }

    p_raw_arr = np.array(all_p_raw)
    p_ts_arr = np.array(all_p_ts)
    conformal_summary = {
        "split_lac_raw_alpha10": summarize_sets(sets_lac_raw_10, p_raw_arr, 0.10),
        "mondrian_raw_alpha10": summarize_sets(sets_mond_raw_10, p_raw_arr, 0.10),
        "split_lac_ts_alpha10": summarize_sets(sets_lac_ts_10, p_ts_arr, 0.10),
        "mondrian_ts_alpha10": summarize_sets(sets_mond_ts_10, p_ts_arr, 0.10),
        "split_lac_raw_alpha05": summarize_sets(sets_lac_raw_05, p_raw_arr, 0.05),
        "mondrian_raw_alpha05": summarize_sets(sets_mond_raw_05, p_raw_arr, 0.05),
    }

    return {
        "dataset": dataset_name,
        "n_test": int(len(y_arr)),
        "per_fold_n_cal_min": int(min(n_cals)),
        "per_fold_n_cal_max": int(max(n_cals)),
        "per_fold_n_cal_sum": int(sum(n_cals)),
        "y_true": y_arr.tolist(),
        "calibration": cal_metrics,
        "conformal": conformal_summary,
    }


def collect_abide_loso_folds(seed: int = 42, k_features: int = 250):
    cache = np.load(DATA_DIR / "abide_full_cache.npz", allow_pickle=True)
    mats = cache["matrices"]
    triu_idx = np.triu_indices(200, k=1)
    X_vec = np.array([m[triu_idx] for m in mats])
    y = cache["target"].astype(int)
    sites = cache["site"]

    fold_tuples = []
    for held_site in np.unique(sites):
        te_mask = (sites == held_site)
        tr_mask = ~te_mask
        X_tr_h, cmodel = parametric_combat_fit(X_vec[tr_mask], sites[tr_mask], None)
        X_te_h = parametric_combat_transform(X_vec[te_mask], sites[te_mask], None, cmodel)
        y_tr_pool, y_te = y[tr_mask], y[te_mask]

        rng = np.random.default_rng(seed)
        perm = rng.permutation(len(X_tr_h))
        n_cal = int(len(X_tr_h) * 0.20)
        cal_idx, fit_idx = perm[:n_cal], perm[n_cal:]

        sel = SelectKBest(score_func=f_classif, k=min(k_features, X_tr_h.shape[1]))
        sc = StandardScaler()
        X_fit = sc.fit_transform(sel.fit_transform(X_tr_h[fit_idx], y_tr_pool[fit_idx]))
        X_cal = sc.transform(sel.transform(X_tr_h[cal_idx]))
        X_te = sc.transform(sel.transform(X_te_h))

        clf = LogisticRegression(C=0.1, max_iter=1000, random_state=seed)
        clf.fit(X_fit, y_tr_pool[fit_idx])
        p_cal = clf.predict_proba(X_cal)[:, 1]
        p_te = clf.predict_proba(X_te)[:, 1]
        fold_tuples.append((y_tr_pool[cal_idx], p_cal, y_te, p_te, str(held_site)))
    return fold_tuples


def collect_tabular_cv_folds(cohort: str, seed: int = 42):
    df = load_raw_clean(cohort)
    X = df[DEMO_COLS].values.astype(float)
    y = df["target"].values.astype(int)
    skf = StratifiedKFold(n_splits=5, shuffle=True, random_state=seed)
    rng = np.random.default_rng(seed)
    fold_tuples = []

    for f_idx, (tr_idx, te_idx) in enumerate(skf.split(X, y)):
        perm = rng.permutation(len(tr_idx))
        n_cal = max(10, int(len(tr_idx) * 0.20))
        cal_sub, fit_sub = tr_idx[perm[:n_cal]], tr_idx[perm[n_cal:]]

        imp = SimpleImputer(strategy="median")
        sc = StandardScaler()
        X_fit = sc.fit_transform(imp.fit_transform(X[fit_sub]))
        X_cal = sc.transform(imp.transform(X[cal_sub]))
        X_te = sc.transform(imp.transform(X[te_idx]))

        clf = LogisticRegression(C=0.1, max_iter=1000, random_state=seed)
        clf.fit(X_fit, y[fit_sub])
        p_cal = clf.predict_proba(X_cal)[:, 1]
        p_te = clf.predict_proba(X_te)[:, 1]
        fold_tuples.append((y[cal_sub], p_cal, y[te_idx], p_te, f"fold_{f_idx}"))
    return fold_tuples


def make_figure(res_abide: Dict[str, Any], res_adult: Dict[str, Any], res_toddler: Dict[str, Any]):
    plt.rcParams.update({
        "font.family": "sans-serif", "font.size": 9.5,
        "axes.titlesize": 10.5, "axes.labelsize": 9.5, "legend.fontsize": 8.5,
    })
    fig, axes = plt.subplots(1, 2, figsize=(10.2, 4.2), constrained_layout=True)

    # Panel A: Reliability diagrams (Uncalibrated vs Temperature Scaled) for ABIDE LOSO & Adult
    ax = axes[0]
    ax.plot([0, 1], [0, 1], "k--", lw=1.2, label="Perfect calibration")

    def plot_rel(y_t, p_p, label, color, marker, ls):
        bins = np.linspace(0, 1, 9)
        xs, ys = [], []
        for lo, hi in zip(bins[:-1], bins[1:]):
            mask = (p_p >= lo) & (p_p <= hi if hi == 1.0 else p_p < hi)
            if mask.sum() >= 5:
                xs.append(float(np.mean(p_p[mask])))
                ys.append(float(np.mean(y_t[mask])))
        ax.plot(xs, ys, marker=marker, ls=ls, color=color, lw=1.8, markersize=5, label=label)

    y_ab = np.array(res_abide["y_true"])
    p_ab_u = np.array(res_abide["calibration"]["uncalibrated"]["probs"])
    p_ab_t = np.array(res_abide["calibration"]["temperature_scaling"]["probs"])
    p_ab_p = np.array(res_abide["calibration"]["platt_scaling"]["probs"])
    y_ad = np.array(res_adult["y_true"])
    p_ad_u = np.array(res_adult["calibration"]["uncalibrated"]["probs"])
    p_ad_t = np.array(res_adult["calibration"]["temperature_scaling"]["probs"])

    plot_rel(y_ab, p_ab_u, f"ABIDE Raw (ECE={res_abide['calibration']['uncalibrated']['ece_15bin']:.3f})", "#D55E00", "o", "-")
    plot_rel(y_ab, p_ab_t, f"ABIDE Temp-Scaled (ECE={res_abide['calibration']['temperature_scaling']['ece_15bin']:.3f})", "#56B4E9", "s", "-")
    plot_rel(y_ab, p_ab_p, f"ABIDE Platt-Scaled (ECE={res_abide['calibration']['platt_scaling']['ece_15bin']:.3f})", "#0072B2", "P", "-")
    plot_rel(y_ad, p_ad_u, f"Adult Raw (ECE={res_adult['calibration']['uncalibrated']['ece_15bin']:.3f})", "#CC79A7", "^", "--")
    plot_rel(y_ad, p_ad_t, f"Adult Temp-Scaled (ECE={res_adult['calibration']['temperature_scaling']['ece_15bin']:.3f})", "#009E73", "D", "--")

    ax.set_xlabel("Mean Predicted Probability")
    ax.set_ylabel("Empirical Positive Frequency")
    ax.set_title("(a) Out-of-Fold Reliability Diagrams")
    ax.set_xlim(0.0, 1.0)
    ax.set_ylim(0.0, 1.0)
    ax.grid(True, alpha=0.25)
    ax.legend(loc="upper left", frameon=True, fontsize=7.2)

    # Panel B: Class-Conditional Coverage (Class 0 vs Class 1) Standard LAC vs Mondrian at alpha=0.10
    ax2 = axes[1]
    datasets = [("ABIDE LOSO\n(N=854)", res_abide), ("Adult\n(N=667)", res_adult), ("Toddler\n(N=850)", res_toddler)]
    x = np.arange(len(datasets))
    w = 0.19

    c0_lac = [d["conformal"]["split_lac_raw_alpha10"]["class_0_coverage"] * 100 for _, d in datasets]
    c1_lac = [d["conformal"]["split_lac_raw_alpha10"]["class_1_coverage"] * 100 for _, d in datasets]
    c0_mon = [d["conformal"]["mondrian_raw_alpha10"]["class_0_coverage"] * 100 for _, d in datasets]
    c1_mon = [d["conformal"]["mondrian_raw_alpha10"]["class_1_coverage"] * 100 for _, d in datasets]

    ax2.bar(x - 1.5 * w, c0_lac, w, label="Standard LAC (Control y=0)", color="#E69F00", edgecolor="black", hatch="//")
    ax2.bar(x - 0.5 * w, c1_lac, w, label="Standard LAC (ASD y=1)", color="#D55E00", edgecolor="black")
    ax2.bar(x + 0.5 * w, c0_mon, w, label="Mondrian (Control y=0)", color="#56B4E9", edgecolor="black", hatch="..")
    ax2.bar(x + 1.5 * w, c1_mon, w, label="Mondrian (ASD y=1)", color="#0072B2", edgecolor="black")

    ax2.axhline(90.0, color="black", linestyle="--", lw=1.2, label="Nominal 90% Target")
    ax2.set_xticks(x)
    ax2.set_xticklabels([lbl for lbl, _ in datasets])
    ax2.set_ylabel("Empirical Coverage (%)")
    ax2.set_ylim(45, 102)
    ax2.set_title("(b) Class-Conditional Conformal Coverage (alpha=0.10)")
    ax2.grid(True, axis="y", alpha=0.25)
    ax2.legend(loc="lower right", fontsize=7.8, ncol=2)

    fig.savefig(FIG_DIR / "fig_calibration_and_mondrian.pdf", bbox_inches="tight")
    fig.savefig(FIG_DIR / "fig_calibration_and_mondrian.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


def main():
    print("Running Script 02: Per-Fold Mondrian Conformal & Calibration...")
    all_res = {}
    abide_folds = collect_abide_loso_folds(seed=42, k_features=250)
    all_res["abide_loso"] = eval_per_fold_calibration_and_conformal(abide_folds, "ABIDE-I LOSO (N=854)")

    for cohort in ["adult", "adolescent", "child", "toddler"]:
        folds = collect_tabular_cv_folds(cohort, seed=42)
        all_res[cohort] = eval_per_fold_calibration_and_conformal(folds, f"Tabular {cohort.title()}")

    # Export clean summary CSVs (excluding large raw probability lists)
    cal_rows = []
    conf_rows = []
    slim_res = {}
    for k, d in all_res.items():
        slim_res[k] = {
            "dataset": d["dataset"], "n_test": d["n_test"],
            "per_fold_n_cal_min": d["per_fold_n_cal_min"],
            "per_fold_n_cal_max": d["per_fold_n_cal_max"],
            "per_fold_n_cal_sum": d["per_fold_n_cal_sum"],
            "calibration": {m: {kk: vv for kk, vv in mv.items() if kk != "probs"} for m, mv in d["calibration"].items()},
            "conformal": d["conformal"],
        }
        for m, mv in d["calibration"].items():
            cal_rows.append({
                "dataset": k, "method": m,
                "ece_15bin": mv["ece_15bin"], "adaptive_ece_15bin": mv["adaptive_ece_15bin"], "brier": mv["brier"]
            })
        for cname, cv in d["conformal"].items():
            row = {"dataset": k, "protocol": cname}
            row.update({kk: vv for kk, vv in cv.items() if not isinstance(vv, list)})
            row["marginal_ci"] = f"[{cv['marginal_ci'][0]:.4f}, {cv['marginal_ci'][1]:.4f}]"
            row["class_1_ci"] = f"[{cv['class_1_ci'][0]:.4f}, {cv['class_1_ci'][1]:.4f}]"
            row["class_0_ci"] = f"[{cv['class_0_ci'][0]:.4f}, {cv['class_0_ci'][1]:.4f}]"
            conf_rows.append(row)

    pd.DataFrame(cal_rows).to_csv(OUT_DIR / "calibration_diagnostics_table.csv", index=False)
    pd.DataFrame(conf_rows).to_csv(OUT_DIR / "conformal_comparison_table.csv", index=False)
    with open(OUT_DIR / "mondrian_and_calibration.json", "w", encoding="utf-8") as f:
        json.dump(slim_res, f, indent=2)

    make_figure(all_res["abide_loso"], all_res["adult"], all_res["toddler"])

    for k in ["abide_loso", "adult", "toddler", "child", "adolescent"]:
        d = slim_res[k]
        lac = d["conformal"]["split_lac_raw_alpha10"]
        mon = d["conformal"]["mondrian_raw_alpha10"]
        print(f"  {k:12s} (n={d['n_test']}, n_cal=[{d['per_fold_n_cal_min']}..{d['per_fold_n_cal_max']}], sum={d['per_fold_n_cal_sum']})")
        print(f"    ECE: raw={d['calibration']['uncalibrated']['ece_15bin']:.4f}, TS={d['calibration']['temperature_scaling']['ece_15bin']:.4f}, Platt={d['calibration']['platt_scaling']['ece_15bin']:.4f}, Iso={d['calibration']['isotonic_regression']['ece_15bin']:.4f}")
        print(f"    LAC 90%:  marg={lac['marginal_coverage']:.2%}, c0={lac['class_0_coverage']:.2%}, c1={lac['class_1_coverage']:.2%}, defer={lac['triage_defer_rate']:.1%}, dec_acc={lac['decided_accuracy']:.2%}")
        print(f"    Mond 90%: marg={mon['marginal_coverage']:.2%}, c0={mon['class_0_coverage']:.2%}, c1={mon['class_1_coverage']:.2%}, defer={mon['triage_defer_rate']:.1%}, dec_acc={mon['decided_accuracy']:.2%}")


if __name__ == "__main__":
    main()
