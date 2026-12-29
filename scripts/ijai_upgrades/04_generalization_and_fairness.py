"""
Upgrade Script 04: Cross-Cohort AQ-10 Generalization & Subgroup Fairness + Mitigation Audit
1. Cross-cohort generalization across Adult (N=667), Adolescent (N=97), Child (N=262):
   - Demographics only (Age, Sex, Jaundice, Family History) vs Shared Non-Age Risk Factors vs AQ-10 Item Battery.
2. Demographic Subgroup Fairness Audit:
   - Tabular (Adult, Child, Toddler): Sex, Age subgroup, and Major Ethnicity subgroups (where n >= 25).
   - ABIDE-I LOSO (N=854, 20 sites): Sex (Male vs Female), Age Group (Child <12, Adolescent 12-18, Adult >=18),
     Site Volume (Large Sites n>=50 vs Smaller Sites n<50). Notes Ethnicity column absent in ABIDE.
3. Lightweight Fairness Mitigation:
   - Group-Conditional Conformal Calibration (per-sex conformal quantiles on calibration split) reducing
     subgroup coverage disparity.

Saves:
  - results/ijai_upgrades/generalization_and_fairness.json
  - results/ijai_upgrades/cross_cohort_generalization.csv
  - results/ijai_upgrades/fairness_audit_subgroups.csv
  - results/ijai_upgrades/fairness_mitigation.csv
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any, Dict, List

import numpy as np
import pandas as pd
from sklearn.feature_selection import SelectKBest, f_classif
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, brier_score_loss, roc_auc_score
from sklearn.model_selection import StratifiedKFold
from sklearn.preprocessing import StandardScaler

BASE_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = BASE_DIR / "data"
OUT_DIR = BASE_DIR / "results" / "ijai_upgrades"
OUT_DIR.mkdir(parents=True, exist_ok=True)

sys.path.insert(0, str(BASE_DIR / "src"))
from audit.revision_tautology_audit import DEMO_COLS, ITEM_COLS, RAW_FILES
from train_abide import parametric_combat_fit, parametric_combat_transform
from uncertainty.calibration import compute_ece, split_conformal_prediction


def load_tabular_with_meta(cohort: str) -> pd.DataFrame:
    df = pd.read_csv(RAW_FILES[cohort])
    if cohort == "toddler":
        df = df.rename(columns={
            "Sex": "sex", "Jaundice": "jaundice", "Family_mem_with_ASD": "family_asd",
            "Class/ASD Traits ": "target", "Class/ASD": "target", "Ethnicity": "ethnicity"
        })
        for i in range(1, 11):
            df[f"A{i}"] = pd.to_numeric(df[f"A{i}"], errors="coerce").fillna(0).astype(int).clip(0, 1)
        df["age"] = pd.to_numeric(df["Age_Mons"], errors="coerce") / 12.0
    else:
        df = df.rename(columns={
            "A1_Score": "A1", "A2_Score": "A2", "A3_Score": "A3", "A4_Score": "A4", "A5_Score": "A5",
            "A6_Score": "A6", "A7_Score": "A7", "A8_Score": "A8", "A9_Score": "A9", "A10_Score": "A10",
            "gender": "sex", "jundice": "jaundice", "austim": "family_asd",
            "Class/ASD": "target", "Class/ASD Traits ": "target"
        })
        for i in range(1, 11):
            df[f"A{i}"] = pd.to_numeric(df[f"A{i}"], errors="coerce").fillna(0).astype(int).clip(0, 1)
        df["age"] = pd.to_numeric(df["age"], errors="coerce")

    df["sex_label"] = df["sex"].astype(str).str.strip().str.lower().map(lambda x: "Male" if x in ["m", "male", "1"] else "Female")
    df["sex"] = (df["sex_label"] == "Male").astype(int)
    df["jaundice"] = df["jaundice"].astype(str).str.strip().str.lower().map(lambda x: 1 if x in ["yes", "y", "1"] else 0)
    df["family_asd"] = df["family_asd"].astype(str).str.strip().str.lower().map(lambda x: 1 if x in ["yes", "y", "1"] else 0)
    df["target"] = df["target"].astype(str).str.strip().str.upper().map(lambda x: 1 if x in ["YES", "1", "TRUE"] else 0)

    if "ethnicity" in df.columns:
        eth = df["ethnicity"].astype(str).str.strip()
        eth = eth.replace({"?": "Unknown/Missing", "nan": "Unknown/Missing", "others": "Others"})
        eth = eth.replace({"middle eastern": "Middle Eastern", "White European": "White-European"})
        df["ethnicity_clean"] = eth
    else:
        df["ethnicity_clean"] = "Unavailable"

    return df.drop_duplicates(subset=ITEM_COLS + ["age", "sex", "target"]).reset_index(drop=True)


def run_cross_cohort_generalization(seed: int = 42) -> List[Dict[str, Any]]:
    cohorts = {c: load_tabular_with_meta(c) for c in ["adult", "adolescent", "child"]}
    rows = []
    feature_sets = {
        "Demographics_All4": DEMO_COLS,
        "Demographics_NoAge": ["sex", "jaundice", "family_asd"],
        "AQ10_Items_Only": ITEM_COLS,
    }
    for src_name, df_src in cohorts.items():
        for tgt_name, df_tgt in cohorts.items():
            if src_name == tgt_name:
                continue
            for f_name, cols in feature_sets.items():
                imp = SimpleImputer(strategy="median")
                sc = StandardScaler()
                X_tr = sc.fit_transform(imp.fit_transform(df_src[cols].values.astype(float)))
                y_tr = df_src["target"].values.astype(int)
                X_te = sc.transform(imp.transform(df_tgt[cols].values.astype(float)))
                y_te = df_tgt["target"].values.astype(int)

                clf = LogisticRegression(C=0.1, max_iter=1000, random_state=seed)
                clf.fit(X_tr, y_tr)
                probs = clf.predict_proba(X_te)[:, 1]
                preds = (probs >= 0.5).astype(int)
                rows.append({
                    "source_cohort": src_name,
                    "target_cohort": tgt_name,
                    "n_source": int(len(df_src)),
                    "n_target": int(len(df_tgt)),
                    "feature_set": f_name,
                    "auroc": float(roc_auc_score(y_te, probs)),
                    "accuracy": float(accuracy_score(y_te, preds)),
                    "brier": float(brier_score_loss(y_te, probs)),
                })
    return rows


def subgroup_metrics(y_true: np.ndarray, y_prob: np.ndarray, group_name: str, subgroup_val: str, dataset: str) -> Dict[str, Any]:
    n = int(len(y_true))
    n_pos = int(np.sum(y_true == 1))
    n_neg = int(np.sum(y_true == 0))
    pred = (y_prob >= 0.5).astype(int)
    auroc = float(roc_auc_score(y_true, y_prob)) if (n_pos > 0 and n_neg > 0) else None
    tpr = float(np.sum((pred == 1) & (y_true == 1)) / n_pos) if n_pos > 0 else None
    fnr = (1.0 - tpr) if tpr is not None else None
    spec = float(np.sum((pred == 0) & (y_true == 0)) / n_neg) if n_neg > 0 else None
    acc = float(accuracy_score(y_true, pred))
    ece = float(compute_ece(y_true, y_prob, n_bins=10)) if n >= 20 else None
    return {
        "dataset": dataset,
        "attribute": group_name,
        "subgroup": subgroup_val,
        "n": n,
        "asd_prevalence": float(n_pos / n) if n > 0 else 0.0,
        "auroc": auroc,
        "accuracy": acc,
        "tpr_sens": tpr,
        "fnr": fnr,
        "specificity": spec,
        "ece_10bin": ece,
    }


def group_conditional_conformal_eval(
    fold_list,
    alpha: float = 0.10,
    dataset: str = "",
) -> List[Dict[str, Any]]:
    """
    fold_list: list of (y_cal, p_cal, g_cal, y_te, p_te, g_te)
    Compares standard split conformal vs group-conditional conformal (fit per subgroup g inside cal split).
    """
    y_all, g_all = [], []
    cov_std, cov_grp = [], []
    sz_std, sz_grp = [], []

    for y_cal, p_cal, g_cal, y_te, p_te, g_te in fold_list:
        std_res = split_conformal_prediction(y_cal, p_cal, y_te, p_te, alpha=alpha)
        for yt, gt, ps in zip(y_te, g_te, std_res["prediction_sets"]):
            y_all.append(int(yt))
            g_all.append(str(gt))
            cov_std.append(int(yt in ps))
            sz_std.append(len(ps))

        # Group-conditional conformal: separate q_hat per group g
        for i in range(len(y_te)):
            gi = str(g_te[i])
            mask_g = (g_cal == gi)
            if mask_g.sum() >= 15:
                sub_res = split_conformal_prediction(y_cal[mask_g], p_cal[mask_g], y_te[i:i+1], p_te[i:i+1], alpha=alpha)
                ps_g = sub_res["prediction_sets"][0]
            else:
                ps_g = std_res["prediction_sets"][i]
            cov_grp.append(int(y_te[i] in ps_g))
            sz_grp.append(len(ps_g))

    y_arr = np.array(y_all)
    g_arr = np.array(g_all)
    c_std = np.array(cov_std)
    c_grp = np.array(cov_grp)
    s_std = np.array(sz_std)
    s_grp = np.array(sz_grp)

    out_rows = []
    for g_val in np.unique(g_arr):
        m = (g_arr == g_val)
        out_rows.append({
            "dataset": dataset,
            "subgroup": str(g_val),
            "n": int(m.sum()),
            "std_coverage": float(c_std[m].mean()),
            "std_defer_rate": float((s_std[m] != 1).mean()),
            "group_cond_coverage": float(c_grp[m].mean()),
            "group_cond_defer_rate": float((s_grp[m] != 1).mean()),
        })
    return out_rows


def run_fairness_audit(seed: int = 42):
    fair_rows = []
    mit_rows = []

    # 1. Tabular cohorts (Adult, Child, Toddler)
    for cohort in ["adult", "child", "toddler"]:
        df = load_tabular_with_meta(cohort)
        X = df[DEMO_COLS].values.astype(float)
        y = df["target"].values.astype(int)
        sex_lbl = df["sex_label"].values
        skf = StratifiedKFold(n_splits=5, shuffle=True, random_state=seed)
        rng = np.random.default_rng(seed)

        oof_p = np.zeros(len(y))
        folds_for_mit = []
        for tr_idx, te_idx in skf.split(X, y):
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
            oof_p[te_idx] = p_te
            folds_for_mit.append((y[cal_sub], p_cal, sex_lbl[cal_sub], y[te_idx], p_te, sex_lbl[te_idx]))

        # Sex subgroups
        for sv in ["Male", "Female"]:
            m = (sex_lbl == sv)
            fair_rows.append(subgroup_metrics(y[m], oof_p[m], "Sex", sv, f"Tabular_{cohort}"))

        # Age median split
        med_age = float(np.nanmedian(df["age"].values))
        age_grp = np.where(df["age"].fillna(med_age).values >= med_age, f">= {med_age:.1f}y", f"< {med_age:.1f}y")
        for ag in np.unique(age_grp):
            m = (age_grp == ag)
            fair_rows.append(subgroup_metrics(y[m], oof_p[m], "Age_Group", str(ag), f"Tabular_{cohort}"))

        # Major Ethnicity subgroups (n >= 25)
        eth_vals = df["ethnicity_clean"].values
        for ev, cnt in pd.Series(eth_vals).value_counts().items():
            if cnt >= 25:
                m = (eth_vals == ev)
                fair_rows.append(subgroup_metrics(y[m], oof_p[m], "Ethnicity", str(ev), f"Tabular_{cohort}"))

        mit_rows.extend(group_conditional_conformal_eval(folds_for_mit, alpha=0.10, dataset=f"Tabular_{cohort}"))

    # 2. ABIDE-I LOSO (N=854)
    cache = np.load(DATA_DIR / "abide_full_cache.npz", allow_pickle=True)
    mats = cache["matrices"]
    triu_idx = np.triu_indices(200, k=1)
    X_vec = np.array([m[triu_idx] for m in mats])
    y_ab = cache["target"].astype(int)
    sites = cache["site"]
    sex_ab_lbl = np.where(cache["sex"] == 1, "Male", "Female")
    age_ab = cache["age"].astype(float)
    age_ab_grp = np.where(age_ab < 12.0, "Child (<12y)", np.where(age_ab < 18.0, "Adolescent (12-18y)", "Adult (>=18y)"))

    oof_ab = np.zeros(len(y_ab))
    ab_folds_mit = []
    for held_site in np.unique(sites):
        te_mask = (sites == held_site)
        tr_mask = ~te_mask
        X_tr_h, cm = parametric_combat_fit(X_vec[tr_mask], sites[tr_mask], None)
        X_te_h = parametric_combat_transform(X_vec[te_mask], sites[te_mask], None, cm)
        y_tr_pool, y_te = y_ab[tr_mask], y_ab[te_mask]
        sex_tr_pool, sex_te = sex_ab_lbl[tr_mask], sex_ab_lbl[te_mask]

        rng = np.random.default_rng(seed)
        perm = rng.permutation(len(X_tr_h))
        n_cal = int(len(X_tr_h) * 0.20)
        cal_idx, fit_idx = perm[:n_cal], perm[n_cal:]

        sel = SelectKBest(score_func=f_classif, k=250)
        sc = StandardScaler()
        X_fit = sc.fit_transform(sel.fit_transform(X_tr_h[fit_idx], y_tr_pool[fit_idx]))
        X_cal = sc.transform(sel.transform(X_tr_h[cal_idx]))
        X_te = sc.transform(sel.transform(X_te_h))

        clf = LogisticRegression(C=0.1, max_iter=1000, random_state=seed)
        clf.fit(X_fit, y_tr_pool[fit_idx])
        p_cal = clf.predict_proba(X_cal)[:, 1]
        p_te = clf.predict_proba(X_te)[:, 1]
        oof_ab[te_mask] = p_te
        ab_folds_mit.append((y_tr_pool[cal_idx], p_cal, sex_tr_pool[cal_idx], y_te, p_te, sex_te))

    for sv in ["Male", "Female"]:
        m = (sex_ab_lbl == sv)
        fair_rows.append(subgroup_metrics(y_ab[m], oof_ab[m], "Sex", sv, "ABIDE_LOSO"))
    for ag in ["Child (<12y)", "Adolescent (12-18y)", "Adult (>=18y)"]:
        m = (age_ab_grp == ag)
        fair_rows.append(subgroup_metrics(y_ab[m], oof_ab[m], "Age_Group", ag, "ABIDE_LOSO"))

    # Site volume subgroup
    site_counts = pd.Series(sites).value_counts().to_dict()
    vol_grp = np.array(["Large Site (n>=50)" if site_counts[s] >= 50 else "Smaller Site (n<50)" for s in sites])
    for vg in ["Large Site (n>=50)", "Smaller Site (n<50)"]:
        m = (vol_grp == vg)
        fair_rows.append(subgroup_metrics(y_ab[m], oof_ab[m], "Site_Volume", vg, "ABIDE_LOSO"))

    mit_rows.extend(group_conditional_conformal_eval(ab_folds_mit, alpha=0.10, dataset="ABIDE_LOSO"))
    return fair_rows, mit_rows


def main():
    print("Running Script 04: Cross-Cohort Generalization & Subgroup Fairness...")
    cc_rows = run_cross_cohort_generalization(seed=42)
    fair_rows, mit_rows = run_fairness_audit(seed=42)

    pd.DataFrame(cc_rows).to_csv(OUT_DIR / "cross_cohort_generalization.csv", index=False)
    pd.DataFrame(fair_rows).to_csv(OUT_DIR / "fairness_audit_subgroups.csv", index=False)
    pd.DataFrame(mit_rows).to_csv(OUT_DIR / "fairness_mitigation.csv", index=False)

    out = {
        "cross_cohort_generalization": cc_rows,
        "fairness_subgroups": fair_rows,
        "fairness_mitigation": mit_rows,
        "note_on_missing_columns": "ABIDE-I phenotypic metadata (abide_full_phenotypic.csv) does not include an Ethnicity/Race column; ABIDE fairness audit evaluates Sex, Age_Group, and Site_Volume cleanly.",
    }
    with open(OUT_DIR / "generalization_and_fairness.json", "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2)

    print("\n--- Cross-Cohort Generalization (Sample) ---")
    for r in cc_rows:
        if r["feature_set"] != "Demographics_NoAge":
            print(f"  {r['source_cohort']:10s} -> {r['target_cohort']:10s} | {r['feature_set']:18s} | AUROC={r['auroc']:.4f}, Acc={r['accuracy']:.4f}")
    print("\n--- Sex Fairness & Mitigation ---")
    for r in mit_rows:
        print(f"  {r['dataset']:16s} | {r['subgroup']:6s} (n={r['n']}) | Std Cov={r['std_coverage']:.2%} -> GrpCond Cov={r['group_cond_coverage']:.2%} (defer {r['std_defer_rate']:.1%}->{r['group_cond_defer_rate']:.1%})")


if __name__ == "__main__":
    main()
