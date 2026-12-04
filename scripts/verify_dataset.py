#!/usr/bin/env python3
"""Verify dataset integrity, checksums, random class-blind filenames, and embedded attribution metadata.

Maintainer: Wahyu Andi Saputra (https://github.com/aandong)
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import re
import sys
from pathlib import Path

from PIL import Image

PROFILE_URL = "https://github.com/aandong"
ALLOWED_FILENAME_RE = re.compile(r"^cxr_[0-9a-f]{12}\.jpg$")
ALLOWED_EXIF_TAGS = {0x010E, 0x0131, 0x013B, 0x8298}  # ImageDescription, Software, Artist, Copyright
REQUIRED_COLUMNS = {
    "sample_id",
    "split",
    "label",
    "label_id",
    "filepath",
    "patient_cluster_id",
    "width",
    "height",
    "color_mode",
    "file_size_bytes",
    "sha256",
    "source_url",
}


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser(description="Verify released ID-CXR-Pneu-Test dataset integrity.")
    parser.add_argument("--root", type=Path, default=Path("."), help="Directory containing metadata.csv and SHA256SUMS.txt.")
    parser.add_argument("--images-root", type=Path, default=None, help="Directory containing NORMAL/ and PNEUMONIA/ (defaults to --root).")
    parser.add_argument("--skip-hash", action="store_true", help="Skip SHA-256 verification (faster structural check).")
    args = parser.parse_args()

    root = args.root.resolve()
    images_root = args.images_root.resolve() if args.images_root else root
    meta_path = root / "metadata.csv"
    if not meta_path.is_file():
        print(f"FAIL: metadata.csv not found at {meta_path}", file=sys.stderr)
        return 1

    errors: list[str] = []
    with meta_path.open("r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        cols = set(reader.fieldnames or [])
        missing_cols = REQUIRED_COLUMNS - cols
        if missing_cols:
            errors.append(f"Missing metadata columns: {sorted(missing_cols)}")
        rows = list(reader)

    seen_ids: set[str] = set()
    seen_hashes: set[str] = set()
    for idx, row in enumerate(rows, start=2):
        sid = row["sample_id"]
        if sid in seen_ids:
            errors.append(f"Row {idx}: duplicate sample_id {sid}")
        seen_ids.add(sid)

        if row.get("source_url") != PROFILE_URL:
            errors.append(f"Row {idx}: unexpected source_url {row.get('source_url')}")

        h_expected = row["sha256"]
        if h_expected in seen_hashes:
            errors.append(f"Row {idx}: duplicate SHA-256 in metadata.csv ({h_expected})")
        seen_hashes.add(h_expected)

        rel = Path(row["filepath"])
        fname_lower = rel.name.lower()
        if not ALLOWED_FILENAME_RE.match(rel.name) or "pneu" in fname_lower or "norm" in fname_lower:
            errors.append(f"Row {idx}: non-conforming or leaking filename: {rel.name}")

        img_path = images_root / rel
        if not img_path.is_file():
            errors.append(f"Row {idx}: missing image file {img_path}")
            continue

        try:
            with Image.open(img_path) as im:
                w, h = im.size
                if str(w) != row["width"] or str(h) != row["height"]:
                    errors.append(f"Row {idx}: dimension mismatch for {rel} ({w}x{h} != {row['width']}x{row['height']})")
                exif = dict(im.getexif())
                extra_tags = set(exif.keys()) - ALLOWED_EXIF_TAGS
                if extra_tags:
                    errors.append(f"Row {idx}: unexpected EXIF tags {sorted(extra_tags)} in {rel}")
                if set(exif.keys()) != ALLOWED_EXIF_TAGS or not all(PROFILE_URL in str(v) for v in exif.values()):
                    errors.append(f"Row {idx}: missing attribution EXIF pointing to {PROFILE_URL} in {rel}")
                if PROFILE_URL not in str(im.getxmp()):
                    errors.append(f"Row {idx}: missing XMP attribution pointing to {PROFILE_URL} in {rel}")
                comment = im.info.get("comment") or b""
                if PROFILE_URL.encode("utf-8") not in comment:
                    errors.append(f"Row {idx}: missing JPEG COM attribution pointing to {PROFILE_URL} in {rel}")
        except Exception as exc:
            errors.append(f"Row {idx}: unreadable image {rel}: {exc}")
            continue

        if not args.skip_hash:
            actual = sha256_file(img_path)
            if actual != h_expected:
                errors.append(f"Row {idx}: SHA-256 mismatch for {rel}")

    # Verify SHA256SUMS.txt matches metadata.csv
    sums_path = root / "SHA256SUMS.txt"
    if not sums_path.is_file():
        errors.append(f"Missing SHA256SUMS.txt at {sums_path}")
    else:
        sum_lines = [ln.strip() for ln in sums_path.read_text(encoding="utf-8").splitlines() if ln.strip()]
        expected_lines = [f"{r['sha256']}  {r['filepath']}" for r in rows]
        if sum_lines != expected_lines:
            errors.append(f"SHA256SUMS.txt mismatch ({len(sum_lines)} lines vs {len(expected_lines)} rows)")

    # Check for stray unindexed files inside NORMAL/ and PNEUMONIA/
    indexed = {(images_root / r["filepath"]).resolve() for r in rows}
    for cls in ("NORMAL", "PNEUMONIA"):
        cls_dir = images_root / cls
        if cls_dir.is_dir():
            for p in cls_dir.iterdir():
                if p.is_file() and p.resolve() not in indexed:
                    errors.append(f"Unindexed file in {cls}/: {p.name}")

    if errors:
        print(f"VERIFICATION FAILED ({len(errors)} issues):", file=sys.stderr)
        for err in errors[:25]:
            print(f"  - {err}", file=sys.stderr)
        if len(errors) > 25:
            print(f"  ... and {len(errors) - 25} more", file=sys.stderr)
        return 1

    n_norm = sum(1 for r in rows if r["label"] == "NORMAL")
    n_pneu = sum(1 for r in rows if r["label"] == "PNEUMONIA")
    print(
        f"PASS: verified {len(rows)} unique images (NORMAL={n_norm}, PNEUMONIA={n_pneu}), "
        f"0 duplicates, 0 PHI/class-hint filenames, 0 unauthorized EXIF tags, "
        f"100% EXIF/XMP/COM attribution -> {PROFILE_URL}, 0 hash mismatches."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
