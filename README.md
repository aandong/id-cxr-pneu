# Indonesian Primary Chest X-Ray Pneumonia Test Dataset (ID-CXR-Pneu-Test)

[![Maintainer](https://img.shields.io/badge/Maintainer-github.com%2Faandong-181717?logo=github)](https://github.com/aandong)
[![Modality](https://img.shields.io/badge/Modality-Chest%20X--Ray%20(PA%2FAP)-blue)](https://github.com/aandong)
[![Samples](https://img.shields.io/badge/Images-1%2C332%20(Clean%20Full--Res%20JPEG)-brightgreen)](https://github.com/aandong)
[![Split](https://img.shields.io/badge/Split-15%25%20Held--Out%20Test-informational)](https://github.com/aandong)
[![Leakage](https://img.shields.io/badge/Leakage%20%26%20Duplicates-0%25%20Verified-success)](https://github.com/aandong)
[![Ethics](https://img.shields.io/badge/Ethics-KEPK%20Approved-purple)](https://github.com/aandong)
[![Data%20License](https://img.shields.io/badge/Data%20License-CC%20BY--NC%204.0-lightgrey)](LICENSE)
[![Code%20License](https://img.shields.io/badge/Code%20License-MIT-lightgrey)](LICENSE)

A curated, de-identified, duplicate-free **held-out test set** of **1,332 full-resolution chest radiographs (CXRs)** for binary pneumonia classification (`NORMAL` vs. `PNEUMONIA`), derived from an Indonesian multi-hospital primary clinical cohort in Central Java, Indonesia, maintained by **Wahyu Andi Saputra** ([`https://github.com/aandong`](https://github.com/aandong)).

This repository provides the sanitized **15% testing partition** (patient-level and exact-MD5 grouped, `seed=42`) from a 9,026-image primary hospital corpus, together with standardized metadata (`metadata.csv`), cryptographic checksums (`SHA256SUMS.txt`), lossless embedded image attribution metadata (EXIF/XMP/JPEG Comment pointing to `https://github.com/aandong`), and PyTorch/Python verification & DataLoader utilities.

> **Clinical Disclaimer:** This dataset is intended strictly for **non-commercial academic research, benchmarking, and educational purposes**. It is **not** a certified medical device and must not be used for primary clinical diagnosis or treatment decisions.

---

## 1. Key Highlights

- **Primary Indonesian Clinical Cohort:** Real-world clinical chest radiographs collected from regional referral hospitals in Central Java, Indonesia (**RSUD Prof. Dr. Margono Soekarjo** and **RSUD Banyumas**), capturing adult and mixed-age hospital imaging characteristics distinct from Western pediatric benchmarks (e.g., Kermany et al., 2018).
- **Strict Leakage-Free & Duplicate-Free Split:** Extracted via stratified **70:15:15** splitting (`seed=42`) with **patient-level and exact-MD5 grouping** across the 9,026-image source corpus — verified **0 cross-split patient cluster overlap**, **0 cross-split MD5 overlap**, **0 within-test exact duplicates**, and **0 cross-class label conflicts** (`1,332` unique SHA-256 digests across `1,145` unique patient clusters).
- **Class-Blind Random Filenames:** Every image uses a random 12-hex opaque identifier (`cxr_<12-hex>.jpg`) with **zero** patient identifiers and **zero** class keywords (`normal`/`pneumonia`) in the filename.
- **Native Full Resolution & Lossless Attribution Metadata:** Preserves original clinical JPEG pixel bitstreams bit-for-bit (median `2140 × 2155` px; range `788–3404` px width, `858–3317` px height). All prior EXIF/IPTC/comment headers were stripped and replaced losslessly with sanitized attribution metadata (EXIF, XMP, and JPEG Comment) pointing to [`https://github.com/aandong`](https://github.com/aandong) (repository: [`id-cxr-pneu`](https://github.com/aandong/id-cxr-pneu)).

---

## 2. Dataset Summary & Statistics

### Source Corpus vs. Released Clean Test Split

| Partition | `NORMAL` | `PNEUMONIA` | Total Images | Notes | Released Here |
| :--- | ---: | ---: | ---: | :--- | :---: |
| Training (70%) | 2,876 | 3,443 | 6,319 | Parent corpus (non-public) | No |
| Validation (15%) | 615 | 740 | 1,355 | Parent corpus (non-public) | No |
| Raw Testing (15%) | 617 | 735 | 1,352 | Before MD5 deduplication & conflict removal | — |
| **Released Clean Testing** | **603** | **729** | **1,332** | **-16 exact duplicates, -4 cross-class conflicts** | **Yes** |

### Released Test Set Technical Profile (`N = 1,332`)

| Metric | `NORMAL` | `PNEUMONIA` | Combined (`TESTING`) |
| :--- | ---: | ---: | ---: |
| Images (`N`) | 603 (45.27%) | 729 (54.73%) | **1,332 (100%)** |
| Unique Patient Clusters | 596 | 549 | **1,145** |
| Unique SHA-256 Digests | 603 | 729 | **1,332 (0 duplicates)** |
| Image Format | `.jpg` (100%) | `.jpg` (100%) | `.jpg` (100%) |
| Width (min / median / max, px) | 1,062 / 2,304 / 3,404 | 788 / 2,140 / 3,060 | 788 / 2,140 / 3,404 |
| Height (min / median / max, px) | 858 / 2,365 / 3,163 | 858 / 2,140 / 3,317 | 858 / 2,155 / 3,317 |
| Median Aspect Ratio (`W/H`) | 0.95 | 0.82 | 0.90 |
| File Size (min / median / max) | 521 KB / 2.50 MB / 4.56 MB | 390 KB / 1.22 MB / 4.56 MB | 390 KB / 1.79 MB / 4.56 MB |
| Total Storage | 1,447.6 MB (1.41 GiB) | 1,125.8 MB (1.10 GiB) | **2,573.3 MB (2.51 GiB)** |
| Color Mode (`RGB` / `L` grayscale) | 582 `RGB` / 21 `L` | 265 `RGB` / 464 `L` | **847 `RGB` / 485 `L`** |
| Embedded Attribution Metadata | EXIF + XMP + COM | EXIF + XMP + COM | **1,332/1,332 → `github.com/aandong`** |

> **Implementation Note (Mixed Color Modes):** Because radiographs originate from heterogeneous hospital acquisition pipelines, 847 images are stored as 3-channel `RGB` JPEG and 485 images as single-channel `L` (grayscale) JPEG. Standard loaders should explicitly call `Image.open(path).convert("RGB")` (or `convert("L")` for 1-channel backbones).

---

## 3. Data Quality Audit & Cleaning Summary

Starting from the canonical 15% patient-grouped test split (`1,352` images), the following deterministic quality filters were applied before release:

1. **Zero Cross-Split Leakage:** Patient-level and exact-MD5 union-find clustering guarantees `0` shared clusters and `0` shared MD5 hashes between this test set and the parent `TRAINING` / `VALIDATION` splits.
2. **Within-Test Exact MD5 Deduplication (-16 files):** Removed `16` byte-identical redundant secondary copies (`12` in `NORMAL`, `4` in `PNEUMONIA`) that originated from duplicate hospital archive exports, preventing double-counting during metric evaluation.
3. **Cross-Class Label-Conflict Removal (-4 files):** Removed `2` exact-MD5 image pairs (`4` total files from `1` patient cluster) that appeared with identical pixel content under both `NORMAL` and `PNEUMONIA` in the source archive.
4. **Lossless Metadata Sanitization & Attribution:** Stripped all prior JPEG APP1/IPTC/COM headers and injected clean EXIF, XMP, and JPEG Comment attribution pointing to [`https://github.com/aandong`](https://github.com/aandong) without re-encoding the JPEG scan bitstream (verified 100% bit-for-bit pixel identical across all 1,332 images).

---

## 4. Repository Structure & Image Distribution

Because the full-resolution images total **2.51 GiB** (exceeding GitHub's 2 GB single-push limit and 1 GB free Git LFS quota), this GitHub repository hosts only the lightweight documentation, metadata manifest, cryptographic checksums, and utility scripts (< 1 MB). The de-identified full-resolution image folders (`NORMAL/` and `PNEUMONIA/`) are hosted externally on **Google Drive**:

```text
.
├── README.md                    # Dataset overview & quick start
├── DATASHEET.md                 # Full Datasheet for Datasets (Gebru et al., 2021)
├── DATA_DICTIONARY.md           # Schema specification for metadata.csv
├── CITATION.cff                 # GitHub citation metadata
├── LICENSE                      # Dual license (CC BY-NC 4.0 data + MIT code)
├── metadata.csv                 # De-identified public manifest (1,332 rows)
├── SHA256SUMS.txt               # Cryptographic checksums for all 1,332 images
├── NORMAL/                      # Downloaded from Google Drive (603 cxr_<12-hex>.jpg)
├── PNEUMONIA/                   # Downloaded from Google Drive (729 cxr_<12-hex>.jpg)
└── scripts/
    ├── prepare_public_release.py  # Maintainer script: dedup, random rename & metadata injection
    ├── verify_dataset.py          # Verify checksums, schema, attribution metadata & 0 PHI names
    └── dataloader_example.py      # Minimal PyTorch Dataset & DataLoader example
```

### Downloading the Images (Google Drive)

1. **Download via Google Drive:** [id-cxr-pneu](https://drive.google.com/drive/folders/1TqR5sEF7txKQZlXikBspcIbjMkYLf2pc?usp=sharing) (`NORMAL/` and `PNEUMONIA/` folders, ~2.51 GiB total).
2. Place `NORMAL/` and `PNEUMONIA/` at the repository root so paths match `NORMAL/cxr_<12-hex>.jpg` and `PNEUMONIA/cxr_<12-hex>.jpg` in `metadata.csv`.
3. Verify file integrity, dimensions, attribution metadata, and SHA-256 checksums:

```bash
python3 scripts/verify_dataset.py --root .
```

---

## 5. Quick Start (PyTorch)

```python
from scripts.dataloader_example import IndonesianCXRTestDataset
from torch.utils.data import DataLoader
from torchvision import transforms

tf = transforms.Compose([
    transforms.Resize((224, 224)),
    transforms.ToTensor(),
    transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]),
])

ds = IndonesianCXRTestDataset(root=".", transform=tf)
loader = DataLoader(ds, batch_size=32, shuffle=False, num_workers=4)

images, labels, sample_ids = next(iter(loader))
print(images.shape, labels.shape)
```

See [`scripts/dataloader_example.py`](scripts/dataloader_example.py) for a standalone runnable script.

---

## 6. Ethics Approval, De-identification & Privacy

- **Ethical Clearance:** Approved by the Health Research Ethics Committee of RSU Banyumas (**No. `259/KEPK-RSUDBMS/VII/2024`**).
- **Regional Research Permit:** Approved by DPMPTSP Banyumas, Central Java, Indonesia (**No. `070.1/418/OL/VIII/2024`**).
- **De-identification Safeguards:**
  1. All original filenames containing clinical record numbers, dates, or patient names are replaced with random opaque class-blind identifiers (`cxr_<12-hex>.jpg`).
  2. All original EXIF/IPTC/comment headers are stripped; only sanitized dataset attribution metadata pointing to [`https://github.com/aandong`](https://github.com/aandong) (zero patient/hospital/date/class fields) is embedded losslessly.
  3. Patient grouping is preserved solely via opaque `patient_cluster_id` tokens (`CLST_XXXX`) so cluster-aware bootstrap confidence intervals remain reproducible without exposing identity.
  4. Local server paths, private mapping tables, and non-public training/validation manifests are excluded from public distribution.
- **Reporting a Privacy Issue:** If any residual identifying mark is discovered in any image, please contact the maintainer via [`https://github.com/aandong`](https://github.com/aandong) or email `andiwahyu@telkomuniversity.ac.id` for immediate removal and re-issuance.

---

## 7. Citation

If you use this test dataset in your research, please cite both this dataset release and the primary corpus acquisition paper:

```bibtex
@dataset{saputra2026idcxrpneutest,
  author       = {Saputra, Wahyu Andi},
  title        = {Indonesian Primary Chest X-Ray Pneumonia Test Dataset (ID-CXR-Pneu-Test)},
  year         = {2026},
  publisher    = {Telkom University Purwokerto / GitHub},
  version      = {1.0.0},
  url          = {https://github.com/aandong/id-cxr-pneu}
}

@inproceedings{hidayah2025autoroi,
  author       = {Hidayah, A. N. and Saputra, W. A.},
  title        = {Auto-ROI for Indonesian Primary Thoracic Dataset in CNN-Pneumonia Classification},
  booktitle    = {Proceedings of the 5th International Conference on Intelligent Cybernetics Technology \& Applications (ICICyTA)},
  year         = {2025},
  pages        = {1--6},
  doi          = {10.1109/ICICyTA68677.2025.11362507}
}
```

---

## 8. Funding & Acknowledgements

This dataset curation and underlying pneumonia research were supported by:

- **DRTPM, Kemendikbudristek RI (2024):** Fundamental Research Grant No. `108/E5/PG.02.00.PL/2024-062/LL6/PB/AL.04/2024`.
- **DPPM, Kemdiktisaintek RI (2025):** Research Grant No. `125/C3/DT.05.00/PL/2025;7925/LL4/PG/2025`.

We gratefully acknowledge the clinical radiology teams at **RSUD Prof. Dr. Margono Soekarjo** and **RSUD Banyumas** (Central Java, Indonesia) for providing anonymized radiographic archives under institutional ethics clearance.

---

## 9. License & Contact

- **Dataset & Documentation:** [Creative Commons Attribution-NonCommercial 4.0 International (CC BY-NC 4.0)](LICENSE)
- **Utility Scripts (`scripts/`):** [MIT License](LICENSE)
- **Corresponding Maintainer:** Wahyu Andi Saputra, S.Pd., M.Eng. — Department of Informatics Engineering, Faculty of Informatics, Telkom University, Purwokerto, Central Java, Indonesia
  - GitHub: [`https://github.com/aandong`](https://github.com/aandong)
  - Email: `andiwahyu@telkomuniversity.ac.id`
  - ORCID: [`0000-0001-7071-1658`](https://orcid.org/0000-0001-7071-1658)
