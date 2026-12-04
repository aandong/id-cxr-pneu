# Datasheet for Datasets: Indonesian Primary Chest X-Ray Pneumonia Test Dataset (ID-CXR-Pneu-Test)

> Structured following Gebru et al. (2021), *Datasheets for Datasets*, Communications of the ACM, 64(12), 86–92.
> Maintainer & Source Profile: [`https://github.com/aandong`](https://github.com/aandong)

---

## 1. Motivation

**For what purpose was the dataset created?**
To provide a reproducible, leakage-free, duplicate-free **held-out evaluation benchmark** of real-world Indonesian clinical chest radiographs (CXRs) for binary pneumonia classification (`NORMAL` vs. `PNEUMONIA`). Most public pneumonia benchmarks (such as Kermany et al., 2018) consist exclusively of pediatric radiographs from a single tertiary center outside Southeast Asia; models achieving >97% accuracy on pediatric benchmarks frequently drop to ~86–90% on adult/mixed-age Indonesian referral-hospital radiographs due to domain shift, scanner heterogeneity, and background thoracic comorbidities (e.g., fibrosis, chronic infiltration).

**Who created the dataset and on behalf of which entity?**
Curated by **Wahyu Andi Saputra** ([`https://github.com/aandong`](https://github.com/aandong)) and the Medical Computer Vision research group at the Department of Informatics Engineering, Faculty of Informatics, **Telkom University Purwokerto**, Central Java, Indonesia, in collaboration with clinical radiology departments at regional referral hospitals in Banyumas Regency, Central Java.

**Who funded the creation of the dataset?**
Supported by national competitive research grants from the Republic of Indonesia:
- DRTPM, Kemendikbudristek RI (2024): Grant No. `108/E5/PG.02.00.PL/2024-062/LL6/PB/AL.04/2024`.
- DPPM, Kemdiktisaintek RI (2025): Grant No. `125/C3/DT.05.00/PL/2025;7925/LL4/PG/2025`.

---

## 2. Composition

**What do the instances that comprise the dataset represent?**
Each instance is a single full-resolution posterior-anterior (PA) or anterior-posterior (AP) thoracic radiograph (chest X-ray) stored as a JPEG image and paired with a binary clinical archive label (`NORMAL` or `PNEUMONIA`).

**How many instances are there in total?**
- **Released clean held-out test set:** **1,332 unique images** (`603 NORMAL`, `729 PNEUMONIA`) across **1,145 unique patient clusters** (`1,332` unique SHA-256 digests).
- **Parent canonical corpus (non-public):** 9,026 images (`4,108 NORMAL`, `4,918 PNEUMONIA`) across 7,633 unique clusters, partitioned 70:15:15 (`6,319` train / `1,355` val / `1,352` raw test). From the raw 1,352 test split, `16` exact-MD5 same-class duplicate copies and `4` cross-class label-conflict files (`2` byte-identical pairs) were removed to produce the released `1,332`-image benchmark.

**Does the dataset contain all possible instances or is it a sample?**
It is a cleaned, stratified **15% held-out sample** of the 9,026-image canonical primary hospital corpus, sampled at the **patient/MD5 cluster level** (`seed=42`) to prevent cross-split leakage.

**What data does each instance consist of?**
- One JPEG radiograph with a random class-blind filename (`cxr_<12-hex>.jpg`), native full resolution (width `788–3404` px, height `858–3317` px, median `2140 × 2155` px; 847 `RGB` and 485 `L` grayscale), and lossless embedded EXIF/XMP/JPEG Comment attribution pointing to `https://github.com/aandong`.
- One corresponding row in `metadata.csv` containing opaque sample ID, relative path, binary label, opaque patient cluster token, image geometry, color mode, file size, SHA-256 hash, and `source_url` (`https://github.com/aandong`).

**Are there any errors, sources of noise, or redundancies in the dataset?**
- **Exact duplicates & cross-class byte conflicts:** Audited and removed prior to release (`0` exact duplicates and `0` cross-class byte conflicts remain in the released 1,332 images).
- **Archive label ambiguity:** Multi-model consensus auditing in the companion study indicates approximately ~5.5% inherent label ambiguity in routine clinical archive labels (e.g., non-pneumonia comorbidities such as fibrosis or cardiomegaly).
- **Heterogeneous acquisition encoding:** Images come from multiple clinical X-ray pipelines, resulting in mixed 3-channel `RGB` (847) and 1-channel `L` grayscale (485) JPEGs and varying aspect ratios.

**Is the dataset self-contained?**
Yes. All metadata, verification scripts, and checksums reside in this repository; full-resolution images (`NORMAL/` and `PNEUMONIA/`) are distributed via the companion Google Drive link in `README.md`.

**Does the dataset contain data that might be considered confidential or personally identifiable?**
The **raw clinical archive** contained patient identifiers in a subset of filenames. **All released files** strip every filename identifier into random class-blind hex IDs (`cxr_<12-hex>.jpg`), strip all prior EXIF/IPTC/comment headers (retaining only sanitized dataset attribution to `https://github.com/aandong`), replace patient identifiers with opaque cluster tokens (`CLST_XXXX`), and omit all local server paths. If any residual burned-in pixel text overlay is discovered in any image, please report it to the maintainer for immediate removal and re-issuance.

---

## 3. Collection Process

**How was the data acquired?**
Retrospectively collected from digital radiology archives at Indonesian regional referral hospitals in Central Java (**RSUD Prof. Dr. Margono Soekarjo** and **RSUD Banyumas**) as part of an IRB-approved medical imaging research program.

**What mechanisms or procedures were used to collect the data?**
Radiographs were exported from hospital PACS/clinical imaging archives as JPEG files grouped by diagnostic category (`NORMAL` vs. `PNEUMONIA`) according to clinical radiology records.

**Over what timeframe was the data collected?**
Clinical archive acquisition and curation took place primarily across **2022–2024**, with ethics approvals and regional permits granted in July–August 2024.

**Were any ethical review processes conducted?**
Yes:
- Health Research Ethics Committee, RSU Banyumas: **No. `259/KEPK-RSUDBMS/VII/2024`**.
- Regional Research Clearance, DPMPTSP Banyumas, Indonesia: **No. `070.1/418/OL/VIII/2024`**.

---

## 4. Preprocessing, Cleaning, and Labeling

**Was any preprocessing/cleaning/labeling done?**
- **Preservation of native pixels:** No resizing, cropping, histogram equalization, re-encoding, or artificial augmentation was applied to the released test images. Lossless JPEG segment injection embeds attribution metadata (EXIF/XMP/COM → `https://github.com/aandong`) while keeping decoded pixel arrays 100% bit-for-bit identical.
- **Leakage-free splitting & deduplication:** The parent 9,026-image corpus was grouped by normalized patient identifier and exact-MD5 hash (union-find clustering) before stratified 70:15:15 splitting (`seed=42`). Within the 15% test split (`1,352` raw), `16` same-class exact-MD5 duplicates and `4` cross-class label-conflict files were removed, yielding `1,332` strictly unique images.
- **De-identification:** Filenames are remapped to random class-blind IDs (`cxr_<12-hex>.jpg`), and only sanitized metadata columns are published.

**Is the software used to prepare the release available?**
Yes — `scripts/prepare_public_release.py` and `scripts/verify_dataset.py` are included in this repository.

---

## 5. Uses

**Has the dataset been used for any tasks already?**
The parent 9,026-image corpus has been used in:
- Automated lung ROI extraction and CNN pneumonia classification (Hidayah & Saputra, IEEE ICICyTA 2025, DOI: `10.1109/ICICyTA68677.2025.11362507`).
- Bi-objective hyperparameter optimization (BI-WOA), cross-framework CNN sensitivity analysis, and leakage/label-noise auditing.
- Pixel-level image augmentation and out-of-distribution (OOD) calibration studies.

**What other tasks could the dataset be used for?**
- External validation of chest X-ray pneumonia classifiers trained on Western/pediatric datasets (cross-domain generalization & domain shift evaluation).
- Calibration (ECE/Brier score), OOD detection, and explainability (Grad-CAM / saliency alignment) benchmarking.
- Educational exercises in medical deep learning evaluation, class-imbalance metrics (AUROC, AUPRC, macro-F1), and cluster-aware bootstrap confidence intervals.

**What tasks should the dataset NOT be used for?**
- **Not for clinical deployment or patient diagnosis** without prospective clinical trials and regulatory clearance.
- **Not for re-identification attempts** or linkage against external hospital records.
- **Not for commercial redistribution or proprietary clinical product training** under the CC BY-NC 4.0 data license without explicit written permission.

---

## 6. Distribution

**How will the dataset be distributed?**
- **Metadata, documentation, checksums, and code:** Public GitHub repository at [`https://github.com/aandong/id-cxr-pneu`](https://github.com/aandong/id-cxr-pneu) (< 1 MB).
- **Full-resolution JPEG images:** External **Google Drive** link published in `README.md` (`NORMAL/` and `PNEUMONIA/`, ~2.51 GiB total; verified against `SHA256SUMS.txt` via `scripts/verify_dataset.py`).

**Under what license will the dataset be distributed?**
- Data & documentation: **CC BY-NC 4.0** (Attribution-NonCommercial 4.0 International).
- Utility scripts: **MIT License**.

---

## 7. Maintenance

**Who is supporting/hosting/maintaining the dataset?**
Wahyu Andi Saputra, Department of Informatics Engineering, Telkom University Purwokerto ([`https://github.com/aandong`](https://github.com/aandong) · `andiwahyu@telkomuniversity.ac.id`).

**How can the maintainer be contacted?**
Via GitHub ([`https://github.com/aandong`](https://github.com/aandong)) or email at `andiwahyu@telkomuniversity.ac.id`.

**Will the dataset be updated or versioned?**
Yes, using Semantic Versioning (`v1.0.0`, `v1.1.0`, etc.). Any takedown, correction, or metadata refinement will be published as a new tagged release with a changelog.
