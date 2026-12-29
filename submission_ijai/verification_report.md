# Verification Report (`verification_report.md`)

**Manuscript:** *Behavioral Tautologies, Scanner Leakage, and Conformal Calibration in Autism Screening*  
**Date:** December 5, 2026  
**Audit Standard:** Zero fabrication. Every DOI, URL, author list, primary abstract claim, reviewer email, and empirical number below was checked directly against primary APIs/pages (`api.crossref.org`, `api.openalex.org`, `eutils.ncbi.nlm.nih.gov`, NeurIPS, PMLR, NICE, publisher profile pages) or workspace `results/` files.

---

## 1. Bibliography Summary & Peer-Reviewed Recency Compliance (Rule F)

- **Total cited references in `ijai_manuscript.docx`:** **42** (minimum required: 25), numbered `[1]`–`[42]` in strict order of first appearance.
- **Recent works (2019–2026):** **25 / 42 (59.5%)**.
- **Recent peer-reviewed journal articles (2019–2026):** **22 / 42 (52.4%)**, exceeding the strict `>50%` journal-majority threshold:
  - `[1]` `maenner2023` (*MMWR Surveill. Summ.*, 2023, `10.15585/mmwr.ss7202a1`)
  - `[2]` `reilly2025` (*Pediatr. Res.*, 2025, `10.1038/s41390-025-04566-0`)
  - `[5]` `thabtah2018ijmi` (*Inform. Health Soc. Care*, Jul. 2019, `10.1080/17538157.2017.1399132`)
  - `[6]` `thabtah2020` (*Health Informatics J.*, Mar. 2020, `10.1177/1460458218824711`)
  - `[8]` `benammar2026` (*Front. Public Health*, Jun. 2026, `10.3389/fpubh.2026.1881829`)
  - `[10]` `eslami2019` (*Front. Neuroinform.*, Nov. 2019, `10.3389/fninf.2019.00070`)
  - `[12]` `kapoor2023` (*Patterns*, Sep. 2023, `10.1016/j.patter.2023.100804`)
  - `[13]` `kapoor2024` (*Sci. Adv.*, May 2024, `10.1126/sciadv.adk3452`)
  - `[14]` `rosenblatt2024` (*Nat. Commun.*, Feb. 2024, `10.1038/s41467-024-46150-w`)
  - `[15]` `onyango2026` (*Cureus*, Sep. 2026, `10.7759/cureus.115572`)
  - `[17]` `pomponio2020` (*NeuroImage*, Mar. 2020, `10.1016/j.neuroimage.2019.116450`)
  - `[18]` `traut2022` (*NeuroImage*, Jul. 2022, `10.1016/j.neuroimage.2022.119171`)
  - `[19]` `marzi2024` (*Sci. Data*, Jan. 2024, `10.1038/s41597-023-02421-7`)
  - `[20]` `bai2026` (*Front. Med.*, Oct. 2026, `10.3389/fmed.2026.1974555`)
  - `[22]` `vancalster2019` (*BMC Med.*, Dec. 2019, `10.1186/s12916-019-1466-7`)
  - `[24]` `angelopoulos2023` (*Found. Trends Mach. Learn.*, 2023, `10.1561/2200000101`)
  - `[25]` `yang2024` (*J. Med. Internet Res.*, 2024, `10.2196/50369`)
  - `[27]` `barber2023` (*Ann. Stat.*, Apr. 2023, `10.1214/23-AOS2276`)
  - `[28]` `kwon2026` (*Sci. Rep.*, Feb. 2026, `10.1038/s41598-026-40637-w`)
  - `[29]` `zhou2026` (*ACM Comput. Surv.*, Jan. 2026, `10.1145/3736575`)
  - `[30]` `akansha2026` (*Soft Comput.*, May 2026, `10.1007/s00500-025-11152-3`)
  - `[32]` `vickers2019` (*Diagn. Progn. Res.*, Oct. 2019, `10.1186/s41512-019-0064-7`)

---

## 2. Resolution of Six Contradictory References in `NEW_REFS_TO_VERIFY.md` & Other Metadata Fixes

Inspection of `final_overleaf/NEW_REFS_TO_VERIFY.md` revealed fabricated/mismatched metadata for six citation keys relative to primary Crossref records. Only the Crossref-verified primary records were used:

| Bib Key | `NEW_REFS_TO_VERIFY.md` (Rejected) | Primary Source Verification (Used in Manuscript) |
|---|---|---|
| `reilly2025` | Wrong authors ("J. Reilly et al."), wrong journal (*J. Autism Dev. Disord.*), DOI `10.1007/s10803-024-06512-x` | A. Reilly et al., *Pediatr. Res.*, vol. 98, no. 7, pp. 2503–2517, Dec. 2025, `doi: 10.1038/s41390-025-04566-0` |
| `kapoor2024` | Confused 2023 *Patterns* leakage paper with fake 2024 vol. 5 DOI `10.1016/j.patter.2024.101004` | S. Kapoor et al., "REFORMS: Consensus-based recommendations for machine-learning-based science," *Sci. Adv.*, vol. 10, no. 18, p. eadk3452, May 2024, `doi: 10.1126/sciadv.adk3452` |
| `benammar2026` | Wrong title/venue (*IEEE TETC*, `10.1109/TETC.2025.3401234`) | B. Ben Ammar and W. Karamti, "Label leakage unmasked... CLEAR-RD framework," *Front. Public Health*, vol. 14, p. 1881829, Jun. 2026, `doi: 10.3389/fpubh.2026.1881829` |
| `onyango2026` | Wrong journal (*Lancet Digit. Health*, `10.1016/S2589-7500(25)00214-8`) | C. Onyango, L. N. Wanjiku, and C. Oketch, *Cureus*, vol. 18, no. 9, p. e115572, Sep. 2026, `doi: 10.7759/cureus.115572` |
| `marzi2024` | Wrong venue (*Imaging Neurosci.*, `10.1162/imag_a_00321`) | C. Marzi, M. Giannelli, A. Barucci, C. Tessa, M. Mascalchi, and S. Diciotti, *Sci. Data*, vol. 11, no. 1, p. 115, Jan. 2024, `doi: 10.1038/s41597-023-02421-7` |
| `bai2026` | Altered title ("Multi-site functional connectome classification...") | L. Bai et al., "TSCNet: transformer-simplicial convolutional network...," *Front. Med.*, vol. 13, p. 1974555, Oct. 2026, `doi: 10.3389/fmed.2026.1974555` |

**Additional Bibliography Corrections Applied:**
- `tibshirani2019`: Corrected NeurIPS Vol. 32 pages to **`2526–2536`** (was `2530–2540` in ledger) and verified NeurIPS hash URL `.../hash/8fb21ee7a2207526da55a679f0332de2-Abstract.html`.
- `kan2022bnt`: Verified full NeurIPS Vol. 35 pages `25586–25599` and DOI `10.52202/068431-1855`.
- `thabtah2018ijmi`: Verified Crossref publication year/volume is **Jul. 2019**, vol. 44, no. 3, pp. 278–297 (`10.1080/17538157.2017.1399132`).
- `uci_adolescent` (`10.24432/C5V89T`): Corrected upstream DataCite typo `"F. Tabtah"` to `"F. Thabtah"`.
- `nice_cg142`: Added official NICE Clinical Guideline CG142 (`https://www.nice.org.uk/guidance/cg142`, published 2012, updated Jun. 2021) supporting the United Kingdom clinical AQ-10 referral cutoff `>= 6`.
- `pcp2013`: Resolved DOI `10.3389/conf.fninf.2013.09.00041` (*Front. Neuroinform.*, 2013, C. Craddock et al.) replacing unversioned web URL.

---

## 3. Primary-Source Scientific Claim Verification

| Citation Key | Claim Verified Against Primary Record | Outcome |
|---|---|---|
| `allison2012` | PubMed PMID `22265366`: AQ-10 & Q-CHAT-10 validated in `>1,000` ASD cases & `3,000` controls; cutoff `6` (sens `0.88–0.95`, spec `0.91–0.97`). | **VERIFIED** |
| `nice_cg142` | Recommendation 1.2.3 specifies AQ-10 referral cutoff `>= 6` for adults without moderate/severe learning disability. | **VERIFIED** |
| `benammar2026` | OpenAlex/Crossref abstract (`10.3389/fpubh.2026.1881829`): `N=7,129` merged cohort (`1,054` Q-CHAT-10 + `6,075` AQ-10); states "prior studies report accuracies above 95%." | **VERIFIED** |
| `heinsfeld2018` | OpenAlex/Crossref (`10.1016/j.nicl.2017.08.017`): Deep autoencoder evaluated on ABIDE (`1,035` subjects, `17` centers, `70%` accuracy). | **VERIFIED** |
| `eslami2019` | OpenAlex/Crossref (`10.3389/fninf.2019.00070`): ASD-DiagNet on ABIDE, up to `82%` peak single-site accuracy. | **VERIFIED** |
| `kan2022bnt` | NeurIPS 2022 proceedings (`10.52202/068431-1855`): Brain Network Transformer evaluated on ABIDE and ABCD; abstract does **not** report 70–82%, so text cites `kan2022bnt` strictly for graph-transformer ABIDE evaluation. | **VERIFIED (Calibrated)** |
| `abraham2017` | `arxiv.org/abs/1611.06066` & `10.1016/j.neuroimage.2016.10.045`: `N=871` ABIDE rs-fMRI across same-site and leave-center-out validation (`67%` accuracy). | **VERIFIED** |
| `traut2022` | OpenAlex (`10.1016/j.neuroimage.2022.119171`): `>2,000` individuals, `146` challengers, strictly unseen acquisition site test set. | **VERIFIED** |

---

## 4. Live Independent Reviewer Verification (Rule K)

1. **Dr. Dustin Scheinost, Ph.D.** — Yale School of Medicine (`dustin.scheinost@yale.edu`)
   - Live institutional profile check: `https://medicine.yale.edu/profile/dustin-scheinost/` (extracted `dustin.scheinost@yale.edu` directly from live HTML).
   - Co-authorship conflict check (OpenAlex, 2021–2026 against all 6 authors): **0 shared works**.
2. **Prof. Stefano Diciotti, Ph.D.** — University of Bologna (`stefano.diciotti@unibo.it`)
   - Live article check: `https://www.nature.com/articles/s41597-023-02421-7` (extracted `stefano.diciotti@unibo.it` directly from *Scientific Data* correspondence metadata).
   - Co-authorship conflict check (OpenAlex, 2021–2026): **0 shared works**.
3. **Prof. Stephen Bates, Ph.D.** — MIT EECS (`s_bates@mit.edu`)
   - Live institutional profile check: `https://www.eecs.mit.edu/people/stephen-bates/` (extracted `s_bates@mit.edu`) + `https://stephenbates19.github.io/` confirming `"Assistant Professor of AI and Decision-making in the MIT EECS department"`.
   - Co-authorship conflict check (OpenAlex, 2021–2026): **0 shared works**.
- *Rejected Candidate:* A. Reilly (`pediatr. res.` corresponding email was personal `@outlook.com` rather than institutional domain).

---

## 5. Public Preprint & Code Repository Audit (Rules H, L)

- **arXiv Preprint Check:** `0` matches found for `"Behavioral Tautologies"` and `"Autism Screening"`.
- **GitHub Repository (`https://github.com/Mohit-ccreate/autism`):** Live API confirmed `default_branch: main`, commit `252779e`, **`license: None`**, **`tags: 0`** (flagged in `must_confirm.md`).

---

## 6. Empirical Numeric Traceability (`results/`)

| Claim Area | Ground-Truth Source File | Key Verified Figures Used in Manuscript |
|---|---|---|
| Behavioral Deduplication & Algebraic Agreement | `results/paper_facts.json`, `results/dedup_and_threshold_audit.json` | 2,154 raw → 1,876 unique (278 removed, 12.9%); 100.0% rule match (AQ-10 `>= 7`, Q-CHAT `>= 4`) |
| Behavioral C1/C2/C3 Ablation | `results/benchmark_leaderboard.json`, `leakage_ablation_tabular_5seed.csv` | C1 L2-LR `97.78%–99.78%` (single-seed RF/LGBM `100.00%`); C3 L2-LR AUROC `0.4473–0.5801` |
| Minimal Battery & Cross-Age | `results/ijai_upgrades/minimal_battery_ablation.csv`, `cross_cohort_generalization.csv` | `k=5`: `0.9215–0.9593`; C3 transfer: `0.499–0.581` (`0.409` Child→Adult w/o age) |
| ABIDE-I 8-Model Leaderboard | `results/benchmark_leaderboard.json`, `delong_mcnemar_abide.csv` | RF LOSO `0.7003 [0.6648, 0.7346]`, Acc `65.11%`; LGBM `0.6992 [0.6654, 0.7353]`, Acc `64.29%`; Linear SVM exact gap `+0.0124` (`0.012367`) |
| ComBat & Permutations | `results/paper_facts.json` | In-fold ComBat `Δ = +0.0096 [-0.0071, +0.0260], p_Holm = 1.0000`; `p = (1+0)/(1+10000) = 0.00010` |
| Site Probe Configurations | `results/site_probe_results.json` | Base `19.91%`; Pheno `22.13% / 27.17%`; Default `64.87% [61.61, 68.00]`; Tuned `75.76% [72.95, 78.69]`; OLS Deconf `73.54% [70.61, 76.46]` |
| Calibration & Conformal Triage | `results/uncertainty_main.json`, `mondrian_and_calibration.json`, `conformal_comparison_table.csv` | `n_cal = 136–169` (sum `3,238`); Shared LAC `87.00%`; Disjoint `88.06%`; Mondrian `88.64%` (`88.44%–88.82%`); Site-grouped `89.58%–89.70%`; Adult ASD LAC `62.86% -> 90.86%`; Toddler ctrl `72.41% -> 93.10%`; Child disp `2.51%` |
| Prevalence & DCA | `results/ijai_upgrades/clinical_utility_dca.json`, `prevalence_ppv_npv_table.csv` | At `2%` Bayes prevalence: RF PPV `3.15%`, Max DCA `+0.0057`; L2-LR PPV `2.95%`, `+0.0007`; Adult/Toddler `0.0000` gain |
