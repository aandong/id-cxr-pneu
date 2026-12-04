#!/usr/bin/env python3
"""Sanitize a held-out CXR test split in-place for public release.

Maintainer: Wahyu Andi Saputra (https://github.com/aandong)

Operations:
  1. Removes within-test exact-MD5 same-class duplicates and cross-class label conflicts.
  2. Renames all kept images in-place to random class-blind hex IDs (cxr_<12-hex>.jpg).
  3. Strips prior EXIF/IPTC/COM headers and losslessly injects EXIF, XMP, and JPEG COM
     attribution pointing to https://github.com/aandong (verifying bit-for-bit pixel equality).
  4. Generates public metadata.csv and SHA256SUMS.txt, plus an offline private audit map
     outside the public directory.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import io
import os
import secrets
import struct
import sys
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from PIL import Image

PROFILE_URL = "https://github.com/aandong"
CLASSES = ("NORMAL", "PNEUMONIA")
LABEL_IDS = {"NORMAL": 0, "PNEUMONIA": 1}


def build_exif_bytes(profile_url: str = PROFILE_URL) -> bytes:
    exif = Image.Exif()
    exif[0x010E] = f"Indonesian Primary Chest X-Ray Test Dataset | {profile_url}"
    exif[0x0131] = f"ID-CXR-Test v1.0.0 ({profile_url})"
    exif[0x013B] = f"Wahyu Andi Saputra ({profile_url})"
    exif[0x8298] = f"Copyright (c) 2026 Wahyu Andi Saputra - {profile_url} (CC BY-NC 4.0)"
    return exif.tobytes()


def build_xmp_payload(profile_url: str = PROFILE_URL) -> bytes:
    xmp = f'''<?xpacket begin="\ufeff" id="W5M0MpCehiHzreSzNTczkc9d"?>
<x:xmpmeta xmlns:x="adobe:ns:meta/">
  <rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#">
    <rdf:Description rdf:about=""
      xmlns:dc="http://purl.org/dc/elements/1.1/"
      xmlns:xmpRights="http://ns.adobe.com/xap/1.0/rights/"
      xmlns:photoshop="http://ns.adobe.com/photoshop/1.0/">
      <dc:creator><rdf:Seq><rdf:li>Wahyu Andi Saputra ({profile_url})</rdf:li></rdf:Seq></dc:creator>
      <dc:rights><rdf:Alt><rdf:li xml:lang="x-default">Copyright (c) 2026 Wahyu Andi Saputra - {profile_url} (CC BY-NC 4.0)</rdf:li></rdf:Alt></dc:rights>
      <dc:description><rdf:Alt><rdf:li xml:lang="x-default">Indonesian Primary Chest X-Ray Test Dataset - {profile_url}</rdf:li></rdf:Alt></dc:description>
      <dc:source>{profile_url}</dc:source>
      <xmpRights:WebStatement>{profile_url}</xmpRights:WebStatement>
      <photoshop:Credit>Wahyu Andi Saputra ({profile_url})</photoshop:Credit>
    </rdf:Description>
  </rdf:RDF>
</x:xmpmeta>
<?xpacket end="w"?>'''
    return b"http://ns.adobe.com/xap/1.0/\x00" + xmp.encode("utf-8")


def make_segment(marker_byte: int, payload: bytes) -> bytes:
    return bytes([0xFF, marker_byte]) + struct.pack(">H", len(payload) + 2) + payload


def inject_jpeg_metadata_lossless(
    raw: bytes, exif_bytes: bytes, xmp_payload: bytes, comment_bytes: bytes
) -> bytes:
    if raw[:2] != b"\xff\xd8":
        raise ValueError("Not a JPEG file")
    pos = 2
    app0_segs: list[bytes] = []
    other_segs: list[bytes] = []
    while pos < len(raw):
        if raw[pos] != 0xFF:
            raise ValueError(f"Unexpected byte at offset {pos}")
        while pos < len(raw) and raw[pos] == 0xFF:
            pos += 1
        marker = raw[pos]
        pos += 1
        if marker == 0xDA:
            rest = b"\xff\xda" + raw[pos:]
            break
        if marker in (0xD8, 0xD9, 0x01) or (0xD0 <= marker <= 0xD7):
            other_segs.append(bytes([0xFF, marker]))
            continue
        seg_len = struct.unpack(">H", raw[pos : pos + 2])[0]
        seg_data = raw[pos : pos + seg_len]
        pos += seg_len
        if marker == 0xE0:
            app0_segs.append(bytes([0xFF, marker]) + seg_data)
        elif marker in (0xE1, 0xED, 0xFE):
            continue
        else:
            other_segs.append(bytes([0xFF, marker]) + seg_data)
    else:
        raise ValueError("No SOS marker found")

    out = bytearray(b"\xff\xd8")
    for seg in app0_segs:
        out.extend(seg)
    out.extend(make_segment(0xE1, exif_bytes))
    out.extend(make_segment(0xE1, xmp_payload))
    out.extend(make_segment(0xFE, comment_bytes))
    for seg in other_segs:
        out.extend(seg)
    out.extend(rest)
    return bytes(out)


def _process_one(task: tuple[str, str, str, str, str, bytes, bytes, bytes, str]) -> dict:
    src_s, dst_s, cls, sid, raw_cluster, exif_b, xmp_p, com_b, profile_url = task
    src_path = Path(src_s)
    dst_path = Path(dst_s)
    tmp_path = dst_path.with_name(f".tmp_{dst_path.name}")

    raw = src_path.read_bytes()
    orig_md5 = hashlib.md5(raw).hexdigest()

    with Image.open(io.BytesIO(raw)) as im_before:
        w, h = im_before.size
        mode = im_before.mode
        px_before = im_before.tobytes()

    mod = inject_jpeg_metadata_lossless(raw, exif_b, xmp_p, com_b)
    with Image.open(io.BytesIO(mod)) as im_after:
        if im_after.tobytes() != px_before:
            raise RuntimeError(f"Pixel mismatch on {src_path.name}")

    tmp_path.write_bytes(mod)
    os.replace(tmp_path, dst_path)
    if src_path != dst_path and src_path.exists():
        src_path.unlink()

    return {
        "sample_id": sid,
        "label": cls,
        "label_id": LABEL_IDS[cls],
        "filepath": f"{cls}/{dst_path.name}",
        "raw_cluster": raw_cluster,
        "orig_filename": src_path.name,
        "orig_md5": orig_md5,
        "new_md5": hashlib.md5(mod).hexdigest(),
        "width": w,
        "height": h,
        "color_mode": mode,
        "file_size_bytes": len(mod),
        "sha256": hashlib.sha256(mod).hexdigest(),
        "source_url": profile_url,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Sanitize ID-CXR-Pneu-Test in-place.")
    parser.add_argument("--dir", required=True, type=Path, help="Dataset directory containing NORMAL/ and PNEUMONIA/.")
    parser.add_argument("--manifest", required=True, type=Path, help="Path to split_70_15_15_manifest.csv.")
    parser.add_argument("--meta-out", type=Path, default=None, help="Directory to write metadata.csv and SHA256SUMS.txt (default: --dir/github_kit).")
    parser.add_argument("--profile-url", default=PROFILE_URL, help="Maintainer profile URL embedded in metadata.")
    parser.add_argument("--workers", type=int, default=8)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    base = args.dir.resolve()
    meta_out = args.meta_out.resolve() if args.meta_out else (base / "github_kit")
    manifest_map = {}
    with args.manifest.resolve().open("r", encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            if row.get("new_split") == "TESTING":
                manifest_map[(row["class"], row["filename"])] = row

    all_files = []
    for cls in CLASSES:
        for p in sorted(x for x in (base / cls).iterdir() if x.is_file()):
            md5 = hashlib.md5(p.read_bytes()).hexdigest()
            mrow = manifest_map.get((cls, p.name))
            all_files.append({
                "path": p,
                "cls": cls,
                "orig_filename": p.name,
                "orig_md5": md5,
                "raw_cluster": mrow["cluster_hash"] if mrow else f"UNMAPPED_{cls}_{p.name}",
            })

    md5_classes: dict[str, set[str]] = defaultdict(set)
    for rec in all_files:
        md5_classes[rec["orig_md5"]].add(rec["cls"])

    kept, removed = [], []
    seen: set[str] = set()
    for rec in all_files:
        m = rec["orig_md5"]
        if len(md5_classes[m]) > 1:
            rec["status"] = "REMOVED_CROSS_CLASS_LABEL_CONFLICT"
            removed.append(rec)
        elif m in seen:
            rec["status"] = "REMOVED_SAME_CLASS_EXACT_DUPLICATE"
            removed.append(rec)
        else:
            seen.add(m)
            kept.append(rec)

    print(f"Scanned {len(all_files)} | Keep={len(kept)} | Remove={len(removed)}")
    if args.dry_run:
        return 0

    for rec in removed:
        rec["path"].unlink()

    exif_b = build_exif_bytes(args.profile_url)
    xmp_p = build_xmp_payload(args.profile_url)
    com_b = f"Indonesian Primary Chest X-Ray Test Dataset | Curated by Wahyu Andi Saputra | {args.profile_url} | License: CC BY-NC 4.0".encode("utf-8")

    used_ids: set[str] = set()
    tasks = []
    for rec in kept:
        while True:
            sid = f"cxr_{secrets.token_hex(6)}"
            if sid not in used_ids:
                used_ids.add(sid)
                break
        dst = base / rec["cls"] / f"{sid}.jpg"
        tasks.append((str(rec["path"]), str(dst), rec["cls"], sid, rec["raw_cluster"], exif_b, xmp_p, com_b, args.profile_url))

    with ProcessPoolExecutor(max_workers=args.workers) as ex:
        results = list(ex.map(_process_one, tasks))

    results.sort(key=lambda r: r["sample_id"])
    cluster_map: dict[str, str] = {}
    for r in results:
        rc = r["raw_cluster"]
        if rc not in cluster_map:
            cluster_map[rc] = f"CLST_{len(cluster_map) + 1:04d}"
        r["patient_cluster_id"] = cluster_map[rc]

    meta_out.mkdir(parents=True, exist_ok=True)
    pub_fields = [
        "sample_id", "split", "label", "label_id", "filepath", "patient_cluster_id",
        "width", "height", "color_mode", "file_size_bytes", "sha256", "source_url",
    ]
    with (meta_out / "metadata.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=pub_fields, lineterminator="\n")
        w.writeheader()
        for r in results:
            row = {k: r[k] for k in pub_fields if k != "split"}
            row["split"] = "TESTING"
            w.writerow(row)

    with (meta_out / "SHA256SUMS.txt").open("w", encoding="utf-8", newline="") as f:
        for r in results:
            f.write(f"{r['sha256']}  {r['filepath']}\n")

    private_map = base.parent / f"{base.name.replace(' ', '_')}_PRIVATE_ID_MAP_DO_NOT_UPLOAD.csv"
    with private_map.open("w", encoding="utf-8", newline="") as f:
        fields = ["status", "sample_id", "label", "patient_cluster_id", "raw_cluster", "orig_filename", "orig_md5", "new_md5", "new_sha256"]
        w = csv.DictWriter(f, fieldnames=fields, lineterminator="\n")
        w.writeheader()
        for r in results:
            w.writerow({"status": "KEPT", "new_sha256": r["sha256"], **{k: r[k] for k in fields if k not in ("status", "new_sha256")}})
        for rec in removed:
            w.writerow({"status": rec["status"], "sample_id": "", "label": rec["cls"], "patient_cluster_id": "", "raw_cluster": rec["raw_cluster"], "orig_filename": rec["orig_filename"], "orig_md5": rec["orig_md5"], "new_md5": "", "new_sha256": ""})

    print(f"Done: {len(results)} kept, {len(removed)} removed. Private map: {private_map}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
