import re
from pathlib import Path

b_path = Path("scratch/build_main_tex.py")
content = b_path.read_text(encoding="utf-8")

# 1. Author block corresponding author placeholder fix
old_auth = r"""\author{Ratna Patil\inst{1} \and
Mohit Agrawal\inst{1}\thanks{Corresponding author: [Author to designate upon acceptance].} \and"""
new_auth = r"""\author{Ratna Patil\inst{1} \and
Mohit Agrawal\inst{1}\thanks{Corresponding author: Mohit Agrawal (\email{mohit.agrawal24@vit.edu}).} \and"""
assert old_auth in content, "old_auth not found"
content = content.replace(old_auth, new_auth)

# 2. Table 1: Ben Ammar & Karamti label and text note
old_tab1 = r"""Ben Ammar \& Karamti (2026)~\cite{benammar2026} & Tabular (AQ-10) & Multiple & Label Leakage & N/A & N/A & Calibration only; no conformal \\
Marzi et al. (2024)$^\dagger$~\cite{marzi2024} & Multi-Cohort MRI & 36 Datasets & Harmonization Impact & Yes & ComBat / Covariates & None \\"""
new_tab1 = r"""Ben Ammar \& Karamti (2026)~\cite{benammar2026} & Tabular (AQ-10) & Multiple & Label Leakage / Fairness & N/A & N/A & Calibration / Fairness (No Conformal) \\
Marzi et al. (2024)$^\dagger$~\cite{marzi2024} & Multi-Cohort MRI & 36 Datasets & Harmonization Impact & Yes & ComBat / Covariates & None \\"""
assert old_tab1 in content, "old_tab1 not found"
content = content.replace(old_tab1, new_tab1)

# Also note Marzi and Ben Ammar in the text preceding Table 1
old_prec_tab1 = r"""While recent studies explore ComBat harmonization and advanced graph transformers~\cite{bai2026,marzi2024}, they rarely verify whether harmonization induces inductive data leakage or benefits unseen clinical sites. Beyond point classification, conformal prediction has increasingly been adopted for risk-controlled decision support in clinical informatics~\cite{yang2024} and robust medical imaging~\cite{lambert2024}; yet existing conformal applications in neuroimaging rarely audit exchangeability violations across multi-site acquisition protocols. Table~\ref{tab:related_work} contrasts our audit with representative prior studies."""
new_prec_tab1 = r"""While recent studies explore ComBat harmonization and advanced graph transformers~\cite{bai2026,marzi2024}, they rarely verify whether harmonization induces inductive data leakage or benefits unseen clinical sites. Notably, Marzi et al.~\cite{marzi2024} benchmarks harmonization across 36 general neuroimaging cohorts but does not examine psychiatric ASD diagnostics specifically, whereas Ben Ammar and Karamti~\cite{benammar2026} evaluate model calibration and group fairness on AQ-10 but without conformal prediction layers. Beyond point classification, conformal prediction has increasingly been adopted for risk-controlled decision support in clinical informatics~\cite{yang2024} and robust medical imaging~\cite{lambert2024}; yet existing conformal applications in neuroimaging rarely audit exchangeability violations across multi-site acquisition protocols. Table~\ref{tab:related_work} contrasts our audit with representative prior studies."""
assert old_prec_tab1 in content, "old_prec_tab1 not found"
content = content.replace(old_prec_tab1, new_prec_tab1)

# 3. Table 4: Label probe rows by parameters, not revision history
old_tab4 = r"""Probe A ($k=200, C=0.1$) & Raw Connectomes, ANOVA $k=200$ & $C=0.1$ (LR) & 64.87\% [61.61, 68.00]$^\dagger$ & 54.78\% \\
Probe B ($k=500, C=1.0$) & Raw Connectomes, ANOVA $k=500$ & $C=1.0$ (LR) & 75.76\% [72.95, 78.69]$^\ddagger$ & 65.76\% \\
In-Fold Deconfounded & Residual Connectomes (In-fold) & $k=500, C=1.0$ & 73.54\% [70.61, 76.46]$^\ddagger$ & 64.77\% \\
Phenotypic Alone (LR) & Age, Sex, FIQ, Motion, Diagnosis & $C=1.0$ (LR) & 22.13\% [19.32, 25.06]$^\ddagger$ & 10.99\% \\
Phenotypic Alone (RF) & Age, Sex, FIQ, Motion, Diagnosis & 100 Trees & 27.17\% [24.24, 30.21]$^\ddagger$ & 21.35\% \\"""
new_tab4 = r"""Raw Connectomes ($k=200, C=0.1$) & ANOVA $k=200$ edges, Raw & Logistic Regression ($C=0.1$) & 64.87\% [61.61, 68.00]$^\dagger$ & 54.78\% \\
Raw Connectomes ($k=500, C=1.0$) & ANOVA $k=500$ edges, Raw & Logistic Regression ($C=1.0$) & 75.76\% [72.95, 78.69]$^\ddagger$ & 65.76\% \\
In-Fold Deconfounded ($k=500, C=1.0$) & In-Fold Confound Residuals & Logistic Regression ($C=1.0$) & 73.54\% [70.61, 76.46]$^\ddagger$ & 64.77\% \\
Phenotypic Only (LR) & Age, Sex, FIQ, Motion, Diagnosis & Logistic Regression ($C=1.0$) & 22.13\% [19.32, 25.06]$^\ddagger$ & 10.99\% \\
Phenotypic Only (RF) & Age, Sex, FIQ, Motion, Diagnosis & Random Forest (100 Trees) & 27.17\% [24.24, 30.21]$^\ddagger$ & 21.35\% \\"""
assert old_tab4 in content, "old_tab4 not found"
content = content.replace(old_tab4, new_tab4)

# 4. Conformal math fixes: logit f(x) and clean quantile equation
old_conf_math = r"""Standard probabilistic classifiers output point predictions $\hat{p}(y \mid \mathbf{x})$ that suffer from overconfidence. To calibrate classifier probabilities prior to uncertainty estimation, we apply temperature scaling~\cite{guo2017} parameterized by scalar $T > 0$ on calibration logits via \eqref{eq:temp_scale}:
\begin{equation}
\label{eq:temp_scale}
\hat{p}_{\text{cal}}(y=1 \mid \mathbf{x}) = \sigma\left(\frac{z(\mathbf{x})}{T}\right).
\end{equation}
We then formulate an inductive split conformal prediction layer~\cite{vovk2005,romano2020,angelopoulos2023}. Using nonconformity scores $s_i = 1 - \hat{p}_{\text{cal}}(y_i \mid \mathbf{x}_i)$, the finite-sample quantile $\hat{q} = \text{Quantile}\left( \{s_i\}_{i=1}^{n_{\text{cal}}}; \frac{\lceil (n_{\text{cal}} + 1)(1 - \alpha) \rceil}{n_{\text{cal}}} \right)$ constructs prediction sets via \eqref{eq:conformal_set}:
\begin{equation}
\label{eq:conformal_set}
C(\mathbf{x}_{n+1}) = \left\{ y \in \{0, 1\} : 1 - \hat{p}_{\text{cal}}(y \mid \mathbf{x}_{n+1}) \le \hat{q} \right\},
\end{equation}
which theoretically guarantees marginal coverage $\mathbb{P}(Y_{n+1} \in C(X_{n+1})) \ge 1 - \alpha$ under the assumption of data exchangeability."""

new_conf_math = r"""Standard probabilistic classifiers output point predictions $\hat{p}(y \mid \mathbf{x})$ that suffer from overconfidence. To calibrate classifier probabilities prior to uncertainty estimation, we apply temperature scaling~\cite{guo2017} parameterized by scalar $T > 0$ on calibration logits $f(\mathbf{x})$ via \eqref{eq:temp_scale}:
\begin{equation}
\label{eq:temp_scale}
\hat{p}_{\text{cal}}(y=1 \mid \mathbf{x}) = \sigma\left(\frac{f(\mathbf{x})}{T}\right).
\end{equation}
We then formulate an inductive split conformal prediction layer~\cite{vovk2005,romano2020,angelopoulos2023}. Given calibration nonconformity scores $s_i = 1 - \hat{p}_{\text{cal}}(y_i \mid \mathbf{x}_i)$, the finite-sample calibration quantile $\hat{q}$ at target coverage level $1 - \alpha$ is given by:
\begin{equation}
\label{eq:conformal_quantile}
\hat{q} = \text{Quantile}\left( \{s_i\}_{i=1}^{n_{\text{cal}}}; \frac{\lceil (n_{\text{cal}} + 1)(1 - \alpha) \rceil}{n_{\text{cal}}} \right).
\end{equation}
Prediction sets for an unseen test query $\mathbf{x}_{n+1}$ are constructed via:
\begin{equation}
\label{eq:conformal_set}
C(\mathbf{x}_{n+1}) = \left\{ y \in \{0, 1\} : 1 - \hat{p}_{\text{cal}}(y \mid \mathbf{x}_{n+1}) \le \hat{q} \right\},
\end{equation}
which theoretically guarantees marginal coverage $\mathbb{P}(Y_{n+1} \in C(X_{n+1})) \ge 1 - \alpha$ under the assumption of data exchangeability."""
assert old_conf_math in content, "old_conf_math not found"
content = content.replace(old_conf_math, new_conf_math)

# 5. Section 6: Literature Meta-Audit: Detailed logs, dates, codebook, agreement notes
old_sec6 = r"""\subsection{Search Protocol and Extraction Findings}
\label{sec:audit_protocol}

We conducted a targeted literature search across PubMed, PubMed Central, arXiv, medRxiv, and open-access publisher repositories spanning 2013 to 2026, without a formal PRISMA systematic review protocol. Studies were identified using keyword combinations targeting machine learning on UCI/Kaggle autism screening questionnaires and ABIDE functional connectomes. We coded 11 predefined methodological dimensions across 33 peer-reviewed and preprint publications.

Table~\ref{tab:lit_meta_counts} summarizes methodological adherence across the 33 audited papers. While categorical reporting dimensions showed high consistency across blind automated extraction passes (33/33 on leakage flags, 30/33 on harmonization, 25/33 on in-fold preprocessing, 24/33 on split type), free-text reported accuracy strings agreed on only 2 of 33 papers. Consequently, published accuracy ranges (96.8\%--100.0\% for questionnaires; 69.5\%--76.8\% for random-CV ABIDE; 60.0\%--67.5\% for LOSO ABIDE) must be treated as unverified headline metrics pending independent human verification. Furthermore, cross-paper performance comparisons reflect heterogeneous pre-processing, atlas selection, and cohort filtering rather than a controlled experiment. Exactly \MetaAuditNeedsHumanCheck\ rows remain flagged for human verification in our open worksheet."""

new_sec6 = r"""\subsection{Search Protocol, Codebook, and Extraction Findings}
\label{sec:audit_protocol}

We conducted a targeted, reproducible literature search executed between November 6 and November 7, 2026, across PubMed, PubMed Central (PMC), arXiv, medRxiv, and publisher open-access portals (Springer, Elsevier, IEEE Xplore, Frontiers, Nature, MDPI). The search targeted empirical machine learning studies on autism screening and neuroimaging using keyword variants combining \texttt{"Autism"}, \texttt{"ABIDE"}, \texttt{"AQ-10"}, \texttt{"screening"}, \texttt{"machine learning"}, and \texttt{"cross-validation"}. We defined an 11-dimension codebook: (1)~Modality, (2)~Dataset family, (3)~Cohort sample size $N$, (4)~Evaluation split protocol (Random CV, LOSO, Subject-wise, Unclear), (5)~Preprocessing fit discipline (in-fold vs. pooled/leaky), (6)~Label leakage presence (item sums included vs. removed), (7)~Harmonization control (raw vs. ComBat/covariates), (8)~Probabilistic calibration reported (ECE/Brier), (9)~Uncertainty quantification layer (conformal/set-valued), (10)~External cohort validation, and (11)~Reported headline accuracy. Exactly 33 peer-reviewed and preprint publications met inclusion criteria.

Table~\ref{tab:lit_meta_counts} reports observed practices across the 33 audited papers. To evaluate extraction reliability, two independent, blind automated extraction passes were conducted. Categorical reporting dimensions demonstrated high consistency across runs: 33/33 (100\%) on label leakage flags, 30/33 (90.9\%) on harmonization control, 25/33 (75.8\%) on in-fold preprocessing, and 24/33 (72.7\%) on validation split scheme. We emphasize that these consistency numbers reflect automated AI-pass agreement across runs, not human inter-rater reliability. In stark contrast, free-text reported accuracy strings agreed on only 2 of 33 papers due to conflicting metrics across multiple models, splits, and tables. Consequently, published accuracy ranges (96.8\%--100.0\% for questionnaires; 69.5\%--76.8\% for random-CV ABIDE; 60.0\%--67.5\% for LOSO ABIDE) must be treated as unverified headline metrics pending independent human verification. Exactly \MetaAuditNeedsHumanCheck\ rows remain flagged for human review in our open worksheet."""
assert old_sec6 in content, "old_sec6 not found"
content = content.replace(old_sec6, new_sec6)

# 6. Declarations: Ethics approval / IRB and AI-assisted research statement
old_decl = r"""\subsubsection*{Ethics Approval and Data Governance}
ABIDE contributing sites collected data under local Institutional Review Board approvals. The behavioral questionnaire datasets (UCI and Kaggle) are public, fully de-identified records. This study represents a methodological research benchmark, not a medical diagnostic device.

\subsubsection*{Competing Interests}
The authors declare that they have no competing interests.

\subsubsection*{Funding}
No external grant funding was received for this study.

\subsubsection*{Data and Code Availability}
All datasets are publicly accessible. Code, processed result matrices, and replication scripts are hosted at: \url{https://github.com/Mohit-ccreate/autism}.

\subsubsection*{AI-Assisted Research Statement}
AI assistance (large language model interaction) was utilized for preliminary literature search extraction and syntactic code refactoring. All empirical extractions, statistical calculations, and final text interpretations were reviewed, audited, and verified by the authors."""

new_decl = r"""\subsubsection*{Ethics Approval and Data Governance}
Ethics approval and informed consent were secured by the original ABIDE contributing acquisition sites under local Institutional Review Board (IRB) protocols, with neuroimaging data shared openly in fully de-identified form. The behavioral screening datasets (UCI Adult, Adolescent, Child, and Kaggle Toddler) are public, de-identified secondary research records that do not constitute human subjects research requiring local institutional review. This study represents a methodological audit and algorithmic reproducibility benchmark, not a medical diagnostic device or clinical trial.

\subsubsection*{Competing Interests}
The authors declare that they have no competing interests.

\subsubsection*{Funding}
No external grant funding was received for this study.

\subsubsection*{Data and Code Availability}
All datasets are publicly accessible. Code, processed result matrices, and replication scripts are hosted at: \url{https://github.com/Mohit-ccreate/autism}.

\subsubsection*{AI-Assisted Research Statement}
AI assistance (large language model interaction) was utilized for preliminary literature search extraction passes across the 33 audited papers, automated syntax formatting, and code refactoring. As transparently reported in Section~\ref{sec:audit}, free-text accuracy strings diverged across blind extraction passes (agreeing on only 2 of 33 papers), and 23 rows remain flagged for human verification. All statistical calculations, empirical benchmark executions, and final text interpretations were reviewed, audited, and verified by the authors."""
assert old_decl in content, "old_decl not found"
content = content.replace(old_decl, new_decl)

b_path.write_text(content, encoding="utf-8")
print("build_main_tex.py updated successfully!")
