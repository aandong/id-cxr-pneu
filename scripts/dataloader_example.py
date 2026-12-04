#!/usr/bin/env python3
"""Minimal PyTorch Dataset & DataLoader example for ID-CXR-Pneu-Test.

Maintainer: Wahyu Andi Saputra (https://github.com/aandong)
"""

from __future__ import annotations

import argparse
import csv
from pathlib import Path
from typing import Callable, Optional

from PIL import Image

try:
    from torch.utils.data import DataLoader, Dataset
    from torchvision import transforms
except ImportError as exc:  # pragma: no cover
    raise SystemExit("Install PyTorch & torchvision first: pip install torch torchvision pillow") from exc


class IndonesianCXRTestDataset(Dataset):
    """PyTorch Dataset for the clean held-out Indonesian CXR Pneumonia test set (N=1,332).

    Args:
        root: Directory containing metadata.csv.
        images_root: Directory containing NORMAL/ and PNEUMONIA/ (defaults to root).
        transform: Optional torchvision transform applied to PIL image.
        rgb: If True (default), converts mixed RGB/L radiographs uniformly to RGB.
    """

    def __init__(
        self,
        root: str | Path,
        images_root: Optional[str | Path] = None,
        transform: Optional[Callable] = None,
        rgb: bool = True,
    ) -> None:
        self.root = Path(root)
        self.images_root = Path(images_root) if images_root is not None else self.root
        self.transform = transform
        self.rgb = rgb
        self.samples: list[dict[str, str]] = []

        meta_path = self.root / "metadata.csv"
        with meta_path.open("r", encoding="utf-8", newline="") as f:
            for row in csv.DictReader(f):
                self.samples.append(row)

    def __len__(self) -> int:
        return len(self.samples)

    def __getitem__(self, index: int):
        row = self.samples[index]
        img = Image.open(self.images_root / row["filepath"])
        img = img.convert("RGB") if self.rgb else img.convert("L")
        if self.transform is not None:
            img = self.transform(img)
        label = int(row["label_id"])
        return img, label, row["sample_id"]


def main() -> int:
    parser = argparse.ArgumentParser(description="Smoke-test DataLoader on ID-CXR-Pneu-Test.")
    parser.add_argument("--root", type=Path, default=Path("."), help="Directory containing metadata.csv.")
    parser.add_argument("--images-root", type=Path, default=None, help="Directory containing NORMAL/ and PNEUMONIA/.")
    parser.add_argument("--batch-size", type=int, default=16)
    args = parser.parse_args()

    tf = transforms.Compose([
        transforms.Resize((224, 224)),
        transforms.ToTensor(),
        transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]),
    ])
    ds = IndonesianCXRTestDataset(args.root, images_root=args.images_root, transform=tf)
    loader = DataLoader(ds, batch_size=args.batch_size, shuffle=False, num_workers=0)
    images, labels, sample_ids = next(iter(loader))
    print(f"Dataset size: {len(ds)} | First batch shape: {tuple(images.shape)} | Labels: {labels.tolist()[:8]}...")
    print(f"Sample IDs: {list(sample_ids[:4])}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
