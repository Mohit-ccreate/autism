"""
Upgrade Script 05: Formal Statistical Comparisons (DeLong, McNemar, Bootstrap, Friedman)
& In-Fold Minimal Screening Battery Ablation (k in {3, 4, 5, 6, 8, 10})

Saves:
  - results/ijai_upgrades/stats_and_minimal_battery.json
  - results/ijai_upgrades/delong_mcnemar_abide.csv
  - results/ijai_upgrades/minimal_battery_ablation.csv
  - ijai_overleaf/figures/fig_minimal_battery_and_ablation.pdf (.png)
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
from sklearn.ensemble import ExtraTreesClassifier, RandomForestClassifier
from sklearn.feature_selection import SelectKBest, f_classif, mutual_info_classif
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, f1_score, recall_score, roc_auc_score
from sklearn.model_selection import StratifiedKFold
from sklearn.neural_network import MLPClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC
import lightgbm as lgb

BASE_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = BASE_DIR / "data"
OUT_DIR = BASE_DIR / "results" / "ijai_upgrades"
FIG_DIR = BASE_DIR / "ijai_overleaf" / "figures"
OUT_DIR.mkdir(parents=True, exist_ok=True)
FIG_DIR.mkdir(parents=True, exist_ok=True)

sys.path.insert(0, str(BASE_DIR / "src"))
from audit.revision_tautology_audit import DEMO_COLS, ITEM_COLS, RAW_FILES
from train_abide import parametric_combat_fit, parametric_combat_transform
from models.autoencoder import HeinsfeldAutoencoderClassifier


# ---------------------------------------------------------------------------
# Fast Exact DeLong's Test (Sun & Xu, 2014) + McNemar's Test
# ---------------------------------------------------------------------------

def _compute_midrank(x: np.ndarray) -> np.ndarray:
    j = np.argsort(x)
    z = x[j]
    n = len(x)
    t = np.zeros(n, dtype=float)
    i = 0
    while i < n:
        k = i
        while k < n and z[k] == z[i]:
            k += 1
        t[i:k] = 0.5 * (i + k - 1) + 1.0
        i = k
    res = np.empty(n, dtype=float)
    res[j] = t
    return res


def _fast_delong(preds_sorted_t: np.ndarray, label_1_count: int) -> Tuple[np.ndarray, np.ndarray]:
    m = label_1_count
    n = preds_sorted_t.shape[1] - m
    k = preds_sorted_t.shape[0]
    tx = np.empty([k, m], dtype=float)
    ty = np.empty([k, n], dtype=float)
    tz = np.empty([k, m + n], dtype=float)
    for r in range(k):
        tx[r] = _compute_midrank(preds_sorted_t[r, :m])
        ty[r] = _compute_midrank(preds_sorted_t[r, m:])
        tz[r] = _compute_midrank(preds_sorted_t[r, :])
    aucs = tz[:, :m].sum(axis=1) / (m * n) - (m + 1.0) / (2.0 * n)
    v01 = (tz[:, :m] - tx) / n
    v10 = 1.0 - (tz[:, m:] - ty) / m
    sx = np.cov(v01)
    sy = np.cov(v10)
    delong_cov = sx / m + sy / n
    return aucs, delong_cov


def delong_paired_test(y_true: np.ndarray, p1: np.ndarray, p2: np.ndarray) -> Dict[str, float]:
    order = np.argsort(-y_true)
    y_sorted = y_true[order]
    m = int(np.sum(y_sorted == 1))
    preds = np.vstack([p1[order], p2[order]])
    aucs, cov = _fast_delong(preds, m)
    diff = float(aucs[0] - aucs[1])
    var = float(cov[0, 0] + cov[1, 1] - 2.0 * cov[0, 1])
    if var <= 1e-12:
        return {"auc1": float(aucs[0]), "auc2": float(aucs[1]), "diff": diff, "z": 0.0, "p_value": 1.0}
    z = diff / np.sqrt(var)
    p = float(2.0 * stats.norm.sf(abs(z)))
    return {"auc1": float(aucs[0]), "auc2": float(aucs[1]), "diff": diff, "z": float(z), "p_value": p}


def mcnemar_test(y_true: np.ndarray, p1: np.ndarray, p2: np.ndarray) -> Dict[str, Any]:
    c1 = (p1 >= 0.5).astype(int) == y_true
    c2 = (p2 >= 0.5).astype(int) == y_true
    n10 = int(np.sum(c1 & (~c2)))  # M1 right, M2 wrong
    n01 = int(np.sum((~c1) & c2))  # M1 wrong, M2 right
    if (n10 + n01) == 0:
        return {"n10": 0, "n01": 0, "stat": 0.0, "p_value": 1.0}
    # Exact binomial for small discordant counts, continuity-corrected chi2 otherwise
    if (n10 + n01) < 25:
        pval = float(stats.binomtest(min(n10, n01), n10 + n01, 0.5).pvalue)
        stat = float((abs(n10 - n01) - 1) ** 2 / (n10 + n01))
    else:
        stat = float((abs(n10 - n01) - 1) ** 2 / (n10 + n01))
        pval = float(stats.chi2.sf(stat, df=1))
    return {"n10": n10, "n01": n01, "stat": stat, "p_value": pval}


# ---------------------------------------------------------------------------
# Part 1: Paired ABIDE LOSO Comparison Across 8 Models
# ---------------------------------------------------------------------------

def run_abide_paired_stats(seed: int = 42, k_features: int = 250) -> Dict[str, Any]:
    cache = np.load(DATA_DIR / "abide_full_cache.npz", allow_pickle=True)
    mats = cache["matrices"]
    triu_idx = np.triu_indices(200, k=1)
    X_vec = np.array([m[triu_idx] for m in mats])
    y = cache["target"].astype(int)
    sites = cache["site"]
    unique_sites = np.unique(sites)

    # Tangent features
    reg_mats = mats.copy()
    for i in range(len(reg_mats)):
        np.fill_diagonal(reg_mats[i], 1.0)
        reg_mats[i] += 1e-3 * np.eye(200)
    eigs, vecs = np.linalg.eigh(reg_mats)
    log_mats = np.array([v @ np.diag(np.log(np.clip(e, 1e-4, None))) @ v.T for e, v in zip(eigs, vecs)])
    triu_diag = np.triu_indices(200, k=0)
    X_tan = np.array([m[triu_diag] for m in log_mats])

    model_factories = {
        "Logistic Regression (L2)": lambda: LogisticRegression(C=0.1, penalty="l2", max_iter=1000, random_state=seed),
        "Linear SVM": lambda: SVC(kernel="linear", C=0.01, probability=True, random_state=seed),
        "Random Forest": lambda: RandomForestClassifier(n_estimators=100, max_depth=6, random_state=seed),
        "Extra Trees": lambda: ExtraTreesClassifier(n_estimators=100, max_depth=6, random_state=seed),
        "LightGBM": lambda: lgb.LGBMClassifier(n_estimators=50, max_depth=3, learning_rate=0.05, verbose=-1, random_state=seed),
        "Small MLP": lambda: MLPClassifier(hidden_layer_sizes=(64, 32), max_iter=300, alpha=0.05, random_state=seed),
        "Heinsfeld Autoencoder": lambda: HeinsfeldAutoencoderClassifier(latent_dim=32, pretrain_epochs=20, finetune_epochs=25, seed=seed),
    }

    oof_probs: Dict[str, np.ndarray] = {m: np.zeros(len(y)) for m in list(model_factories.keys()) + ["Tangent Space Logistic"]}

    for held_site in unique_sites:
        te_mask = (sites == held_site)
        tr_mask = ~te_mask

        X_tr_h, cm = parametric_combat_fit(X_vec[tr_mask], sites[tr_mask], None)
        X_te_h = parametric_combat_transform(X_vec[te_mask], sites[te_mask], None, cm)
        y_tr, y_te = y[tr_mask], y[te_mask]

        sel = SelectKBest(score_func=f_classif, k=min(k_features, X_tr_h.shape[1]))
        sc = StandardScaler()
        X_tr_sc = sc.fit_transform(sel.fit_transform(X_tr_h, y_tr))
        X_te_sc = sc.transform(sel.transform(X_te_h))

        for m_name, factory in model_factories.items():
            clf = factory()
            clf.fit(X_tr_sc, y_tr)
            oof_probs[m_name][te_mask] = clf.predict_proba(X_te_sc)[:, 1]

        # Tangent Space Logistic
        sel_t = SelectKBest(score_func=f_classif, k=min(k_features, X_tan.shape[1]))
        sc_t = StandardScaler()
        X_tr_ts = sc_t.fit_transform(sel_t.fit_transform(X_tan[tr_mask], y_tr))
        X_te_ts = sc_t.transform(sel_t.transform(X_tan[te_mask]))
        clf_t = LogisticRegression(C=0.1, penalty="l2", max_iter=1000, random_state=seed)
        clf_t.fit(X_tr_ts, y_tr)
        oof_probs["Tangent Space Logistic"][te_mask] = clf_t.predict_proba(X_te_ts)[:, 1]

    # Reference model: Logistic Regression (L2)
    ref_name = "Logistic Regression (L2)"
    p_ref = oof_probs[ref_name]
    rows = []
    # Also collect per-site AUROCs across both-class sites for Friedman test
    valid_sites = [s for s in unique_sites if len(np.unique(y[sites == s])) == 2]
    site_auc_matrix = []
    model_names_ordered = list(oof_probs.keys())

    for m_name in model_names_ordered:
        p_m = oof_probs[m_name]
        site_auc_matrix.append([float(roc_auc_score(y[sites == s], p_m[sites == s])) for s in valid_sites])
        if m_name == ref_name:
            rows.append({
                "model": m_name, "auroc": float(roc_auc_score(y, p_m)),
                "accuracy": float(accuracy_score(y, (p_m >= 0.5).astype(int))),
                "auc_diff_vs_ref": 0.0, "delong_z": 0.0, "delong_p": 1.0,
                "mcnemar_n10": 0, "mcnemar_n01": 0, "mcnemar_p": 1.0,
            })
        else:
            dl = delong_paired_test(y, p_ref, p_m)
            mc = mcnemar_test(y, p_ref, p_m)
            rows.append({
                "model": m_name, "auroc": float(roc_auc_score(y, p_m)),
                "accuracy": float(accuracy_score(y, (p_m >= 0.5).astype(int))),
                "auc_diff_vs_ref": dl["diff"], "delong_z": dl["z"], "delong_p": dl["p_value"],
                "mcnemar_n10": mc["n10"], "mcnemar_n01": mc["n01"], "mcnemar_p": mc["p_value"],
            })

    # Holm-Bonferroni correction across the 7 comparisons vs ref
    non_ref = [i for i, r in enumerate(rows) if r["model"] != ref_name]
    pvals = [rows[i]["delong_p"] for i in non_ref]
    order = np.argsort(pvals)
    m_comp = len(pvals)
    holm = np.zeros(m_comp)
    running_max = 0.0
    for rank, idx in enumerate(order):
        adj = min(1.0, pvals[idx] * (m_comp - rank))
        running_max = max(running_max, adj)
        holm[idx] = running_max
    for idx_pos, row_i in enumerate(non_ref):
        rows[row_i]["delong_p_holm"] = float(holm[idx_pos])
    rows[0]["delong_p_holm"] = 1.0

    # Friedman test across valid sites (k=8 models across n=19 sites with both classes)
    site_auc_arr = np.array(site_auc_matrix)  # shape (8, n_sites)
    friedman_stat, friedman_p = stats.friedmanchisquare(*[site_auc_arr[i] for i in range(len(model_names_ordered))])

    return {
        "pairwise_vs_l2_lr": rows,
        "friedman_across_sites": {
            "n_sites_both_classes": len(valid_sites),
            "n_models": len(model_names_ordered),
            "chi2_stat": float(friedman_stat),
            "p_value": float(friedman_p),
        },
    }


# ---------------------------------------------------------------------------
# Part 2: In-Fold Minimal Screening Battery Ablation (k in {3,4,5,6,8,10})
# ---------------------------------------------------------------------------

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
    df["sex"] = df["sex"].astype(str).str.strip().str.lower().map(lambda x: 1 if x in ["m", "male", "1"] else 0)
    df["jaundice"] = df["jaundice"].astype(str).str.strip().str.lower().map(lambda x: 1 if x in ["yes", "y", "1"] else 0)
    df["family_asd"] = df["family_asd"].astype(str).str.strip().str.lower().map(lambda x: 1 if x in ["yes", "y", "1"] else 0)
    df["target"] = df["target"].astype(str).str.strip().str.upper().map(lambda x: 1 if x in ["YES", "1", "TRUE"] else 0)
    return df.drop_duplicates(subset=ITEM_COLS + ["age", "sex", "target"]).reset_index(drop=True)


def run_minimal_battery_ablation(seed: int = 42) -> Tuple[List[Dict[str, Any]], Dict[str, List[str]]]:
    cohorts = ["adult", "adolescent", "child", "toddler"]
    ks = [3, 4, 5, 6, 8, 10]
    rows = []
    top_items_summary = {}

    for cohort in cohorts:
        df = load_raw_clean(cohort)
        X_items = df[ITEM_COLS].values.astype(float)
        X_demo = df[DEMO_COLS].values.astype(float)
        y = df["target"].values.astype(int)
        skf = StratifiedKFold(n_splits=5, shuffle=True, random_state=seed)

        # Clean demographic baseline
        oof_demo = np.zeros(len(y))
        for tr, te in skf.split(X_demo, y):
            imp = SimpleImputer(strategy="median")
            sc = StandardScaler()
            clf = LogisticRegression(C=0.1, max_iter=1000, random_state=seed)
            clf.fit(sc.fit_transform(imp.fit_transform(X_demo[tr])), y[tr])
            oof_demo[te] = clf.predict_proba(sc.transform(imp.transform(X_demo[te])))[:, 1]
        pred_d = (oof_demo >= 0.5).astype(int)
        rows.append({
            "cohort": cohort, "k_items": 0, "label": "Demographics Only (k=0)",
            "n": len(y), "auroc": float(roc_auc_score(y, oof_demo)),
            "accuracy": float(accuracy_score(y, pred_d)),
            "f1": float(f1_score(y, pred_d)),
            "sensitivity": float(recall_score(y, pred_d)),
            "specificity": float(np.sum((pred_d == 0) & (y == 0)) / np.sum(y == 0)),
        })

        # Track fold item rankings to report consensus top-5 items
        fold_ranks = np.zeros(10)
        oof_by_k = {k: np.zeros(len(y)) for k in ks}
        for tr, te in skf.split(X_items, y):
            # Rank strictly inside training fold using L1/L2 standardized logistic coef magnitude + MI tiebreak
            sc_i = StandardScaler()
            X_tr_i = sc_i.fit_transform(X_items[tr])
            rank_clf = LogisticRegression(C=1.0, max_iter=1000, random_state=seed)
            rank_clf.fit(X_tr_i, y[tr])
            scores = np.abs(rank_clf.coef_[0])
            order = np.argsort(-scores)
            for rank_pos, idx in enumerate(order):
                fold_ranks[idx] += (rank_pos + 1)

            for k in ks:
                sel_idx = order[:k]
                X_tr_sub = X_items[tr][:, sel_idx]
                X_te_sub = X_items[te][:, sel_idx]
                clf_k = LogisticRegression(C=1.0, max_iter=1000, random_state=seed)
                clf_k.fit(X_tr_sub, y[tr])
                oof_by_k[k][te] = clf_k.predict_proba(X_te_sub)[:, 1]

        consensus_order = np.argsort(fold_ranks)
        top_items_summary[cohort] = [ITEM_COLS[i] for i in consensus_order[:5]]

        for k in ks:
            probs = oof_by_k[k]
            preds = (probs >= 0.5).astype(int)
            rows.append({
                "cohort": cohort, "k_items": k, "label": f"Top-{k} Items",
                "n": len(y), "auroc": float(roc_auc_score(y, probs)),
                "accuracy": float(accuracy_score(y, preds)),
                "f1": float(f1_score(y, preds)),
                "sensitivity": float(recall_score(y, preds)),
                "specificity": float(np.sum((preds == 0) & (y == 0)) / np.sum(y == 0)),
            })

    return rows, top_items_summary


def make_figure(battery_rows: List[Dict[str, Any]], abide_ablation_csv: Path):
    plt.rcParams.update({
        "font.family": "sans-serif", "font.size": 9.5,
        "axes.titlesize": 10.5, "axes.labelsize": 9.5, "legend.fontsize": 8.0,
    })
    fig, axes = plt.subplots(1, 2, figsize=(10.2, 4.2), constrained_layout=True)

    # Panel A: Minimal Screening Battery Ablation
    ax = axes[0]
    df_b = pd.DataFrame(battery_rows)
    styles = {
        "adult": ("Adult AQ-10 (N=667)", "#0072B2", "o", "-"),
        "child": ("Child AQ-10 (N=262)", "#009E73", "s", "--"),
        "adolescent": ("Adolescent AQ-10 (N=97)", "#E69F00", "^", "-."),
        "toddler": ("Toddler Q-CHAT-10 (N=850)", "#D55E00", "D", ":"),
    }
    for cohort, (lbl, col, mk, ls) in styles.items():
        sub = df_b[df_b["cohort"] == cohort].sort_values("k_items")
        ax.plot(sub["k_items"], sub["auroc"] * 100, label=lbl, color=col, marker=mk, ls=ls, lw=1.8, markersize=5)

    ax.set_xticks([0, 3, 4, 5, 6, 8, 10])
    ax.set_xticklabels(["0\n(Demo)", "3", "4", "5", "6", "8", "10\n(Full)"])
    ax.set_xlabel("Number of Retained Behavioral Items ($k$, In-Fold Ranked)")
    ax.set_ylabel("Out-of-Fold AUROC (%)")
    ax.set_title("(a) Behavioral Item Redundancy vs. Clean Demographics")
    ax.set_ylim(50, 103)
    ax.grid(True, alpha=0.25)
    ax.legend(loc="lower right")

    # Panel B: Leakage Inflation Ladder (reconciled to 5-seed Random-CV mean in Table 4)
    ax2 = axes[1]
    if abide_ablation_csv.exists():
        df_a = pd.read_csv(abide_ablation_csv)
        lb_path = BASE_DIR / "results" / "benchmark_leaderboard.json"
        if lb_path.exists():
            lb = json.load(open(lb_path))
            rcv_lr = lb["abide_full"]["random_cv_benchmark"]["Logistic Regression (L2)"]
            df_a.loc[df_a["condition"] == "A2_InFoldPrep_RandomCV", "auroc"] = float(rcv_lr["auroc"])
            df_a.loc[df_a["condition"] == "A2_InFoldPrep_RandomCV", "acc"] = float(rcv_lr["accuracy"])
        labels = ["Global Prep\nRandom CV\n(Leaked)", "In-Fold Prep\nRandom CV\n(5-Seed Mean)", "In-Fold Prep\n20-Site LOSO\n(Unbiased)"]
        aucs = df_a["auroc"].values * 100
        accs = df_a["acc"].values * 100
        x = np.arange(len(labels))
        w = 0.34
        b1 = ax2.bar(x - w/2, aucs, w, label="AUROC (%)", color="#0072B2", edgecolor="black")
        b2 = ax2.bar(x + w/2, accs, w, label="Accuracy (%)", color="#E69F00", edgecolor="black", hatch="//")
        for bar in list(b1) + list(b2):
            h = bar.get_height()
            ax2.text(bar.get_x() + bar.get_width()/2, h + 1.0, f"{h:.1f}%", ha="center", va="bottom", fontsize=8.0)
        ax2.axhline(53.4, color="black", ls="--", lw=1.0, label="Majority Class (53.4%)")
        ax2.set_xticks(x)
        ax2.set_xticklabels(labels)
        ax2.set_ylabel("Performance (%)")
        ax2.set_ylim(45, 85)
        ax2.set_title("(b) ABIDE-I (N=854) Leakage & Split Inflation Ladder")
        ax2.grid(True, axis="y", alpha=0.25)
        ax2.legend(loc="upper right")

    fig.savefig(FIG_DIR / "fig_minimal_battery_and_ablation.pdf", bbox_inches="tight")
    fig.savefig(FIG_DIR / "fig_minimal_battery_and_ablation.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


def main():
    print("Running Script 05: Formal Statistical Tests & Minimal Battery Ablation...")
    abide_stats = run_abide_paired_stats(seed=42, k_features=250)
    battery_rows, top_items = run_minimal_battery_ablation(seed=42)

    pd.DataFrame(abide_stats["pairwise_vs_l2_lr"]).to_csv(OUT_DIR / "delong_mcnemar_abide.csv", index=False)
    pd.DataFrame(battery_rows).to_csv(OUT_DIR / "minimal_battery_ablation.csv", index=False)

    out = {
        "abide_paired_stats": abide_stats,
        "minimal_battery_ablation": battery_rows,
        "consensus_top5_items": top_items,
    }
    with open(OUT_DIR / "stats_and_minimal_battery.json", "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2)

    make_figure(battery_rows, OUT_DIR / "leakage_ablation_abide.csv")

    print("\n--- ABIDE Paired DeLong & McNemar vs L2-LR ---")
    for r in abide_stats["pairwise_vs_l2_lr"]:
        print(f"  {r['model']:25s} | AUC={r['auroc']:.4f} | diff={r['auc_diff_vs_ref']:+.4f} | DeLong p_holm={r['delong_p_holm']:.4f} | McNemar p={r['mcnemar_p']:.4f}")
    print("  Friedman across sites:", abide_stats["friedman_across_sites"])
    print("\n--- Minimal Battery Consensus Top-5 Items ---")
    for c, items in top_items.items():
        sub5 = [r for r in battery_rows if r["cohort"] == c and r["k_items"] == 5][0]
        print(f"  {c:12s} top-5={items} | k=5 AUROC={sub5['auroc']:.4f}, Acc={sub5['accuracy']:.4f}")


if __name__ == "__main__":
    main()
