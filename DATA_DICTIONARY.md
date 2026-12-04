# Data Dictionary (`metadata.csv`)

`metadata.csv` is UTF-8 encoded with standard LF line endings and one row per image in the released clean held-out test split (`N = 1,332`). Rows are ordered by random `sample_id` so classes are interleaved.

Maintainer & Source Profile: [`https://github.com/aandong`](https://github.com/aandong)

## Column Specification

| Column | Type | Example | Description |
| :--- | :--- | :--- | :--- |
| `sample_id` | `string` (PK) | `cxr_00d23ddecf53` | Unique, random, class-blind opaque identifier (`cxr_<12-hex>`). Contains no patient, date, hospital, or class (`normal`/`pneumonia`) hint. |
| `split` | `string` | `TESTING` | Partition label. Constant (`TESTING`) for all rows in this release (cleaned 15% held-out split from the 70:15:15 stratified corpus). |
| `label` | `string` | `NORMAL` / `PNEUMONIA` | Binary clinical diagnostic class (`NORMAL` or `PNEUMONIA`). |
| `label_id` | `integer` | `0` / `1` | Numeric class encoding: `0` = `NORMAL`, `1` = `PNEUMONIA`. |
| `filepath` | `string` | `NORMAL/cxr_00d23ddecf53.jpg` | POSIX relative path to the image file from dataset root. |
| `patient_cluster_id` | `string` | `CLST_0001` | Opaque cluster token grouping images from the same patient (`1,145` unique clusters). Safe for clustered bootstrap confidence intervals; cannot be reversed to patient identity. |
| `width` | `integer` | `2304` | Image width in pixels. |
| `height` | `integer` | `2365` | Image height in pixels. |
| `color_mode` | `string` | `RGB` / `L` | Pillow image color mode (`RGB` = 3-channel, `L` = 8-bit grayscale). |
| `file_size_bytes` | `integer` | `2487721` | Exact JPEG file size in bytes (including lossless attribution header). |
| `sha256` | `string` (64 hex) | `e3b0c442...` | Cryptographic SHA-256 digest of the released image file, matching `SHA256SUMS.txt`. All 1,332 digests are strictly unique. |
| `source_url` | `string` (URL) | `https://github.com/aandong` | Canonical maintainer profile URL for dataset provenance and attribution. |

## Embedded Image Metadata (Inside Every `.jpg`)

Every released `.jpg` image contains lossless injected attribution metadata (no pixel re-encoding, zero PHI, zero class labels):
- **EXIF IFD0:** `ImageDescription`, `Software`, `Artist`, and `Copyright` referencing `Wahyu Andi Saputra` and `https://github.com/aandong` (`CC BY-NC 4.0`).
- **XMP (`APP1`):** `dc:creator`, `dc:rights`, `dc:description`, `dc:source`, `xmpRights:WebStatement`, and `photoshop:Credit` pointing to `https://github.com/aandong`.
- **JPEG Comment (`COM`):** `Indonesian Primary Chest X-Ray Test Dataset | Curated by Wahyu Andi Saputra | https://github.com/aandong | License: CC BY-NC 4.0`.

## Evaluation Best Practices

- **Strict Clean Benchmark (`N = 1,332`; 603 `NORMAL`, 729 `PNEUMONIA`):** All `16` same-class exact-MD5 duplicates and `4` cross-class label-conflict files from the raw 1,352 test split have already been removed.
- **Patient-Clustered Uncertainty Estimation:** When computing 95% confidence intervals (AUROC, F1, sensitivity, specificity), resample by `patient_cluster_id` (`1,145` clusters) rather than individual images so multi-image patients do not artificially narrow confidence intervals.

## Excluded Private Fields (Never Published)

The following internal fields exist only in the maintainer's offline `dataset_khusus_split_PRIVATE_ID_MAP_DO_NOT_UPLOAD.csv` (kept outside the repository and blocked by `.gitignore`):
- Original raw filenames (which included patient names, record numbers, and exam dates in a subset of files)
- Local server source paths and original pre-cleaning MD5 audit logs
- `TRAINING` / `VALIDATION` split manifests
