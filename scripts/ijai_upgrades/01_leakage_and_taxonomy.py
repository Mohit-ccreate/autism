"""
Upgrade Script 01: Leakage Ablation Matrix & Literature Taxonomy Audit
Saves:
  - results/ijai_upgrades/leakage_ablation_and_taxonomy.json
  - results/ijai_upgrades/leakage_ablation_tabular.csv
  - results/ijai_upgrades/leakage_ablation_abide.csv
  - results/ijai_upgrades/lit_taxonomy_summary.csv
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any, Dict, List

import lightgbm as lgb
import numpy as np
import pandas as pd
from scipy import stats
from sklearn.ensemble import RandomForestClassifier
from sklearn.feature_selection import SelectKBest, f_classif
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, balanced_accuracy_score, brier_score_loss, roc_auc_score
from sklearn.model_selection import StratifiedKFold
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

BASE_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = BASE_DIR / "data"
OUT_DIR = BASE_DIR / "results" / "ijai_upgrades"
OUT_DIR.mkdir(parents=True, exist_ok=True)

sys.path.insert(0, str(BASE_DIR / "src"))
from audit.revision_tautology_audit import DEMO_COLS, ITEM_COLS, RAW_FILES, load_raw_cohort
from train_abide import parametric_combat_fit, parametric_combat_transform


def clopper_pearson_ci(k: int, n: int, alpha: float = 0.05):
    if n == 0:
        return 0.0, 1.0
    lo = 0.0 if k == 0 else float(stats.beta.ppf(alpha / 2.0, k, n - k + 1))
    hi = 1.0 if k == n else float(stats.beta.ppf(1.0 - alpha / 2.0, k + 1, n - k))
    return lo, hi


def bootstrap_auc_ci(y_true: np.ndarray, y_prob: np.ndarray, n_boot: int = 1000, seed: int = 42):
    rng = np.random.default_rng(seed)
    n = len(y_true)
    aucs = []
    for _ in range(n_boot):
        idx = rng.integers(0, n, size=n)
        yt = y_true[idx]
        if len(np.unique(yt)) < 2:
            continue
        aucs.append(float(roc_auc_score(yt, y_prob[idx])))
    return float(np.percentile(aucs, 2.5)), float(np.percentile(aucs, 97.5))


def load_raw_no_global_impute(cohort: str) -> pd.DataFrame:
    """Load cohort while preserving raw NaN ages so in-fold imputation is strictly leak-free."""
    raw_path = RAW_FILES[cohort]
    df = pd.read_csv(raw_path)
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
        df["leakage_score"] = pd.to_numeric(df["leakage_score"], errors="coerce")
    else:
        df = df.rename(columns={
            "A1_Score": "A1", "A2_Score": "A2", "A3_Score": "A3", "A4_Score": "A4", "A5_Score": "A5",
            "A6_Score": "A6", "A7_Score": "A7", "A8_Score": "A8", "A9_Score": "A9", "A10_Score": "A10",
            "gender": "sex", "jundice": "jaundice", "austim": "family_asd",
            "Class/ASD": "target", "Class/ASD Traits ": "target"
        })
        for i in range(1, 11):
            df[f"A{i}"] = pd.to_numeric(df[f"A{i}"], errors="coerce").fillna(0).astype(int).clip(0, 1)
        df["leakage_score"] = pd.to_numeric(df["result"], errors="coerce") if "result" in df.columns else df[ITEM_COLS].sum(axis=1)
        df["target"] = df["target"].astype(str).str.strip().str.upper().map(lambda x: 1 if x in ["YES", "1", "TRUE"] else 0)
        df["age"] = pd.to_numeric(df["age"], errors="coerce")
        df["sex"] = df["sex"].astype(str).str.strip().str.lower().map({"m": 1, "male": 1, "f": 0, "female": 0}).fillna(0).astype(int)
        df["jaundice"] = df["jaundice"].astype(str).str.strip().str.lower().map({"yes": 1, "1": 1, "no": 0, "0": 0}).fillna(0).astype(int)
        df["family_asd"] = df["family_asd"].astype(str).str.strip().str.lower().map({"yes": 1, "1": 1, "no": 0, "0": 0}).fillna(0).astype(int)
    return df


def make_model(name: str, seed: int = 42):
    if name == "LR":
        return LogisticRegression(C=0.1, max_iter=1000, random_state=seed)
    if name == "RF":
        return RandomForestClassifier(n_estimators=200, max_depth=8, random_state=seed, n_jobs=-1)
    if name == "LGBM":
        return lgb.LGBMClassifier(n_estimators=100, learning_rate=0.05, num_leaves=15, random_state=seed, verbose=-1)
    raise ValueError(name)


def run_tabular_leakage_ablation(seed: int = 42) -> List[Dict[str, Any]]:
    rows = []
    cohorts = ["adult", "adolescent", "child", "toddler"]
    models = ["LR", "RF", "LGBM"]

    for cohort in cohorts:
        df_raw = load_raw_no_global_impute(cohort)
        n_missing_age = int(df_raw["age"].isna().sum())
        df_dedup = df_raw.drop_duplicates(subset=ITEM_COLS + ["age", "sex", "target"]).reset_index(drop=True)

        # Condition 1: Naive / Doubly-Leaked (TotalScore + Items + No dedup + Global scaling & naive oversampling before CV)
        cols_c1 = ["leakage_score"] + ITEM_COLS + DEMO_COLS
        X_raw_c1 = SimpleImputer(strategy="median").fit_transform(df_raw[cols_c1].values.astype(float))
        X_scaled_c1 = StandardScaler().fit_transform(X_raw_c1)
        y_raw_c1 = df_raw["target"].values.astype(int)
        # Global minority oversampling outside CV
        rng = np.random.default_rng(seed)
        c0 = np.where(y_raw_c1 == 0)[0]
        c1 = np.where(y_raw_c1 == 1)[0]
        if len(c0) < len(c1):
            extra = rng.choice(c0, size=len(c1) - len(c0), replace=True)
            keep_idx = np.concatenate([np.arange(len(y_raw_c1)), extra])
        else:
            extra = rng.choice(c1, size=len(c0) - len(c1), replace=True)
            keep_idx = np.concatenate([np.arange(len(y_raw_c1)), extra])
        X_bal_c1 = X_scaled_c1[keep_idx]
        y_bal_c1 = y_raw_c1[keep_idx]

        # Condition 2: Item-Only Tautology (Dedup, in-fold scaling/imputation, A1..A10 + Demographics)
        cols_c2 = ITEM_COLS + DEMO_COLS
        X_c2 = df_dedup[cols_c2].values.astype(float)
        y_c2 = df_dedup["target"].values.astype(int)

        # Condition 3: Strictly Leak-Free (Dedup, strictly in-fold imputer+scaler, Demographics only)
        cols_c3 = DEMO_COLS
        X_c3 = df_dedup[cols_c3].values.astype(float)
        y_c3 = df_dedup["target"].values.astype(int)

        skf = StratifiedKFold(n_splits=5, shuffle=True, random_state=seed)

        for model_name in models:
            # --- C1 ---
            oof_p1 = np.zeros(len(y_bal_c1))
            for tr, te in skf.split(X_bal_c1, y_bal_c1):
                clf = make_model(model_name, seed)
                clf.fit(X_bal_c1[tr], y_bal_c1[tr])
                oof_p1[te] = clf.predict_proba(X_bal_c1[te])[:, 1]
            pred1 = (oof_p1 >= 0.5).astype(int)
            rows.append({
                "cohort": cohort, "model": model_name, "condition": "C1_Leaky_Score_GlobalPrep_Oversampled",
                "n_eval": len(y_bal_c1), "n_missing_age_raw": n_missing_age,
                "auroc": float(roc_auc_score(y_bal_c1, oof_p1)),
                "auroc_ci_lo": bootstrap_auc_ci(y_bal_c1, oof_p1, 500, seed)[0],
                "auroc_ci_hi": bootstrap_auc_ci(y_bal_c1, oof_p1, 500, seed)[1],
                "acc": float(accuracy_score(y_bal_c1, pred1)),
                "bacc": float(balanced_accuracy_score(y_bal_c1, pred1)),
                "brier": float(brier_score_loss(y_bal_c1, oof_p1)),
            })

            # --- C2 & C3 (in-fold preprocessing) ---
            for cond_label, X_mat, y_vec in [
                ("C2_Items_Only_Tautology", X_c2, y_c2),
                ("C3_LeakFree_Demographics_Only", X_c3, y_c3),
            ]:
                oof_p = np.zeros(len(y_vec))
                for tr, te in skf.split(X_mat, y_vec):
                    pipe = Pipeline([
                        ("imp", SimpleImputer(strategy="median")),
                        ("sc", StandardScaler()),
                        ("clf", make_model(model_name, seed)),
                    ])
                    pipe.fit(X_mat[tr], y_vec[tr])
                    oof_p[te] = pipe.predict_proba(X_mat[te])[:, 1]
                pred = (oof_p >= 0.5).astype(int)
                lo, hi = bootstrap_auc_ci(y_vec, oof_p, 1000, seed)
                acc_lo, acc_hi = clopper_pearson_ci(int(np.sum(pred == y_vec)), len(y_vec))
                rows.append({
                    "cohort": cohort, "model": model_name, "condition": cond_label,
                    "n_eval": len(y_vec), "n_missing_age_raw": n_missing_age,
                    "auroc": float(roc_auc_score(y_vec, oof_p)),
                    "auroc_ci_lo": lo, "auroc_ci_hi": hi,
                    "acc": float(accuracy_score(y_vec, pred)),
                    "acc_ci_lo": acc_lo, "acc_ci_hi": acc_hi,
                    "bacc": float(balanced_accuracy_score(y_vec, pred)),
                    "brier": float(brier_score_loss(y_vec, oof_p)),
                })

    return rows


def run_tabular_leakage_ablation_5seed(seeds: List[int] = [42, 43, 44, 45, 46]) -> List[Dict[str, Any]]:
    """5-seed (25 folds) tabular leakage ablation matching benchmark_leaderboard.json protocol."""
    rows = []
    for cohort in ["adult", "adolescent", "child", "toddler"]:
        df_raw = load_raw_no_global_impute(cohort)
        df_dedup = df_raw.drop_duplicates(subset=ITEM_COLS + ["age", "sex", "target"]).reset_index(drop=True)

        cols_c1 = ["leakage_score"] + ITEM_COLS + DEMO_COLS
        X_raw_c1 = SimpleImputer(strategy="median").fit_transform(df_raw[cols_c1].values.astype(float))
        X_scaled_c1 = StandardScaler().fit_transform(X_raw_c1)
        y_raw_c1 = df_raw["target"].values.astype(int)
        rng = np.random.default_rng(seeds[0])
        c0 = np.where(y_raw_c1 == 0)[0]
        c1 = np.where(y_raw_c1 == 1)[0]
        extra = rng.choice(c0 if len(c0) < len(c1) else c1, size=abs(len(c1) - len(c0)), replace=True)
        keep_idx = np.concatenate([np.arange(len(y_raw_c1)), extra])
        X_bal_c1, y_bal_c1 = X_scaled_c1[keep_idx], y_raw_c1[keep_idx]

        X_c2, y_c2 = df_dedup[ITEM_COLS + DEMO_COLS].values.astype(float), df_dedup["target"].values.astype(int)
        X_c3, y_c3 = df_dedup[DEMO_COLS].values.astype(float), df_dedup["target"].values.astype(int)

        for cond_label, X_mat, y_vec, pre_scaled in [
            ("C1_Leaky_Score_GlobalPrep_Oversampled", X_bal_c1, y_bal_c1, True),
            ("C2_Items_Only_Tautology", X_c2, y_c2, False),
            ("C3_LeakFree_Demographics_Only", X_c3, y_c3, False),
        ]:
            all_y, all_p = [], []
            for s in seeds:
                skf = StratifiedKFold(n_splits=5, shuffle=True, random_state=s)
                oof = np.zeros(len(y_vec))
                for tr, te in skf.split(X_mat, y_vec):
                    if pre_scaled:
                        clf = make_model("LR", s)
                        clf.fit(X_mat[tr], y_vec[tr])
                        oof[te] = clf.predict_proba(X_mat[te])[:, 1]
                    else:
                        pipe = Pipeline([
                            ("imp", SimpleImputer(strategy="median")),
                            ("sc", StandardScaler()),
                            ("clf", make_model("LR", s)),
                        ])
                        pipe.fit(X_mat[tr], y_vec[tr])
                        oof[te] = pipe.predict_proba(X_mat[te])[:, 1]
                all_y.extend(y_vec.tolist())
                all_p.extend(oof.tolist())
            ya, pa = np.array(all_y), np.array(all_p)
            pred = (pa >= 0.5).astype(int)
            lo, hi = bootstrap_auc_ci(ya, pa, 1000, seeds[0])
            rows.append({
                "cohort": cohort, "model": "LR", "condition": cond_label,
                "n_eval_unique": int(len(y_vec)), "n_pooled_5seed": int(len(ya)),
                "auroc": float(roc_auc_score(ya, pa)), "auroc_ci_lo": lo, "auroc_ci_hi": hi,
                "acc": float(accuracy_score(ya, pred)), "bacc": float(balanced_accuracy_score(ya, pred)),
                "brier": float(brier_score_loss(ya, pa)),
            })
    return rows


def run_abide_leakage_ablation(seed: int = 42, k_features: int = 250) -> List[Dict[str, Any]]:
    cache = np.load(DATA_DIR / "abide_full_cache.npz", allow_pickle=True)
    mats = cache["matrices"]
    triu_idx = np.triu_indices(200, k=1)
    X_vec = np.array([m[triu_idx] for m in mats])
    y = cache["target"].astype(int)
    sites = cache["site"]
    unique_sites = np.unique(sites)

    rows = []
    # Condition A1: Fully Leaked Random CV (Global ComBat + Global SelectKBest + Global Scaler BEFORE CV)
    X_global_harm, _ = parametric_combat_fit(X_vec, sites, None)
    sel_global = SelectKBest(score_func=f_classif, k=k_features)
    X_global_s = StandardScaler().fit_transform(sel_global.fit_transform(X_global_harm, y))

    skf = StratifiedKFold(n_splits=5, shuffle=True, random_state=seed)
    p_a1 = np.zeros(len(y))
    for tr, te in skf.split(X_global_s, y):
        clf = LogisticRegression(C=0.1, max_iter=1000, random_state=seed)
        clf.fit(X_global_s[tr], y[tr])
        p_a1[te] = clf.predict_proba(X_global_s[te])[:, 1]

    # Condition A2: In-Fold Preprocessing Random CV (Site split leakage only; ComBat/SelectKBest/Scaler inside fold)
    p_a2 = np.zeros(len(y))
    for tr, te in skf.split(X_vec, y):
        X_tr_h, cmodel = parametric_combat_fit(X_vec[tr], sites[tr], None)
        # Note: in Random CV test subjects share sites with training fold
        X_te_h = parametric_combat_transform(X_vec[te], sites[te], None, cmodel)
        sel = SelectKBest(score_func=f_classif, k=k_features)
        sc = StandardScaler()
        X_tr_s = sc.fit_transform(sel.fit_transform(X_tr_h, y[tr]))
        X_te_s = sc.transform(sel.transform(X_te_h))
        clf = LogisticRegression(C=0.1, max_iter=1000, random_state=seed)
        clf.fit(X_tr_s, y[tr])
        p_a2[te] = clf.predict_proba(X_te_s)[:, 1]

    # Condition A3: Strict 20-Site LOSO (In-fold ComBat + SelectKBest + Scaler, unseen test site)
    p_a3 = np.zeros(len(y))
    for s in unique_sites:
        te_mask = (sites == s)
        tr_mask = ~te_mask
        X_tr_h, cmodel = parametric_combat_fit(X_vec[tr_mask], sites[tr_mask], None)
        X_te_h = parametric_combat_transform(X_vec[te_mask], sites[te_mask], None, cmodel)
        sel = SelectKBest(score_func=f_classif, k=k_features)
        sc = StandardScaler()
        X_tr_s = sc.fit_transform(sel.fit_transform(X_tr_h, y[tr_mask]))
        X_te_s = sc.transform(sel.transform(X_te_h))
        clf = LogisticRegression(C=0.1, max_iter=1000, random_state=seed)
        clf.fit(X_tr_s, y[tr_mask])
        p_a3[te_mask] = clf.predict_proba(X_te_s)[:, 1]

    for label, probs in [
        ("A1_Leaky_GlobalPrep_RandomCV", p_a1),
        ("A2_InFoldPrep_RandomCV", p_a2),
        ("A3_Strict_20Site_LOSO", p_a3),
    ]:
        preds = (probs >= 0.5).astype(int)
        auc_lo, auc_hi = bootstrap_auc_ci(y, probs, 1000, seed)
        acc_lo, acc_hi = clopper_pearson_ci(int(np.sum(preds == y)), len(y))
        rows.append({
            "condition": label,
            "n": len(y),
            "auroc": float(roc_auc_score(y, probs)),
            "auroc_ci_lo": auc_lo, "auroc_ci_hi": auc_hi,
            "acc": float(accuracy_score(y, preds)),
            "acc_ci_lo": acc_lo, "acc_ci_hi": acc_hi,
            "bacc": float(balanced_accuracy_score(y, preds)),
            "brier": float(brier_score_loss(y, probs)),
        })
    return rows


def summarize_literature_taxonomy() -> Dict[str, Any]:
    df = pd.read_csv(BASE_DIR / "docs" / "lit_audit_template.csv")
    df["domain"] = df["dataset"].apply(lambda s: "Neuroimaging" if "ABIDE" in str(s) else "Tabular")

    def summarize_subset(sub: pd.DataFrame) -> Dict[str, Any]:
        n = len(sub)
        return {
            "n_studies": int(n),
            "target_tautology_Y": int((sub["leaking_features"] == "Y").sum()),
            "global_preprocessing_N": int((sub["preprocessing_fit_in_fold"] == "N").sum()),
            "global_preprocessing_unclear": int((sub["preprocessing_fit_in_fold"] == "unclear").sum()),
            "random_split": int((sub["split_type"] == "random").sum()),
            "site_or_subject_split": int(sub["split_type"].isin(["site-wise", "subject-wise"]).sum()),
            "no_calibration_N": int((sub["calibration_reported"] == "N").sum()),
            "no_uncertainty_N": int((sub["uncertainty_reported"] == "N").sum()),
            "no_external_validation_N": int((sub["external_validation"] == "N").sum()),
            "harmonization_none": int((sub["harmonization"] == "none").sum()),
            "verified_fulltext_checkN": int(((sub["evidence_level"] == "full_text") & (sub["needs_human_check"] == "N")).sum()),
            "needs_human_check_Y": int((sub["needs_human_check"] == "Y").sum()),
            "abstract_only": int((sub["evidence_level"] == "abstract_only").sum()),
        }

    summary = {
        "overall": summarize_subset(df),
        "tabular": summarize_subset(df[df["domain"] == "Tabular"]),
        "neuroimaging": summarize_subset(df[df["domain"] == "Neuroimaging"]),
    }

    tax_rows = []
    for grp, d in summary.items():
        row = {"group": grp}
        row.update(d)
        tax_rows.append(row)
    pd.DataFrame(tax_rows).to_csv(OUT_DIR / "lit_taxonomy_summary.csv", index=False)
    return summary


def main():
    print("Running Script 01: Leakage Ablation & Literature Taxonomy...")
    tab_rows = run_tabular_leakage_ablation(seed=42)
    tab_rows_5seed = run_tabular_leakage_ablation_5seed(seeds=[42, 43, 44, 45, 46])
    abide_rows = run_abide_leakage_ablation(seed=42, k_features=250)
    lit_summary = summarize_literature_taxonomy()

    pd.DataFrame(tab_rows).to_csv(OUT_DIR / "leakage_ablation_tabular.csv", index=False)
    pd.DataFrame(tab_rows_5seed).to_csv(OUT_DIR / "leakage_ablation_tabular_5seed.csv", index=False)
    pd.DataFrame(abide_rows).to_csv(OUT_DIR / "leakage_ablation_abide.csv", index=False)

    out = {
        "tabular_ablation": tab_rows,
        "tabular_ablation_5seed": tab_rows_5seed,
        "abide_ablation": abide_rows,
        "literature_taxonomy": lit_summary,
    }
    with open(OUT_DIR / "leakage_ablation_and_taxonomy.json", "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2)

    print("\n--- Tabular 5-Seed LR Leakage Ablation ---")
    for r in tab_rows_5seed:
        print(f"  {r['cohort']:10s} | {r['condition']:36s} | N_u={r['n_eval_unique']:4d} | AUROC={r['auroc']:.4f} [{r['auroc_ci_lo']:.4f},{r['auroc_ci_hi']:.4f}] | Acc={r['acc']*100:.2f}% | Brier={r['brier']:.4f}")

    print("\n--- ABIDE Leakage Ablation ---")
    for r in abide_rows:
        print(f"  {r['condition']:32s} | AUROC={r['auroc']:.4f} [{r['auroc_ci_lo']:.4f}, {r['auroc_ci_hi']:.4f}] | Acc={r['acc']:.4f}")
    print("\n--- Literature Taxonomy (N=33) ---")
    print("  Overall:", lit_summary["overall"])
    print("  Tabular:", lit_summary["tabular"])
    print("  Neuroimaging:", lit_summary["neuroimaging"])
    print("[OK] Saved outputs to", OUT_DIR)


if __name__ == "__main__":
    main()
