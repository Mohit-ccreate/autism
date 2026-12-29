from pathlib import Path

# ==============================================================================
# Update response_to_reviewers.md
# ==============================================================================
resp_md = Path("final_overleaf/response_to_reviewers.md")
content_md = resp_md.read_text(encoding="utf-8")

# Let's inspect the exact master table section in markdown
table_md = """## Master Table of Numbers Reconciled Since Initial Manuscript

As mandated by scientific transparency standards, Table~\\ref{tab:audit_deltas} itemizes every numeric value that was updated or reconciled during this revision pass. Every value traces directly to `results/paper_facts.json` and reproducible evaluation scripts.

| Metric / Parameter | Submitted Draft | Camera-Ready Revision | 95% Confidence Interval / p-value | Scientific Cause & Resolution | Manuscript Location |
|---|---|---|---|---|---|
| **Site Decoding Accuracy** | 64.87% | **64.87% to 75.76%** (Reported across configurations; in-fold deconfounded: **73.54%**) | Deconfounded: [70.61%, 76.46%]; Raw: [72.95%, 78.69%]; Majority-site base rate: 19.91% | Evaluated multi-configuration probe table across feature dimensions ($k=200, 500$) and in-fold confound regression. Noted that selecting $k, C$ on evaluation folds is an optimistic estimate. | Abstract, Section 4.2, Table 4 |
| **ComBat Paired Difference ($\\Delta$)** | +0.0156 | **+0.0096** | 95% CI: [$-0.0071, 0.0260$], Holm $p = 1.0000$ | Resolved label ordering alignment in paired bootstrap test. Conclusion unchanged: CI spans zero. | Section 4.3 |
| **Permutation Test $p$-Value** | Reported as $p < 0.0001$ or $0.0000$ | **$p = 0.00010$** ($1.0 \\times 10^{-4}$) | $B = 10{,}000$ within-site permutations; 0 exceedances | Enforced finite-sample resolution limit rule $p = (1+\\text{count})/(1+B)$ (Phipson & Smyth 2010). Verified against saved null array. | Abstract, Section 4.1 |
| **Adult Clean AUROC** | 0.5910 (text) / 0.5801 (table) | **0.5801** | 95% CI: [0.5581, 0.6017] | Unified 3-seed TI evaluation and 5-seed benchmark CV into ONE 5-seed run. Absolute drop: $\\Delta = 0.4199$. | Section 3.4, Table 3 |
| **Adult Tautology Index (TI)** | 0.818 | **0.8398** | 95% CI: [0.7967, 0.8839] | Recomputed from unified clean AUROC. | Section 3.4, Table 3 |
| **Adolescent Clean AUROC** | 0.4846 (text) / 0.5180 (table) | **0.5180** | 95% CI: [0.4484, 0.5901] | Recomputed from unified 5-seed run. | Section 3.4, Table 3 |
| **Adolescent Tautology Index (TI)** | 1.031 (raw) / 1.000 (clip) | **0.9637** | 95% CI: [0.8621, 1.0692] | Clean AUROC rose above 0.50, bringing raw TI below 1.0. | Section 3.4, Table 3 |
| **Child Clean AUROC** | 0.4460 (text) / 0.4473 (table) | **0.4473** | 95% CI: [0.4022, 0.4907] | Recomputed from unified 5-seed run. Below 0.50 chance. | Section 3.4, Table 3 |
| **Child Tautology Index (TI)** | 1.108 (raw) / 1.000 (clip) | **1.1054** (raw) / **1.0000** (clip) | 95% CI: [1.0441, 1.1682] | Clean AUROC $< 0.50$ produces raw $\\text{TI} > 1.0$ due to denominator instability; explicitly flagged. | Section 3.4, Table 3 |
| **Toddler Clean AUROC** | 0.5558 (text) / 0.5527 (table) | **0.5527** | 95% CI: [0.5337, 0.5714] | Recomputed from unified 5-seed run. Absolute drop: $\\Delta = 0.4473$. | Section 3.4, Table 3 |
| **Toddler Tautology Index (TI)** | 0.888 | **0.8946** | 95% CI: [0.8576, 0.9322] | Recomputed from unified clean AUROC. | Section 3.4, Table 3 |
| **LR Items Accuracy Range** | 99.4%–100.0% | **95.55%–100.00%** | Adolescent 5$\\times$10 CV: 95.55% [84.21, 100.00] | Corrected range to explicitly incorporate Adolescent cohort. | Section 1, Section 3.1 |
| **Child Cutoff Rule Accuracy** | 99.98% | **100.00%** | 262 of 262 cases (0 discordant) | Deduplicated cohort ($N=262$) has zero discordant cases at $\\tau=7$. | Section 3.1, Table 1 |
| **Table 2 Threshold Sweep ($\\tau=4..8$)** | Adult $\\tau=5$: 77.36%, $\\tau=8$: 91.45% | **Adult $\\tau=4$: 58.47%, $\\tau=5$: 77.36%, $\\tau=6$: 89.66%, $\\tau=7$: 100.00%, $\\tau=8$: 91.45%** | Complete sweep across $\\tau \\in \\{4 \\dots 8\\}$ across 4 cohorts | Recomputed exact concordance metrics on clean data ($N=667, 97, 262, 850$). Confirmed reviewed Table IV values were mathematically correct (an intermediate draft had ingested an ad-hoc formula). Clarified Toddler $\\tau=4$ represents score $> 3$ (100% concordance) vs clinical cutoff $\\ge 3$ (89.76% concordance). | Section 3.1, Table 2 |
| **Table 3 Standard CV Scheme** | Repeated $5 \\times 10$ Stratified CV (Adult: $94.27 \\pm 2.38\\%$) | Single 5-Fold Stratified CV (Adult: **97.15%**) | Adult: 97.15%, Adol: 91.75%, Child: 98.47%, Toddler: 100.00% | Evaluated a single 5-fold split (`StratifiedKFold(n_splits=5)`) to directly match `StratifiedGroupKFold(n_splits=5)`. Clarified in caption and text. | Section 3.2, Table 3 |
| **Baseline Connectome AUROCs** | Heinsfeld AE: 0.6820; Linear SVM: 0.6765 | **Heinsfeld AE: 0.6820; Linear SVM: 0.6765** | Heinsfeld AE: [0.6453, 0.7181]; Linear SVM: [0.6397, 0.7133] | Confirmed from `results/benchmark_leaderboard.json` that reviewed draft values were correct; 0.6774 was an unharmonized ComBat baseline and 0.6482 was an earlier transcription typo. | Section 4.1 |
| **Meta-Audit Publication Years** | 2017–2025 | **2013–2026** | 33 audited papers | Confirmed from `docs/lit_audit_template.csv` (Nielsen et al. 2013 to Ben Ammar & Karamti 2026, Bai et al. 2026, Onyango et al. 2026). | Abstract, Section 6.1 |
| **Multi-Site Demographic Ledger (Table 5)** | N=854, ASD=398, Control=456; ASD rate 25.0%--64.2% (med 48.0%) | **N=854, ASD=398, Control=456** | Pooled balanced accuracy: **61.59%** (unweighted mean of sens 59.80% and spec 63.38%) | Corrected an earlier draft typo where N summed to 856 and ASD/Control summed to 404/452; confirmed exact sums and balanced accuracy from source data. | Section 4.2, Table 5 |
| **Conformal Prediction LOSO Under-Coverage** | Characterized as "valid coverage" | **87.00% [84.55%, 89.19%]** | Nominal 90.00% coverage; shortfall of ~3 percentage points | Explicitly acknowledged as under-coverage due to cross-site exchangeability violations. Documented exact code protocol ($N_{\\text{cal}} \\approx 136$--169 per fold, aggregated $N=2{,}732$) and that wide per-site CIs at small $n$ reflect binomial sampling uncertainty rather than evidence of validity. | Abstract, Section 5.1, Section 5.2, Conclusion |
"""

import re
content_md_updated = re.sub(
    r"## Master Table of Numbers Reconciled Since Initial Manuscript.*?\n\n---",
    lambda m: table_md + "\n\n---",
    content_md,
    flags=re.DOTALL
)

resp_md.write_text(content_md_updated, encoding="utf-8")
print("Updated response_to_reviewers.md master table!")

# ==============================================================================
# Update response_to_reviewers.tex
# ==============================================================================
resp_tex = Path("final_overleaf/response_to_reviewers.tex")
content_tex = resp_tex.read_text(encoding="utf-8")

# Let's inspect where the table is in response_to_reviewers.tex
table_tex = r"""\section*{Master Table of Numbers Reconciled Since Initial Manuscript}
\label{sec:master_table}

As mandated by scientific transparency standards, Table~\ref{tab:audit_deltas} itemizes every numeric value that was updated or reconciled during this revision pass. Every value traces directly to \texttt{results/paper_facts.json} and reproducible evaluation scripts.

\begin{table}[h!]
\centering
\caption{Comprehensive ledger of numbers reconciled between the submitted draft and camera-ready revision.}
\label{tab:audit_deltas}
\footnotesize
\resizebox{\textwidth}{!}{%
\begin{tabular}{lccccp{5.5cm}c}
\toprule
\textbf{Metric / Parameter} & \textbf{Submitted} & \textbf{Camera-Ready} & \textbf{95\% CI / $p$-value} & \textbf{Scientific Cause \& Resolution} & \textbf{Location} \\
\midrule
Site Decoding Accuracy & 64.87\% & \textbf{64.87\% to 75.76\%} & [70.61\%, 76.46\%] (deconf) & Multi-config probe ($k=200, 500$; deconfounded: 73.54\%; base rate: 19.91\%). Optimistic fold selection noted. & Sec. 4.2, Tab. 4 \\
ComBat Difference ($\Delta$) & +0.0156 & \textbf{+0.0096} & [$-0.0071, 0.0260$], $p=1.0$ & Resolved label alignment in paired bootstrap test; CI spans zero. & Sec. 4.3 \\
Permutation $p$-Value & $<0.0001$ & \textbf{$p = 0.00010$} & $B=10{,}000$; 0 exceedances & Enforced exact rule $p=(1+\text{count})/(1+B)$ (Phipson \& Smyth 2010). & Sec. 4.1 \\
Adult Clean AUROC & 0.5910 / 0.5801 & \textbf{0.5801} & [0.5581, 0.6017] & Unified 3-seed TI and 5-seed benchmark CV into single 5-seed run. & Sec. 3.4, Tab. 3 \\
Adult Tautology Index & 0.818 & \textbf{0.8398} & [0.7967, 0.8839] & Recomputed from unified clean AUROC ($\Delta = 0.4199$). & Sec. 3.4, Tab. 3 \\
Adolescent Clean AUROC & 0.4846 / 0.5180 & \textbf{0.5180} & [0.4484, 0.5901] & Recomputed from unified 5-seed run. & Sec. 3.4, Tab. 3 \\
Adolescent Tautology Index & 1.031 & \textbf{0.9637} & [0.8621, 1.0692] & Clean AUROC rose above 0.50, bringing raw TI below 1.0. & Sec. 3.4, Tab. 3 \\
Child Clean AUROC & 0.4460 / 0.4473 & \textbf{0.4473} & [0.4022, 0.4907] & Recomputed from unified 5-seed run (below 0.50 chance). & Sec. 3.4, Tab. 3 \\
Child Tautology Index & 1.108 & \textbf{1.1054 / 1.0000} & [1.0441, 1.1682] & Clean AUROC $<0.50$ produces raw $\text{TI}>1.0$; explicitly flagged. & Sec. 3.4, Tab. 3 \\
Toddler Clean AUROC & 0.5558 / 0.5527 & \textbf{0.5527} & [0.5337, 0.5714] & Recomputed from unified 5-seed run ($\Delta = 0.4473$). & Sec. 3.4, Tab. 3 \\
Toddler Tautology Index & 0.888 & \textbf{0.8946} & [0.8576, 0.9322] & Recomputed from unified clean AUROC. & Sec. 3.4, Tab. 3 \\
LR Items Accuracy Range & 99.4\%--100.0\% & \textbf{95.55\%--100.00\%} & Adolescent: 95.55\% & Corrected range to explicitly incorporate Adolescent cohort. & Sec. 1, Sec. 3.1 \\
Child Cutoff Rule Acc. & 99.98\% & \textbf{100.00\%} & 262 / 262 cases & Deduplicated cohort ($N=262$) has 0 discordant cases at $\tau=7$. & Sec. 3.1, Tab. 1 \\
Table 2 Threshold Sweep & Ad: 77.4\%, 91.5\% & \textbf{58.5\%, 77.4\%, 89.7\%, 100\%, 91.5\%} & Sweep $\tau \in \{4 \dots 8\}$ & Recomputed on clean data; confirmed reviewed Table IV values correct. Toddler $\tau=4$ is score $>3$. & Sec. 3.1, Tab. 2 \\
Table 3 CV Protocol & $5 \times 10$ CV (94.27\%) & \textbf{Single 5-Fold (97.15\%)} & Ad: 97.15\%, Adol: 91.75\% & Single 5-fold split directly matches StratifiedGroupKFold(n=5). Labeled in text. & Sec. 3.2, Tab. 3 \\
Baseline Connectome AUROC & Heinsfeld: 0.6820; SVM: 0.6765 & \textbf{Heinsfeld: 0.6820; SVM: 0.6765} & AE: [0.6453, 0.7181]; SVM: [0.6397, 0.7133] & Verified from benchmark\_leaderboard.json; 0.6774 was unharmonized ComBat baseline; 0.6482 typo. & Sec. 4.1 \\
Meta-Audit Years & 2017--2025 & \textbf{2013--2026} & 33 audited papers & Verified from lit\_audit\_template.csv (Nielsen 2013 to Ben Ammar 2026). & Sec. 6.1 \\
Site Ledger (Table 5) & N=854; ASD=398 & \textbf{N=854; ASD=398, Con=456} & Pooled Bal. Acc: \textbf{61.59\%} & Fixed typo (N=856); confirmed within-site ASD range 25.0\%--64.2\% (med 48.0\%). & Sec. 4.2, Tab. 5 \\
Conformal LOSO Coverage & ``Valid coverage'' & \textbf{87.00\% [84.55\%, 89.19\%]} & Nominal 90.00\% coverage & Explicitly acknowledged under-coverage (~3\% shortfall) due to site exchangeability violation. & Sec. 5.1, Sec. 5.2 \\
\bottomrule
\end{tabular}
}
\end{table}"""

content_tex_updated = re.sub(
    r"\\section\*?\{Master Table of Numbers Reconciled Since Initial Manuscript\}.*?\\end\{table\}",
    lambda m: table_tex,
    content_tex,
    flags=re.DOTALL
)

resp_tex.write_text(content_tex_updated, encoding="utf-8")
print("Updated response_to_reviewers.tex master table!")
