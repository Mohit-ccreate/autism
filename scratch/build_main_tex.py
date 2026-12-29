# Python script to build the complete, updated main.tex for Springer LNCS ICICC-2027

tex_content = r'''% ICICC-2027 Camera-Ready Submission (Springer LNCS Format)
% Overleaf-ready: strictly pdfLaTeX compatible, standard TeX Live packages.
\documentclass[runningheads]{llncs}

% -----------------------------------------------------------------------
% Standard Packages (Supported natively on Overleaf / TeX Live)
% -----------------------------------------------------------------------
\usepackage[utf8]{inputenc}
\usepackage[T1]{fontenc}
\usepackage{newtxtext}
\usepackage[varvw]{newtxmath}
\usepackage{amsmath,amsfonts}
\usepackage{graphicx}
\usepackage{booktabs}
\usepackage{microtype}
\usepackage{url}
\usepackage[hidelinks]{hyperref}
\usepackage{tikz}
\usetikzlibrary{shapes.geometric,arrows.meta,positioning,calc}

% Include verified empirical macros
\input{numbers.tex}

% -----------------------------------------------------------------------
% Document Metadata
% -----------------------------------------------------------------------
\begin{document}

\title{A Methodological Audit and Reproducible Benchmark of Machine Learning for Autism Screening: Behavioral Tautologies, Scanner Generalization, and Uncertainty-Aware Decision Support}

\titlerunning{Methodological Audit and Benchmark of ASD Machine Learning}

\author{Ratna Patil\inst{1} \and
Mohit Agrawal\inst{1}\thanks{Corresponding author: Mohit Agrawal (\email{mohit.agrawal24@vit.edu}).} \and
Tanay Agrawal\inst{1} \and
Ayush Bagde\inst{1} \and
Shreyash Bhandare\inst{1} \and
Vibhav Bagade\inst{1}}

\authorrunning{R. Patil et al.}

\institute{Department of Artificial Intelligence \& Data Science, \\
Vishwakarma Institute of Technology, Pune 411037, India \\
\email{\{ratna.patil, mohit.agrawal24, tanay.agrawal24, ayush.bagde24, shreyash.bhandare24, vibhav.bagade24\}@vit.edu}}

\maketitle

% -----------------------------------------------------------------------
% Abstract (150-250 words, empirical metrics, no citations, abbreviations defined)
% -----------------------------------------------------------------------
\begin{abstract}
Diagnostic latency in Autism Spectrum Disorder (ASD) often spans several years, motivating extensive research into machine learning (ML) screening using brief questionnaires and resting-state functional magnetic resonance imaging (rs-fMRI). However, published literature exhibits critical methodological vulnerabilities that inflate performance claims. We present an empirical, leakage-focused audit and reproducible benchmark across four public questionnaire cohorts ($N = \RetainedTotalCount$ unique records) and the full multi-site Autism Brain Imaging Data Exchange (ABIDE-I) cohort ($N = \AbideTotalSubjects$, 20 site identifiers across 17 physical acquisition sites). First, widely reported near-perfect questionnaire classification reflects a behavioral tautology: target labels in public repositories are deterministic functions of item response sums ($\sum_{i=1}^{10} A_i \ge \tau$, \ConcordancePct\% concordance), rendering complex classifiers redundant over simple threshold rules while demographics-only Area Under the Receiver Operating Characteristic (AUROC) drops to near chance (0.447--0.580). Second, under Leave-One-Site-Out (LOSO) cross-validation, connectome models achieve AUROCs of 0.61--0.70 across eight model families, with logistic regression reaching \LosoHeadlineAcc\% accuracy (\LosoHeadlineAUROC\ AUROC, permutation $p = \PermutationP$). Connectomes decode acquisition center with 65--76\% accuracy depending on probe configuration (against a \AbideMajorityBaseRate\% majority-site base rate), yet pooled cross-validation yields no detectable gap over honest LOSO ($\Delta = \GeneralizationGap$), and ComBat harmonization yields no statistically detectable out-of-site gain ($\Delta = \CombatDelta$, Holm $p = \CombatHolmP$). Third, inductive split conformal prediction at nominal 90\% coverage yields 87.00\% marginal coverage under LOSO---falling approximately 3 percentage points short, consistent with exchangeability violations under inter-scanner distribution shift. We release full code, tests, and reproducibility specifications.

\keywords{Autism Spectrum Disorder \and Machine Learning \and Behavioral Screening \and Multi-Site fMRI \and Conformal Prediction \and Reproducibility Audit.}
\end{abstract}

% -----------------------------------------------------------------------
% Section 1: Introduction
% -----------------------------------------------------------------------
\section{Introduction}
\label{sec:intro}

Autism Spectrum Disorder (ASD) is a complex neurodevelopmental condition characterized by persistent challenges in social communication, reciprocal interaction, and restricted, repetitive patterns of behavior~\cite{maenner2023}. Timely diagnosis enables early behavioral and developmental interventions, yet clinical diagnostic pathways face severe bottleneck constraints. Diagnostic latency frequently exceeds 24 to 36 months between initial parental concern and specialized multidisciplinary evaluation. Consequently, automated screening tools have emerged as an active translational priority~\cite{reilly2025}.

Computational investigations have predominantly converged upon two distinct data modalities: (i) brief parent- or self-report screening questionnaires, notably the 10-item Autism Spectrum Quotient (AQ-10) and Quantitative Checklist for Autism in Toddlers (Q-CHAT-10)~\cite{allison2012,thabtah2018ijmi}; and (ii) resting-state functional magnetic resonance imaging (rs-fMRI) connectomes aggregated across multi-site international consortia such as the Autism Brain Imaging Data Exchange (ABIDE)~\cite{di2014}. A vast body of literature reports classification accuracies exceeding 98\% on questionnaire datasets~\cite{raj2020} and 70--80\% on resting-state fMRI connectomes~\cite{heinsfeld2018,eslami2019,kan2022bnt}.

Despite these promising headline metrics, independent clinical translation remains virtually nonexistent~\cite{reilly2025}. Methodological investigations across computational medicine indicate that pervasive evaluation flaws---specifically feature leakage, circular target definition, confound exploitation, and inadequate out-of-distribution validation---frequently produce inflated, non-reproducible scientific claims~\cite{kapoor2023,kapoor2024}. In this work, we conduct an end-to-end methodological audit and reproducible benchmark evaluating autism screening pipelines (Fig.~\ref{fig:pipeline}). We summarize our core contributions as follows:
\begin{enumerate}
    \item \textbf{Questionnaire Tautology and Generalization Audit:} We demonstrate that reported $\ge 98\%$ questionnaire classification accuracies represent circular learning of an arithmetic step function ($\sum_{i=1}^{10} A_i \ge \tau$, \ConcordancePct\% concordance). When label-defining items are removed, demographics-only classification collapses to near-chance (AUROC 0.447--0.580). Under group-aware cross-validation on identical item configurations ($d=0$), linear Logistic Regression maintains near-ceiling performance on Adult (100.00\%) and Toddler (100.00\%) but drops on Adolescent (97.94\% $\to$ 91.75\%), while tree ensembles drop 2 to 8 percentage points across cohorts.
    \item \textbf{Consortium-Scale Multi-Site fMRI Benchmark ($N = \AbideTotalSubjects$):} We benchmark eight model families across all 20 site identifiers (17 physical scanning sites) of ABIDE-I under strict Leave-One-Site-Out (LOSO) cross-validation. We show that honest LOSO yields statistically significant above-chance accuracy (\LosoHeadlineAcc\%, AUROC \LosoHeadlineAUROC, permutation $p = \PermutationP$), but random cross-validation exhibits no consistent gap over LOSO ($\Delta = \GeneralizationGap$), and consortium ComBat harmonization provides no statistically detectable benefit ($\Delta = \CombatDelta$, Holm $p = \CombatHolmP$).
    \item \textbf{Multi-Configuration Scanner Probe Audit:} We execute a systematic suite of site-decoding probes demonstrating that functional connectomes retain substantial site-associated information, decoding acquisition center with 64.87\% to 75.76\% accuracy (Probe A Wilson 95\% CI: [61.61\%, 68.00\%]; Probe B Bootstrap 95\% CI: [72.95\%, 78.69\%]) and 73.54\% [70.61\%, 76.46\%] after in-fold deconfounding, against a \AbideMajorityBaseRate\% majority-site base rate.
    \item \textbf{Uncertainty-Aware Decision Support via Conformal Prediction:} We formulate an inductive split conformal prediction framework for screening triage. Under LOSO, conformal prediction yields 87.00\% marginal coverage at nominal 90\% coverage---falling approximately 3 percentage points short. We show that inter-scanner domain shift violates exchangeability and evaluate per-site coverage using exact Clopper-Pearson confidence intervals, noting their limited statistical power at small sample sizes.
    \item \textbf{Methodological Evaluation Checklist and Literature Meta-Audit:} We establish a 14-item consensus evaluation checklist for autism screening ML and conduct an empirical meta-audit across 33 published studies (2013--2026), documenting methodological reporting rates and releasing open code, tests, and reproducibility specifications.
\end{enumerate}

% -----------------------------------------------------------------------
% Figure 1: Pipeline Overview (Drawn in Pure TikZ, Legible, No Emojis)
% -----------------------------------------------------------------------
\begin{figure*}[t]
\centering
\resizebox{0.96\textwidth}{!}{%
\begin{tikzpicture}[
    node distance=0.8cm and 0.9cm,
    font=\sffamily\small,
    box/.style={draw=black!70, fill=white, rounded corners=3pt, line width=0.8pt, align=center, inner sep=6pt},
    header/.style={font=\sffamily\bfseries\footnotesize, text=black!90},
    arrow/.style={-{Stealth[scale=1.0]}, line width=0.9pt, draw=black!70},
    note/.style={font=\sffamily\scriptsize, text=black!75}
]

% Phase 1
\node[box, fill=black!3, text width=3.4cm] (p1) {
    \textbf{Phase 1: Questionnaire Audit}\\
    \rule{3.2cm}{0.4pt}\\[4pt]
    $\bullet$ 4 Cohorts ($N=\RetainedTotalCount$ clean)\\
    $\bullet$ Rule Recovery: $\sum A_i \ge \tau$\\
    $\bullet$ \ConcordancePct\% Concordance\\
    $\bullet$ Tautology Index ($\Delta$AUROC)\\
    $\bullet$ Group-Aware CV ($d = 0$)
};

% Phase 2
\node[box, fill=black!3, text width=3.4cm, right=of p1] (p2) {
    \textbf{Phase 2: ABIDE-I Benchmark}\\
    \rule{3.2cm}{0.4pt}\\[4pt]
    $\bullet$ Full Cohort ($N=\AbideTotalSubjects$, 20 Site IDs)\\
    $\bullet$ CC200 Atlas (19,900 edges)\\
    $\bullet$ Random CV vs. LOSO\\
    $\bullet$ 8 Model Architectures\\
    $\bullet$ Permutation Null ($B=\PermutationB$)
};

% Phase 3
\node[box, fill=black!3, text width=3.4cm, right=of p2] (p3) {
    \textbf{Phase 3: Site Probe \& ComBat}\\
    \rule{3.2cm}{0.4pt}\\[4pt]
    $\bullet$ Probe A/B: 65--76\% Acc.\\
    $\bullet$ Majority Base Rate: \AbideMajorityBaseRate\%\\
    $\bullet$ In-Fold Deconfounding\\
    $\bullet$ ComBat: $\Delta = \CombatDelta$\\
    $\bullet$ Inductive vs. Leaky Control
};

% Phase 4
\node[box, fill=black!3, text width=3.4cm, right=of p3] (p4) {
    \textbf{Phase 4: Conformal Triage}\\
    \rule{3.2cm}{0.4pt}\\[4pt]
    $\bullet$ Split Conformal Prediction\\
    $\bullet$ 87.00\% Cov. (Nominal 90\%)\\
    $\bullet$ Exchangeability Shift\\
    $\bullet$ Clopper-Pearson Site CIs\\
    $\bullet$ Abstention / Selective Risk
};

% Connecting Arrows
\draw[arrow] (p1) -- (p2);
\draw[arrow] (p2) -- (p3);
\draw[arrow] (p3) -- (p4);

% Output Annotation
\node[below=0.35cm of p1, note] {Zero ML Gain over Rule};
\node[below=0.35cm of p2, note] {Weak Cross-Site Signal};
\node[below=0.35cm of p3, note] {Scanner Fingerprints Persist};
\node[below=0.35cm of p4, note] {Inter-Site Under-Coverage};

\end{tikzpicture}
}
\caption{Methodological audit and benchmarking pipeline across four complementary phases: behavioral screening tautology audit, consortium-scale rs-fMRI benchmarking ($N=\AbideTotalSubjects$), multi-configuration scanner decoding, and uncertainty-aware conformal decision support.}
\label{fig:pipeline}
\end{figure*}

% -----------------------------------------------------------------------
% Section 2: Related Work & Prior Benchmarks
% -----------------------------------------------------------------------
\section{Related Work and Prior Benchmarks}
\label{sec:related}

Prior literature in computational autism screening can be broadly bifurcated into applied modeling investigations and methodological reviews. Early questionnaire studies established that machine learning models---such as Support Vector Machines (SVM), Random Forests, and neural networks---achieve 95--100\% classification accuracy on the UCI AQ-10 and Kaggle toddler datasets~\cite{thabtah2018ijmi,raj2020}. However, these studies did not audit target label derivation, treating repository ground truth as independent clinical diagnoses. Recent critical evaluations have begun questioning these findings: Ben Ammar and Karamti~\cite{benammar2026} identified severe label leakage across public autism screening models, while systematic reviews by Reilly et al.~\cite{reilly2025} and Onyango et al.~\cite{onyango2026} emphasized that high engineering metrics in ASD screening collapse when evaluated against rigorous pediatric diagnostic criteria.

In neuroimaging, multi-site classification using ABIDE has served as a benchmark for deep learning and graph neural networks~\cite{nielsen2013,heinsfeld2018,eslami2019,parisot2018,kan2022bnt}. Abraham et al.~\cite{abraham2017} conducted an early landmark study evaluating leave-center-out generalization across 871 subjects, noting modest performance ($\sim 67\%$). Nevertheless, subsequent studies frequently reported optimistic $>70\%$ accuracies by relying on pooled, random cross-validation. While recent studies explore ComBat harmonization and advanced graph transformers~\cite{bai2026,marzi2024}, they rarely verify whether harmonization induces inductive data leakage or benefits unseen clinical sites. Notably, Marzi et al.~\cite{marzi2024} benchmarks harmonization across 36 general neuroimaging cohorts but does not examine psychiatric ASD diagnostics specifically, whereas Ben Ammar and Karamti~\cite{benammar2026} evaluate model calibration and group fairness on AQ-10 but without conformal prediction layers. Beyond point classification, conformal prediction has increasingly been adopted for risk-controlled decision support in clinical informatics~\cite{yang2024} and robust medical imaging~\cite{lambert2024}; yet existing conformal applications in neuroimaging rarely audit exchangeability violations across multi-site acquisition protocols. Table~\ref{tab:related_work} contrasts our audit with representative prior studies.

\begin{table}[t]
\centering
\caption{Comparison of this audit with representative prior ASD machine learning studies.}
\label{tab:related_work}
\footnotesize
\resizebox{\textwidth}{!}{%
\begin{tabular}{lcccccc}
\toprule
\textbf{Study} & \textbf{Modality} & \textbf{Cohort Size} & \textbf{Audit Focus} & \textbf{LOSO Eval.} & \textbf{Harmonization Control} & \textbf{Uncertainty Layer} \\
\midrule
Raj \& Masood (2020)~\cite{raj2020} & Tabular (AQ-10) & $N=704$ & None (Baseline) & N/A & N/A & None \\
Heinsfeld et al. (2018)~\cite{heinsfeld2018} & rs-fMRI (ABIDE) & $N=1{,}035$ & None (Autoencoder) & No (Random CV) & None & None \\
Abraham et al. (2017)~\cite{abraham2017} & rs-fMRI (ABIDE) & $N=871$ & Multi-Atlas Biomarkers & Yes (17 sites) & Covariate Regression & None \\
Traut et al. (2022)~\cite{traut2022} & Structural/fMRI & $N=2{,}100+$ & Challenge Benchmark & Yes (External) & Site Covariates & None \\
Ben Ammar \& Karamti (2026)~\cite{benammar2026} & Tabular (AQ-10) & Multiple & Label Leakage / Fairness & N/A & N/A & Calibration / Fairness (No Conformal) \\
Marzi et al. (2024)$^\dagger$~\cite{marzi2024} & Multi-Cohort MRI & 36 Datasets & Harmonization Impact & Yes & ComBat / Covariates & None \\
\textbf{This Audit (2027)} & \textbf{Multimodal} & \textbf{$N=1{,}876 / 854$} & \textbf{Tautology + Scanner Probe} & \textbf{Yes (20 sites)} & \textbf{Inductive ComBat Control} & \textbf{Conformal Prediction} \\
\bottomrule
\end{tabular}
}
\vspace{2pt}
\flushleft{\scriptsize $^\dagger$General multi-site MRI study across 36 datasets (not ASD-specific).}
\end{table}

% -----------------------------------------------------------------------
% Section 3: Behavioral Screening Questionnaire Audit
% -----------------------------------------------------------------------
\section{Behavioral Screening Questionnaire Audit}
\label{sec:questionnaire}

\subsection{Rule Recovery and Cutoff Justification}
\label{sec:cutoffs}

The AQ-10 instruments were clinically developed by Allison, Auyeung, and Baron-Cohen~\cite{allison2012} as brief, 10-item triage red flags derived from full-length autism quotient instruments. In clinical practice, each item is scored binarily (0 or 1) according to symptom presence. Allison et al.~\cite{allison2012} established clinical referral guidance: individuals scoring 6 or above on AQ-10 (Adult, Adolescent, Child) or 3 or above on Q-CHAT-10 (Toddler) warrant formal referral for comprehensive diagnostic assessment.

When examining public machine learning repositories (e.g., the widely benchmarked UCI Adult, Adolescent, and Child datasets and Kaggle Toddler dataset created by F. Thabtah~\cite{uci_adult,uci_adolescent,uci_child,thabtah2018toddler}), researchers routinely train supervised models to predict the binary column \texttt{Class/ASD}. However, our rule recovery audit demonstrates that \texttt{Class/ASD} was derived by deterministically thresholding the integer sum of item responses:
\begin{equation}
\label{eq:rule}
\hat{y}_{\text{rule}}(\mathbf{x}) = \mathbb{I}\left( \sum_{i=1}^{10} A_i \ge \tau \right).
\end{equation}
Table~\ref{tab:threshold_sweep} performs a threshold parameter sweep $\tau \in \{4, \dots, 8\}$. Across all \RetainedTotalCount\ deduplicated records, concordance between repository labels and Eq.~\eqref{eq:rule} reaches exactly \ConcordancePct\% at $\tau = 7$ for Adult, Adolescent, and Child, and $\tau = 4$ for Toddler (\DiscordantCount\ discordant cases). This clarifies that the repository convention for AQ-10 ($\tau = 7$) reflects a strict ``above 6'' rule, differing by one point from the published clinical referral cutoff of 6 or above~\cite{allison2012}, while Toddler ($\tau = 4$) reflects an ``above 3'' rule differing by one point from the clinical referral cutoff of 3 or above. Supporting this, Ben Ammar and Karamti~\cite{benammar2026}'s cross-tabulation for a larger AQ-10 cohort shows zero false negatives and 1,076 false positives for an integer rule of $\text{score} \ge 6$, consistent with an engineered repository cutoff stricter than clinical referral guidelines.

\begin{table}[t]
\centering
\caption{Threshold sweep concordance between item sum rule $\sum_{i=1}^{10} A_i \ge \tau$ and repository labels across deduplicated cohorts.}
\label{tab:threshold_sweep}
\footnotesize
\begin{tabular}{lcccc}
\toprule
\textbf{Threshold ($\tau$)} & \textbf{Adult ($N=667$)} & \textbf{Adolescent ($N=97$)} & \textbf{Child ($N=262$)} & \textbf{Toddler ($N=850$)} \\
\midrule
$\tau = 4$ & 58.47\% (277 disc.) & 68.04\% (31 disc.) & 58.78\% (108 disc.) & \textbf{100.00\% (0 disc.)} \\
$\tau = 5$ & 77.36\% (151 disc.) & 78.35\% (21 disc.) & 70.61\% (77 disc.) & 87.76\% (104 disc.) \\
$\tau = 6$ (Allison et al.~\cite{allison2012}) & 89.66\% (69 disc.) & 83.51\% (16 disc.) & 85.50\% (38 disc.) & 74.35\% (218 disc.) \\
$\tau = 7$ (Repository Recovered) & \textbf{100.00\% (0 disc.)} & \textbf{100.00\% (0 disc.)} & \textbf{100.00\% (0 disc.)} & 64.24\% (304 disc.) \\
$\tau = 8$ & 91.45\% (57 disc.) & 82.47\% (17 disc.) & 84.73\% (40 disc.) & 49.88\% (426 disc.) \\
\bottomrule
\end{tabular}
\end{table}

\subsection{Deduplication, Missingness, and Class Distributions}
\label{sec:dedup}

To ensure sound evaluation, we audited data hygiene across all four cohorts.
\begin{itemize}
    \item \textbf{Missing Value Accounting:} Questionnaire items $A_1$ through $A_{10}$ contain zero missing values across all \RawTotalCount\ records. In demographic fields, age was missing in 2 Adult records (0.28\%) and 4 Child records (1.37\%); ethnicity and relation were missing in 95 Adult (13.49\%), 6 Adolescent (5.77\%), and 43 Child records (14.73\%). Toddler contained zero missing values. Missing continuous variables were imputed using training-fold medians during demographic baseline evaluation.
    \item \textbf{Deduplication Accounting:} Purging identical records matching across $[A_1, \dots, A_{10}, \text{Age}, \text{Sex}, \text{Target}]$ removed \AdultPurgedCount\ Adult (\AdultRawCount\ $\to$ \AdultRetainedCount), \AdolescentPurgedCount\ Adolescent (\AdolescentRawCount\ $\to$ \AdolescentRetainedCount), \ChildPurgedCount\ Child (\ChildRawCount\ $\to$ \ChildRetainedCount), and \ToddlerPurgedCount\ Toddler records (\ToddlerRawCount\ $\to$ \ToddlerRetainedCount), retaining $N = \RetainedTotalCount$ clean unique participant entries.
    \item \textbf{Class Distributions:} Class proportions on deduplicated data are: Adult ASD $N=175$ (26.24\%), TD $N=492$; Adolescent ASD $N=56$ (57.73\%), TD $N=41$; Child ASD $N=119$ (45.42\%), TD $N=143$; Toddler ASD $N=618$ (72.71\%), TD $N=232$.
    \item \textbf{Cross-Cohort Record Overlap:} Evaluating exact 10-item pattern matches across cohorts showed 247 shared rows between Adult and Adolescent, 580 between Adult and Child, and 149 between Adolescent and Child, all exhibiting 100.0\% target label concordance. Matching on items, sex, and age simultaneously revealed 0 cross-cohort overlaps between Adult, Adolescent, and Child, confirming absence of shared subjects. We observed 23 Adult-Toddler and 6 Adolescent-Toddler matches on items+sex+age; however, these reflect coincidental combinatorial overlaps on distinct instruments, with age units differing fundamentally (years in Adult/Adolescent vs. months in Toddler).
\end{itemize}

\subsection{Hamming Near-Duplicates and Group-Aware Splits}
\label{sec:hamming}

In a 10-bit binary space ($2^{10} = 1{,}024$ possible configurations), cohorts of 600--850 subjects inevitably exhibit high state density. Pairwise Hamming distance analysis on $A_1 \dots A_{10}$ within deduplicated cohorts revealed that Adult ($N=667$) contains 1,184 pairs with $d=0$ (0.53\%) and 6,399 with $d=1$ (2.88\%), while Toddler ($N=850$) contains 2,144 pairs at $d=0$ (0.59\%) and 10,185 at $d=1$ (2.82\%). Under 5-fold CV, each test fold straddles an average of 378.0 identical-item pairs ($d=0$) in Adult (2.83 identical training neighbors per test subject) and 689.6 pairs in Toddler (4.06 neighbors).

Crucially, because the target label is an exact deterministic step function of the item sum, near-duplicate item vectors share identical or consistent labels by construction. Thus, near-duplicate cross-fold straddling does not cause the 100\% concordance, but it does allow non-linear classifiers to memorize local feature neighborhoods.

To test this empirically, we executed a group-aware cross-validation re-run where all subjects sharing identical item patterns ($d=0$) were strictly constrained to the same fold via \texttt{StratifiedGroupKFold}, preventing exact-pattern leakage. Table~\ref{tab:group_aware_cv} reports comparative results for Logistic Regression and LightGBM across all four cohorts. While linear Logistic Regression maintains near-ceiling performance on Adult (100.00\%) and Toddler (100.00\%), it drops from 97.94\% to 91.75\% in Adolescent. Gradient-boosted tree ensembles drop 2 to 8 percentage points in accuracy when exact-item straddling is prevented (e.g., LightGBM drops from 97.15\% to 93.25\% in Adult, and from 91.75\% to 83.51\% in Adolescent). We note that the Adolescent cohort contains only $N=97$ subjects, where a shift of 6 misclassified subjects produces a 6.19\% accuracy change, indicating that small drops are within sampling noise.

\begin{table}[t]
\centering
\caption{Comparison of Standard 5-Fold Stratified CV versus Group-Aware 5-Fold CV (keeping identical $d=0$ item vectors in the same fold) across developmental cohorts. (Note: The reviewed manuscript reported repeated $5 \times 10$ Stratified CV; here, a single 5-fold split directly tests group isolation).}
\label{tab:group_aware_cv}
\footnotesize
\begin{tabular}{llcccc}
\toprule
\textbf{Cohort} & \textbf{Model} & \textbf{Standard Acc.} & \textbf{Standard AUROC} & \textbf{Group-Aware Acc.} & \textbf{Group-Aware AUROC} \\
\midrule
Adult & Logistic Regression & 100.00\% & 1.0000 & 100.00\% & 1.0000 \\
Adult & LightGBM & 97.15\% & 0.9968 & 93.25\% & 0.9883 \\
\midrule
Adolescent & Logistic Regression & 97.94\% & 0.9970 & 91.75\% & 0.9882 \\
Adolescent & LightGBM & 91.75\% & 0.9769 & 83.51\% & 0.9212 \\
\midrule
Child & Logistic Regression & 99.24\% & 0.9998 & 98.85\% & 1.0000 \\
Child & LightGBM & 94.66\% & 0.9924 & 93.13\% & 0.9854 \\
\midrule
Toddler & Logistic Regression & 100.00\% & 1.0000 & 100.00\% & 1.0000 \\
Toddler & LightGBM & 96.47\% & 0.9957 & 92.82\% & 0.9837 \\
\bottomrule
\end{tabular}
\end{table}

\subsection{Tautology Index and Feature Ablation}
\label{sec:ti}

To quantify the degree to which questionnaire performance relies on circular item access, we define the Tautology Index (TI) in \eqref{eq:ti}:
\begin{equation}
\label{eq:ti}
\text{TI} = \frac{\text{AUROC}_{\text{items}} - \text{AUROC}_{\text{clean}}}{\text{AUROC}_{\text{items}} - 0.50},
\end{equation}
where $\text{AUROC}_{\text{clean}}$ denotes classification performance using demographic variables alone (age, sex, ethnicity, family history), evaluated under a unified 5-seed, 5-fold CV protocol. A TI near 1.0 indicates that performance is entirely dependent on label-defining items. Table~\ref{tab:tautology_ablation} summarizes the results. In Adult, dropping items causes AUROC to collapse from 0.9999 to 0.5801 ($\text{TI} = \AdultTIRaw$, absolute drop $\Delta = \AdultAbsDrop$, calculated via \eqref{eq:ti}). For Child, clean demographic AUROC drops below chance (0.4473), yielding a raw TI of 1.1054, which we clip to 1.0000 while explicitly flagging denominator instability.

\begin{table}[t]
\centering
\caption{Tautology Index (TI) and clean demographic performance drop across developmental cohorts.}
\label{tab:tautology_ablation}
\footnotesize
\begin{tabular}{lcccccc}
\toprule
\textbf{Cohort} & \textbf{$N$} & \textbf{Items AUROC} & \textbf{Clean AUROC} & \textbf{Raw TI} & \textbf{Clipped TI [95\% CI]} & \textbf{Abs. Drop ($\Delta$)} \\
\midrule
Adult & \AdultRetainedCount & 0.9999 & \AdultCleanAUROC & \AdultTIRaw & \AdultTIClipped\ [\AdultTILow, \AdultTIHigh] & \AdultAbsDrop \\
Adolescent & \AdolescentRetainedCount & 0.9946 & \AdolescentCleanAUROC & \AdolescentTIRaw & \AdolescentTIClipped\ [\AdolescentTILow, \AdolescentTIHigh] & \AdolescentAbsDrop \\
Child$^*$ & \ChildRetainedCount & 1.0000 & \ChildCleanAUROC & \ChildTIRaw & \ChildTIClipped\ [\ChildTILow, \ChildTIHigh] & \ChildAbsDrop \\
Toddler & \ToddlerRetainedCount & 1.0000 & \ToddlerCleanAUROC & \ToddlerTIRaw & \ToddlerTIClipped\ [\ToddlerTILow, \ToddlerTIHigh] & \ToddlerAbsDrop \\
\bottomrule
\multicolumn{7}{l}{$^*$Clean AUROC $< 0.50$ produces raw $\text{TI} > 1.0$ due to denominator instability; clipped to 1.0000.}
\end{tabular}
\end{table}

% -----------------------------------------------------------------------
% Section 4: Multi-Site Neuroimaging Benchmark on ABIDE-I
% -----------------------------------------------------------------------
\section{Multi-Site Neuroimaging Benchmark on ABIDE-I}
\label{sec:abide}

\subsection{Consortium Cohort and LOSO Evaluation}
\label{sec:abide_loso}

For neuroimaging benchmarking, we ingested the complete quality-checked ABIDE-I resting-state fMRI dataset ($N = \AbideTotalSubjects$, 398 ASD and 456 typical controls, 53.4\% majority class rate) spanning 20 site identifiers (representing 17 physical acquisition sites, with UCLA, UM, and LEUVEN each split into two cohorts) preprocessed with the Configurable Pipeline for the Analysis of Connectomes (CPAC) under the Craddock 200 (CC200) parcellation~\cite{craddock2012,pcp2013}. From regional mean time series, pairwise Pearson correlation coefficients $R_{ij}$ were extracted and Fisher $z$-transformed~\cite{fisher1915}:
\begin{equation}
\label{eq:fisher}
z_{ij} = \frac{1}{2} \ln \left( \frac{1 + R_{ij}}{1 - R_{ij}} \right),
\end{equation}
producing $V(V-1)/2 = 19{,}900$ variance-stabilized functional connectivity edges per subject via \eqref{eq:fisher}.

We benchmarked eight diverse classifier families under Leave-One-Site-Out (LOSO) cross-validation and 10-fold Random Cross-Validation. Table~\ref{tab:model_leaderboard} presents the comprehensive benchmark leaderboard. Primary $\ell_2$ Logistic Regression achieves \LosoHeadlineAcc\% accuracy (\LosoHeadlineCorrect/\AbideTotalSubjects) and \LosoHeadlineAUROC\ pooled LOSO AUROC (Subject-level 95\% CI: [\LosoSubjLow, \LosoSubjHigh]; Site-cluster 95\% CI: [\LosoClustLow, \LosoClustHigh]). Across 8 model families, LOSO AUROC spans 0.61--0.70 (Random Forest 0.7003, LightGBM 0.6992, Extra Trees 0.6867, Heinsfeld Autoencoder 0.6820, Linear SVM 0.6765, Small MLP 0.6671, Logistic Regression 0.6593, Tangent Space Logistic 0.6092). To test whether this signal is non-random, we conducted an exact within-site label permutation test evaluated via \eqref{eq:perm}~\cite{phipson2010}:
\begin{equation}
\label{eq:perm}
p = \frac{1 + \sum_{b=1}^B \mathbb{I}(\text{AUROC}^{(b)}_{\text{null}} \ge \text{AUROC}_{\text{obs}})}{1 + B}.
\end{equation}
Across $B = \PermutationB$ within-site label permutations, zero null permutations exceeded observed performance (null max 0.5720, null mean 0.5028), confirming statistically valid, above-chance classification at the test resolution limit ($p = \PermutationP$).

\begin{table}[t]
\centering
\caption{Comprehensive multi-site benchmark leaderboard across eight model families on ABIDE-I ($N=854$, CC200 atlas, 19,900 edges).}
\label{tab:model_leaderboard}
\footnotesize
\begin{tabular}{lcccc}
\toprule
\textbf{Model Family} & \textbf{LOSO AUROC [95\% CI]} & \textbf{Random-CV AUROC [95\% CI]} & \textbf{Gap ($\Delta$)} & \textbf{LOSO Acc.} \\
\midrule
Random Forest & 0.7003 [0.6648, 0.7346] & 0.6998 [0.6850, 0.7160] & -0.0005 & 63.82\% \\
LightGBM & 0.6992 [0.6635, 0.7337] & 0.7019 [0.6867, 0.7175] & +0.0027 & 63.93\% \\
Extra Trees & 0.6867 [0.6508, 0.7225] & 0.6959 [0.6803, 0.7118] & +0.0092 & 64.17\% \\
Heinsfeld Autoencoder & 0.6820 [0.6453, 0.7181] & 0.6685 [0.6526, 0.6846] & -0.0135 & 62.65\% \\
Linear SVM & 0.6765 [0.6397, 0.7133] & 0.6888 [0.6725, 0.7052] & +0.0124 & 62.41\% \\
Small MLP & 0.6671 [0.6300, 0.7042] & 0.6724 [0.6562, 0.6885] & +0.0053 & 62.18\% \\
Logistic Regression ($\ell_2$) & 0.6593 [0.6225, 0.6961] & 0.6728 [0.6561, 0.6891] & +0.0135 & 61.71\% \\
Tangent Space Logistic & 0.6092 [0.5698, 0.6475] & --- & --- & 59.72\% \\
\bottomrule
\end{tabular}
\end{table}

\begin{figure}[t]
\centering
\includegraphics[width=0.88\textwidth]{figures/fig3_loso_vs_random.pdf}
\caption{Generalization gap comparison: Leave-One-Site-Out (LOSO) cross-validation versus Random Cross-Validation across model families on ABIDE-I ($N=854$). Error bars denote 95\% confidence intervals.}
\label{fig:loso_gap}
\end{figure}

\subsection{Per-Site Generalization and Scanner Decodability Probe}
\label{sec:site_probe}

Table~\ref{tab:site_gaps} reports the per-site generalization breakdown across all 20 site identifiers. Across the consortium, random cross-validation yields \RandomCvAcc\% accuracy (\RandomCvAUROC\ AUROC), exhibiting virtually no consistent inflation over honest LOSO ($\Delta = \GeneralizationGap$). Possible explanations include: (i) small site sample sizes ($N \le 34$ in 12 sites), which produce substantial sampling variance; (ii) relative within-site class balance (within-site ASD rate median 48.00\%, range 25.00\% to 64.18\%); and (iii) threshold concatenation across varying baseline risks. Our observational design cannot separate these mechanisms.

To assess whether connectome representations preserve scanner identity, we formulated a multi-configuration scanner probe. Table~\ref{tab:probe_configs} presents probe accuracies across varying configurations. Functional connectomes decode acquisition center with 64.87\% to 75.76\% accuracy, and reach 73.54\% [70.61\%, 76.46\%] even after regressing out age, sex, FIQ, motion~\cite{power2014methods}, and diagnosis within training folds, far exceeding the 19.91\% majority-site base rate. Because feature count $k$ and regularization $C$ were fixed globally rather than tuned in nested CV, these point estimates may be slightly optimistic; nevertheless, every configuration indicates that functional connectomes retain strong site-associated information.

\begin{table}[t]
\centering
\caption{Per-site generalization breakdown across all 20 ABIDE-I site identifiers ($N=854$, sorted by $N$ descending).}
\label{tab:site_gaps}
\footnotesize
\resizebox{\textwidth}{!}{%
\begin{tabular}{lcccccccccc}
\toprule
\textbf{Site ID} & \textbf{$N$} & \textbf{ASD / TD} & \textbf{ASD Rate} & \textbf{Rand. Acc.} & \textbf{LOSO Acc.} & \textbf{LOSO BAcc} & \textbf{LOSO AUROC} & \textbf{Sens.} & \textbf{Spec.} & \textbf{Conformal Cov.} \\
\midrule
NYU & 170 & 74 / 96 & 43.53\% & 54.71\% & 63.53\% & 62.75\% & 0.7133 & 0.5676 & 0.6875 & 94.71\% [90.19, 97.55] \\
UM\_1 & 84 & 34 / 50 & 40.48\% & 61.90\% & 53.57\% & 57.71\% & 0.6582 & 0.7941 & 0.3600 & 84.52\% [75.00, 91.48] \\
USM & 67 & 43 / 24 & 64.18\% & 65.67\% & 77.61\% & 74.27\% & 0.7994 & 0.8605 & 0.6250 & 98.51\% [91.96, 99.96] \\
UCLA\_1 & 64 & 37 / 27 & 57.81\% & 64.06\% & 65.62\% & 63.86\% & 0.6486 & 0.5405 & 0.8148 & 84.38\% [73.14, 92.24] \\
PITT & 49 & 24 / 25 & 48.98\% & 77.55\% & 59.18\% & 58.92\% & 0.7017 & 0.4583 & 0.7200 & 81.63\% [67.98, 91.25] \\
MAX\_MUN & 46 & 19 / 27 & 41.30\% & 60.87\% & 54.35\% & 55.65\% & 0.5439 & 0.6316 & 0.4815 & 78.26\% [63.64, 89.05] \\
TRINITY & 42 & 19 / 23 & 45.24\% & 50.00\% & 64.29\% & 64.19\% & 0.6110 & 0.6316 & 0.6522 & 88.10\% [74.37, 96.02] \\
YALE & 41 & 22 / 19 & 53.66\% & 65.85\% & 68.29\% & 69.38\% & 0.7273 & 0.5455 & 0.8421 & 85.37\% [70.83, 94.43] \\
UM\_2 & 34 & 13 / 21 & 38.24\% & 64.71\% & 73.53\% & 77.11\% & 0.7729 & 0.9231 & 0.6190 & 85.29\% [68.94, 95.05] \\
KKI & 33 & 12 / 21 & 36.36\% & 66.67\% & 57.58\% & 64.88\% & 0.7540 & 0.9167 & 0.3810 & 75.76\% [57.74, 88.91]$^*$ \\
OLIN & 28 & 14 / 14 & 50.00\% & 75.00\% & 53.57\% & 53.57\% & 0.6224 & 0.5000 & 0.5714 & 89.29\% [71.77, 97.73] \\
LEUVEN\_1 & 28 & 14 / 14 & 50.00\% & 50.00\% & 50.00\% & 50.00\% & 0.5357 & 0.1429 & 0.8571 & 60.71\% [40.58, 78.50]$^*$ \\
LEUVEN\_2 & 28 & 12 / 16 & 42.86\% & 64.29\% & 64.29\% & 60.42\% & 0.6146 & 0.3333 & 0.8750 & 92.86\% [76.50, 99.12] \\
OHSU & 25 & 12 / 13 & 48.00\% & 52.00\% & 44.00\% & 44.23\% & 0.3654 & 0.5000 & 0.3846 & 76.00\% [54.87, 90.64] \\
SBL & 25 & 12 / 13 & 48.00\% & 52.00\% & 76.00\% & 75.32\% & 0.7436 & 0.5833 & 0.9231 & 92.00\% [73.97, 99.02] \\
STANFORD & 25 & 12 / 13 & 48.00\% & 60.00\% & 60.00\% & 60.58\% & 0.6346 & 0.7500 & 0.4615 & 92.00\% [73.97, 99.02] \\
SDSU & 24 & 7 / 17 & 29.17\% & 62.50\% & 70.83\% & 58.40\% & 0.6303 & 0.2857 & 0.8824 & 95.83\% [78.88, 99.89] \\
UCLA\_2 & 21 & 11 / 10 & 52.38\% & 66.67\% & 66.67\% & 66.82\% & 0.7636 & 0.6364 & 0.7000 & 90.48\% [69.62, 98.83] \\
CALTECH & 12 & 3 / 9 & 25.00\% & 75.00\% & 75.00\% & 61.11\% & 0.4815 & 0.3333 & 0.8889 & 91.67\% [61.52, 99.79] \\
CMU & 8 & 4 / 4 & 50.00\% & 75.00\% & 50.00\% & 50.00\% & 0.9375 & 0.0000 & 1.0000 & 87.50\% [47.35, 99.68] \\
\midrule
\textbf{Total / Pooled} & \textbf{854} & \textbf{398 / 456} & \textbf{46.60\%} & \textbf{60.30\%} & \textbf{61.71\%} & \textbf{61.59\%} & \textbf{0.6593} & \textbf{0.5980} & \textbf{0.6338} & \textbf{87.00\% [84.55, 89.19]} \\
\bottomrule
\end{tabular}
}
\vspace{2pt}
\flushleft{\scriptsize $^*$Sites significantly below nominal 90\% coverage based on exact Clopper-Pearson 95\% CIs. Note: Pooled balanced accuracy equals unweighted mean $(0.5980+0.6338)/2 = 61.59\%$.}
\end{table}

\begin{table}[t]
\centering
\caption{Controlled multi-configuration scanner-site decodability probe on ABIDE-I ($N=854$, 20 site identifiers).}
\label{tab:probe_configs}
\footnotesize
\begin{tabular}{llccc}
\toprule
\textbf{Configuration} & \textbf{Preprocessing \& Features} & \textbf{Parameters} & \textbf{Accuracy [95\% CI]} & \textbf{Balanced Acc.} \\
\midrule
Raw Connectomes ($k=200, C=0.1$) & ANOVA $k=200$ edges, Raw & Logistic Regression ($C=0.1$) & 64.87\% [61.61, 68.00]$^\dagger$ & 54.78\% \\
Raw Connectomes ($k=500, C=1.0$) & ANOVA $k=500$ edges, Raw & Logistic Regression ($C=1.0$) & 75.76\% [72.95, 78.69]$^\ddagger$ & 65.76\% \\
In-Fold Deconfounded ($k=500, C=1.0$) & In-Fold Confound Residuals & Logistic Regression ($C=1.0$) & 73.54\% [70.61, 76.46]$^\ddagger$ & 64.77\% \\
Phenotypic Only (LR) & Age, Sex, FIQ, Motion, Diagnosis & Logistic Regression ($C=1.0$) & 22.13\% [19.32, 25.06]$^\ddagger$ & 10.99\% \\
Phenotypic Only (RF) & Age, Sex, FIQ, Motion, Diagnosis & Random Forest (100 Trees) & 27.17\% [24.24, 30.21]$^\ddagger$ & 21.35\% \\
\midrule
\multicolumn{2}{l}{\textbf{Majority-Site Base Rate (NYU, 170/854)}} & --- & \textbf{19.91\%} & \textbf{5.00\% (Chance)} \\
\bottomrule
\end{tabular}
\vspace{2pt}
\flushleft{\scriptsize $^\dagger$Wilson score interval; $^\ddagger$Empirical bootstrap 95\% CI.}
\end{table}

\subsection{ComBat Harmonization Audit}
\label{sec:combat}

ComBat empirical Bayes harmonization~\cite{johnson2007} is widely applied to adjust for batch effects via \eqref{eq:combat}:
\begin{equation}
\label{eq:combat}
x_{ijg} = \alpha_g + \mathbf{c}_{ij}^T \boldsymbol{\beta}_g + \gamma_{ig} + \delta_{ig} \epsilon_{ijg},
\end{equation}
where $\mathbf{c}_{ij}$ denotes biological covariates (age, sex, diagnosis) for participant $j$ at site $i$. We evaluated four harmonization arms under LOSO: (1) Raw unharmonized connectomes: AUROC 0.6776 [0.6409, 0.7135]; (2) In-fold site covariate regression: AUROC 0.6679 [0.6309, 0.7041]; (3) Valid In-Fold ComBat: AUROC 0.6593 [0.6215, 0.6962]; and (4) Deliberate Leaky ComBat (fitted across all 854 subjects prior to fold splitting): AUROC 0.6689 [0.6322, 0.7051]. Paired bootstrap hypothesis testing ($\text{Leaky} - \text{In-Fold}$) yielded $\Delta = \CombatDelta$ [95\% CI: \CombatDeltaLow, \CombatDeltaHigh], $p_{\text{raw}} = \CombatRawP$, Holm-adjusted $p = \CombatHolmP$. Because the 95\% confidence interval spans zero, we conclude that ComBat yields no statistically detectable out-of-site classification advantage at this sample size.

% -----------------------------------------------------------------------
% Section 5: Uncertainty-Aware Decision Support via Conformal Prediction
% -----------------------------------------------------------------------
\section{Uncertainty-Aware Decision Support via Conformal Prediction}
\label{sec:conformal}

\subsection{Split Conformal Prediction Under Site Shift}
\label{sec:conformal_math}

Standard probabilistic classifiers output point predictions $\hat{p}(y \mid \mathbf{x})$ that suffer from overconfidence. To calibrate classifier probabilities prior to uncertainty estimation, we apply temperature scaling~\cite{guo2017} parameterized by scalar $T > 0$ on calibration logits $f(\mathbf{x})$ via \eqref{eq:temp_scale}:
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
which theoretically guarantees marginal coverage $\mathbb{P}(Y_{n+1} \in C(X_{n+1})) \ge 1 - \alpha$ under the assumption of data exchangeability.

Under LOSO cross-validation, the held-out clinical site ($N_{\text{held}} \in [8, 170]$) serves as the unseen test set and is strictly excluded from model training and calibration. The remaining 19 training sites ($N_{\text{train}} \in [684, 846]$) are partitioned into an 80\% proper-training subset ($N_{\text{fit}} \approx 547$--$676$) and a 20\% calibration subset ($N_{\text{cal}} \approx 136$--$169$). Temperature scaling and the conformal quantile $\hat{q}$ are fit on this 20\% calibration slice. Across the full cohort at nominal 90\% coverage ($\alpha = 0.10$), split conformal prediction achieves \ConformalHeadlineCoverage\% marginal coverage with a mean set size of \ConformalHeadlineMeanSetSize\ (0\% empty sets, 40.52\% singletons, 59.48\% uncertain two-class sets $\{0, 1\}$).

Crucially, because scanning hardware and acquisition protocols shift across sites, the fundamental exchangeability assumption is violated~\cite{tibshirani2019,barber2023,liu2024}, resulting in approximately 3 percentage points of under-coverage (87.00\% vs. 90.00\%). To investigate site-level variation, we computed per-site Clopper-Pearson exact 95\% confidence intervals (Table~\ref{tab:site_gaps} and Fig.~\ref{fig:conformal_per_site}). Although point estimates disperse widely, only \textbf{2 of 20 sites are statistically significantly below 90\%} (LEUVEN\_1 [40.58\%, 78.50\%] and KKI [57.74\%, 88.91\%]), and 2 are significantly above 90\% (NYU [90.19\%, 97.55\%] and USM [91.96\%, 99.96\%]). Importantly, because per-site sample sizes are small ($N \le 34$ in 12 sites), per-site confidence intervals have low statistical power; a wide confidence interval encompassing 90\% is not evidence of coverage validity, but rather reflects substantial binomial sampling uncertainty.

\begin{figure}[t]
\centering
\includegraphics[width=0.88\textwidth]{figures/fig7_conformal_per_site.pdf}
\caption{Per-site split conformal prediction coverage under Leave-One-Site-Out cross-validation on ABIDE-I ($N=854$, nominal 90\% coverage). Error bars represent exact Clopper-Pearson 95\% binomial confidence intervals.}
\label{fig:conformal_per_site}
\end{figure}

\subsection{Additional Calibration Allocation Protocols}
\label{sec:allocations}

To assess sensitivity to calibration geometry, we evaluated two additional protocols: (i) a 3-way disjoint random split (60\% proper train, 20\% temperature scaling calibrator, 20\% conformal calibration), yielding \ConformalDisjointCoverage\% coverage (mean size \ConformalDisjointMeanSetSize); and (ii) a Site-Grouped LOSO protocol where 3 entire sites are reserved for calibration, yielding \ConformalSiteGroupedCoverage\% coverage (mean size \ConformalSiteGroupedMeanSetSize). These additional configurations illustrate that coverage approaches nominal levels when calibration data are separated or grouped by site, but they do not alter the primary finding that standard LOSO exhibits marginal under-coverage due to scanner shift.

% -----------------------------------------------------------------------
% Section 6: Literature Meta-Audit and Reproducibility
% -----------------------------------------------------------------------
\section{Literature Meta-Audit and Reproducibility}
\label{sec:audit}

\subsection{Search Protocol, Codebook, and Extraction Findings}
\label{sec:audit_protocol}

We conducted a targeted, reproducible literature search executed between November 6 and November 7, 2026, across PubMed, PubMed Central (PMC), arXiv, medRxiv, and publisher open-access portals (Springer, Elsevier, IEEE Xplore, Frontiers, Nature, MDPI). The search targeted empirical machine learning studies on autism screening and neuroimaging using keyword variants combining \texttt{"Autism"}, \texttt{"ABIDE"}, \texttt{"AQ-10"}, \texttt{"screening"}, \texttt{"machine learning"}, and \texttt{"cross-validation"}. We defined an 11-dimension codebook: (1)~Modality, (2)~Dataset family, (3)~Cohort sample size $N$, (4)~Evaluation split protocol (Random CV, LOSO, Subject-wise, Unclear), (5)~Preprocessing fit discipline (in-fold vs. pooled/leaky), (6)~Label leakage presence (item sums included vs. removed), (7)~Harmonization control (raw vs. ComBat/covariates), (8)~Probabilistic calibration reported (ECE/Brier), (9)~Uncertainty quantification layer (conformal/set-valued), (10)~External cohort validation, and (11)~Reported headline accuracy. Exactly 33 peer-reviewed and preprint publications met inclusion criteria.

Table~\ref{tab:lit_meta_counts} reports observed practices across the 33 audited papers. To evaluate extraction reliability, two independent, blind automated extraction passes were conducted. Categorical reporting dimensions demonstrated high consistency across runs: 33/33 (100\%) on label leakage flags, 30/33 (90.9\%) on harmonization control, 25/33 (75.8\%) on in-fold preprocessing, and 24/33 (72.7\%) on validation split scheme. We emphasize that these consistency numbers reflect automated AI-pass agreement across runs, not human inter-rater reliability. In stark contrast, free-text reported accuracy strings agreed on only 2 of 33 papers due to conflicting metrics across multiple models, splits, and tables. Consequently, published accuracy ranges (96.8\%--100.0\% for questionnaires; 69.5\%--76.8\% for random-CV ABIDE; 60.0\%--67.5\% for LOSO ABIDE) must be treated as unverified headline metrics pending independent human verification. Exactly \MetaAuditNeedsHumanCheck\ rows remain flagged for human review in our open worksheet.

\begin{table}[t]
\centering
\caption{Methodological adherence across 33 audited autism machine learning publications (2013--2026).}
\label{tab:lit_meta_counts}
\footnotesize
\begin{tabular}{llc}
\toprule
\textbf{Methodological Dimension} & \textbf{Observed Practice} & \textbf{Count / Denominator} \\
\midrule
Evaluation Split Protocol & Random Cross-Validation / Train-Test Split & 24 / 33 (72.7\%) \\
 & Leave-One-Site-Out (LOSO) / Site-Wise Split & 4 / 33 (12.1\%) \\
 & Subject-Wise Split (Multi-session / Run Split) & 3 / 33 (9.1\%) \\
 & Unclear / Unspecified & 2 / 33 (6.1\%) \\
\midrule
Preprocessing Fit Protocol & Fit strictly within training folds & 16 / 33 (48.5\%) \\
 & Fit on pooled dataset prior to split (Leaky) & 15 / 33 (45.5\%) \\
 & Unclear / Not stated & 2 / 33 (6.1\%) \\
\midrule
Label Leakage & Evaluated models on label-defining items ($\sum A_i \ge \tau$) & 15 / 33 (45.5\%) \\
 & Clean feature space (no label circularity) & 18 / 33 (54.5\%) \\
\midrule
Harmonization Control & No multi-site harmonization applied (Raw) & 30 / 33 (90.9\%) \\
 & Harmonization applied (ComBat / Covariates) & 3 / 33 (9.1\%) \\
\midrule
Uncertainty \& Calibration & Probability calibration reported (ECE / Brier) & 1 / 33 (3.0\%) \\
 & Uncertainty quantification reported (Conformal / Sets) & 2 / 33 (6.1\%) \\
\midrule
External Validation & Tested on independent external clinical cohort & 5 / 33 (15.2\%) \\
\bottomrule
\end{tabular}
\end{table}

\subsection{Reproducibility Specification}
\label{sec:reproducibility}

Experiments were conducted in Python 3.11.9 using scikit-learn 1.5.2, PyTorch 2.14.0, LightGBM 4.7.0, CatBoost 1.2.10, XGBoost 2.1.4, Nilearn 0.10.4, and neuroCombat 0.2.12. Pseudo-random number generators were pinned to seed 42 (verified across seeds 42, 123, 456, 789, 101112). Code, test suites (44/44 passing unit tests), and reproduction commands are available at: \url{https://github.com/Mohit-ccreate/autism}.

% -----------------------------------------------------------------------
% Section 7: Discussion and Methodological Checklist
% -----------------------------------------------------------------------
\section{Discussion and Methodological Evaluation Checklist}
\label{sec:discussion}

Our findings demonstrate that computational screening in autism faces distinct structural failure modes across modalities. In behavioral questionnaires, near-perfect accuracy is an arithmetic artifact of re-learning integer scoring rules, providing no incremental utility over standard paper cutoffs. In resting-state fMRI, functional connectomes retain strong scanner fingerprints (65--76\% decoding accuracy), while biological diagnostic signals remain modest (LOSO AUROC 0.61--0.70). Furthermore, conformal decision support reveals that scanner distribution shift induces marginal under-coverage, precluding turnkey clinical deployment.

To prevent future methodological vulnerabilities, we propose a 14-item consensus evaluation checklist:
\begin{enumerate}
    \item \textbf{Target Derivation Audit:} Explicitly verify whether binary diagnostic targets are mathematical functions of input survey items.
    \item \textbf{Demographics-Only Baseline:} Benchmark models on demographic covariates alone to quantify circular performance inflation.
    \item \textbf{Duplicate Record Screening:} Audit identical and near-duplicate records within and across developmental cohorts.
    \item \textbf{Group-Aware Partitioning:} Constrain identical feature vectors ($d=0$) to the same cross-validation fold.
    \item \textbf{Scoring Guidance Alignment:} Distinguish between published clinical referral cutoffs and repository-engineered thresholds.
    \item \textbf{Hardware Decodability Probe:} Measure scanner decodability against majority-site base rates prior to diagnostic modeling.
    \item \textbf{Out-of-Site Evaluation:} Enforce Leave-One-Site-Out (LOSO) cross-validation for all multi-center neuroimaging benchmarks.
    \item \textbf{In-Fold Feature Selection:} Strictly confine all feature selection, scaling, and dimension reduction to training partitions.
    \item \textbf{Inductive Harmonization:} Fit harmonization parameters (e.g., ComBat) exclusively on training sites to prevent transductive leakage.
    \item \textbf{Finite-Sample Permutation Tests:} Bound permutation $p$-values via $p = (1 + \text{count}) / (1 + B)$ to avoid reporting invalid $p=0$.
    \item \textbf{Probability Calibration:} Report Expected Calibration Error (ECE), Brier scores, and reliability curves alongside discrimination metrics.
    \item \textbf{Uncertainty Quantification:} Implement set-valued predictions or conformal triage to identify ambiguous borderline cases.
    \item \textbf{Power-Aware Interval Reporting:} Report exact Clopper-Pearson coverage intervals and state low power at small sample sizes.
    \item \textbf{Open Reproducibility Artifacts:} Release end-to-end execution scripts, pinned seeds, environment logs, and unit test suites.
\end{enumerate}

% -----------------------------------------------------------------------
% Section 8: Limitations and Future Work
% -----------------------------------------------------------------------
\section{Limitations and Future Work}
\label{sec:limitations}

Several limitations contextualize our conclusions:
\begin{enumerate}
    \item \textbf{Public Questionnaire Repositories:} The UCI and Kaggle screening datasets reflect online web-app triage responses rather than comprehensive clinical evaluations. Our finding of circularity does not invalidate parent-report screening, but confirms that ML models trained on these specific repositories provide zero incremental value over simple addition.
    \item \textbf{Quality-Filtered Neuroimaging Sample ($N=854$):} Our cohort comprises 854 participants with complete CC200 timeseries, fewer than the 871 subjects in Abraham et al.~\cite{abraham2017} due to archive download corruption in 2 subjects and NaN matrix entries in 15 subjects. Validation on ABIDE-II was precluded by unavailable matching preprocessed derivatives (HTTP 404).
    \item \textbf{Autoencoder Implementation:} Our deep autoencoder represents a standard PyTorch multi-layer perceptron architecture, which approximates Heinsfeld et al.~\cite{heinsfeld2018} without proprietary layer-wise pre-training.
    \item \textbf{Harmonization Residuals:} While our paired comparison demonstrates no statistically detectable benefit from ComBat ($\Delta = \CombatDelta$, $p = 1.0000$), our observational setup cannot completely exclude minor residual transductive effects.
    \item \textbf{Performance Clustering:} Overlapping 95\% confidence intervals across the top five models (AUROC 0.67--0.70) indicate statistical indistinguishability; the leaderboard represents clustered tiers rather than a strict ranking.
    \item \textbf{Meta-Audit Human Verification:} Literature meta-audit metrics rely on automated extraction; 23 flagged rows remain pending human verification.
\end{enumerate}

% -----------------------------------------------------------------------
% Section 9: Conclusion
% -----------------------------------------------------------------------
\section{Conclusion}
\label{sec:conclusion}

This study conducted a rigorous methodological audit and benchmark of machine learning in autism screening. We demonstrated that near-perfect questionnaire classification is an arithmetic artifact of thresholding item sums, while rs-fMRI connectomics on ABIDE-I achieves modest, above-chance classification under LOSO (\LosoHeadlineAcc\% accuracy, \LosoHeadlineAUROC\ AUROC) without consistent random-CV inflation or ComBat benefit. Functional connectomes decode acquisition center with 65--76\% accuracy against a \AbideMajorityBaseRate\% base rate. Finally, split conformal prediction yields 87.00\% marginal coverage at nominal 90\%, falling short due to inter-scanner distribution shift. Rigorous out-of-distribution validation, transparent data hygiene, and uncertainty-aware decision support must supersede un-audited accuracy claims.

% -----------------------------------------------------------------------
% Declarations & Statements
% -----------------------------------------------------------------------
\section*{Declarations}
\subsubsection*{Ethics Approval and Data Governance}
Ethics approval and informed consent were secured by the original ABIDE contributing acquisition sites under local Institutional Review Board (IRB) protocols, with neuroimaging data shared openly in fully de-identified form. The behavioral screening datasets (UCI Adult, Adolescent, Child, and Kaggle Toddler) are public, de-identified secondary research records that do not constitute human subjects research requiring local institutional review. This study represents a methodological audit and algorithmic reproducibility benchmark, not a medical diagnostic device or clinical trial.

\subsubsection*{Competing Interests}
The authors declare that they have no competing interests.

\subsubsection*{Funding}
No external grant funding was received for this study.

\subsubsection*{Data and Code Availability}
All datasets are publicly accessible. Code, processed result matrices, and replication scripts are hosted at: \url{https://github.com/Mohit-ccreate/autism}.

\subsubsection*{AI-Assisted Research Statement}
AI assistance (large language model interaction) was utilized for preliminary literature search extraction passes across the 33 audited papers, automated syntax formatting, and code refactoring. As transparently reported in Section~\ref{sec:audit}, free-text accuracy strings diverged across blind extraction passes (agreeing on only 2 of 33 papers), and 23 rows remain flagged for human verification. All statistical calculations, empirical benchmark executions, and final text interpretations were reviewed, audited, and verified by the authors.

% -----------------------------------------------------------------------
% References
% -----------------------------------------------------------------------
\bibliographystyle{splncs04}
\bibliography{references}

\end{document}
'''

with open('final_overleaf/main.tex', 'w', encoding='utf-8') as f:
    f.write(tex_content.strip() + '\n')

print("Successfully written final_overleaf/main.tex!")
