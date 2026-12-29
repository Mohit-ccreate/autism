# READ ME FIRST — Final IAES IJ-AI Submission Guide

> **Pre-Submission Action Required:** Confirm the ICICC-2027 paper is withdrawn in the conference system before submitting.

## 1. File to Upload & Portal Fields to Copy
- **Primary Manuscript File (Word Upload):** `ijai_manuscript_final_with_photos.docx` (already contains all 6 `3 x 4 cm` author portraits on Pages 9–10; no extra photo script needed—keep `insert_photos.py` only for future edits).
- **Overleaf / LaTeX Source Package (if requested):** `ijai_overleaf_FINAL.zip` (`3.54 MB`; unzip root contains `main.tex`, `references.bib`, `iaesarticle.cls`, `IEEEtran.bst`, `CC.png`, `figures/`, `photos/`, and `compiled/main.pdf`).
- **Metadata Copy Sheet:** Copy Title, Abstract, Keywords, and the exact 6-author order (`Ratna Patil, Yogita Sinkar, Mohit Agrawal [Corresponding Author], Tanay Agrawal, Shreyash Bhandare, Vibhav Bagade`) from `portal_fields.txt`. Note official second affiliation: *Vidya Pratishthan's Kamalnayan Bajaj Institute of Engineering and Technology*.
- **GitHub Archive Reference:** `https://github.com/Mohit-ccreate/autism` (branch `main`, tag `v1.0-ijai`, commit `fbda176f1ca4c7e7e464617a40fd6600117b875f`). Zenodo metadata template: `zenodo.json`.

## 2. Step-by-Step IJ-AI OJS Portal Submission Checklist
1. **Select Section:** Choose **Machine Learning**.
2. **Upload Manuscript:** Upload `ijai_manuscript_final_with_photos.docx` as the *Article Text*.
3. **Enter Author & Paper Metadata:** Paste Title, 194-word Abstract, 7 Keywords, and all 6 authors in exact portal order from `portal_fields.txt`.
4. **Paste Comments to the Editor:** Paste the entire text of `editor_comments_FINAL.txt` into the *Comments for the Editor* box (discloses withdrawn ICICC-2027 conference preliminary work, AI disclosure, and GitHub commit).
5. **Enter Suggested Peer Reviewers:** Enter all 3 independent reviewers listed in `portal_fields.txt` (`dustin.scheinost@yale.edu`, `stefano.diciotti@unibo.it`, `s_bates@mit.edu`).

## 3. Optional Pre-Upload Originality Screen
- Local body-prose n-gram overlap checks passed (`<10%` single baseline, `<13%` union; details in `checks.md`), though running a final institutional **Turnitin / iThenticate** check on `ijai_manuscript_final_with_photos.docx` (with Bibliography & Small Quotes excluded) is recommended before final click-to-submit.
