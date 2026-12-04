# Checklist Pra-Publikasi GitHub (ID-CXR-Pneu-Test)

Profil Maintainer: [`https://github.com/aandong`](https://github.com/aandong)

## 1. De-identifikasi, Deduplikasi & Metadata Tertanam (SUDAH SELESAI)
- [x] **In-place di `/home/aandong/projectCNN/dataset khusus split/`:** Tidak membuat direktori duplikat baru; data mentah asli tetap utuh 100% di `/home/aandong/projectCNN/input_augmentasi/`.
- [x] **Pembersihan MD5 identik (strict clean):** 20 file bermasalah sudah dihapus (16 salinan duplikat MD5 dalam kelas yang sama + 4 file konflik label lintas-kelas), menyisakan **1.332 citra unik** (`603 NORMAL`, `729 PNEUMONIA`, `1.145` cluster pasien).
- [x] **Rename acak tanpa indikasi kelas:** Seluruh file direname ke `cxr_<12-hex>.jpg` (tanpa kata `pneumonia`/`normal`, tanpa nama pasien/RM/tanggal).
- [x] **Metadata tertanam (lossless) ke `https://github.com/aandong`:** EXIF (`ImageDescription`, `Software`, `Artist`, `Copyright`), XMP (`dc:creator`, `dc:rights`, `dc:description`, `dc:source`, `xmpRights:WebStatement`, `photoshop:Credit`), dan JPEG Comment (`COM`) sudah disisipkan tanpa re-encode piksel (terverifikasi 100% piksel identik bit-per-bit pada seluruh 1.332 citra).
- [x] **Manifest publik & checksum:** `metadata.csv` dan `SHA256SUMS.txt` tersimpan di `github_kit/`; peta balik pribadi (`dataset_khusus_split_PRIVATE_ID_MAP_DO_NOT_UPLOAD.csv`) dan `split_70_15_15_manifest.csv` dipisahkan di luar folder ini (`/home/aandong/projectCNN/`).
- [x] **Belum di-zip:** Folder `NORMAL/` dan `PNEUMONIA/` dibiarkan terbuka (unpacked) untuk inspeksi/unggah fleksibel.

## 2. Cek Burned-in PHI pada Piksel Citra (WAJIB CEK MANUAL/SAMPLE)
- Sebelum mengunggah `NORMAL/` dan `PNEUMONIA/` ke Google Drive publik, lakukan *spot-check* visual pada sampel citra (terutama 485 citra grayscale `L`) untuk memastikan tidak ada teks nama pasien / nomor RM yang tercetak langsung (*burned-in*) di sudut piksel X-ray.

## 3. Publikasi Google Drive + GitHub
- [ ] Unggah folder `NORMAL/` (603 file, ~1,41 GiB) dan `PNEUMONIA/` (729 file, ~1,10 GiB) ke Google Drive (set akses *Anyone with the link → Viewer*).
- [ ] Ganti placeholder `<GOOGLE_DRIVE_LINK_HERE>` di `README.md` dengan tautan Google Drive final.
- [ ] Tambahkan co-author lain di `CITATION.cff` & `README.md` bila dataset dirilis atas nama tim peneliti.
- [ ] Jalankan verifikasi akhir sebelum push:
  ```bash
  python3 scripts/verify_dataset.py --root "/home/aandong/projectCNN/dataset khusus split/github_kit" --images-root "/home/aandong/projectCNN/dataset khusus split"
  ```
- [ ] Push isi `github_kit/` ke repositori GitHub di bawah [`https://github.com/aandong`](https://github.com/aandong) (pastikan `git status` tidak mencantumkan `NORMAL/`, `PNEUMONIA/`, `private_id_map.csv`, atau `split_70_15_15_manifest.csv`).
