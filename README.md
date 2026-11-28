# Pendaftaran Kursus Online

Aplikasi *marketplace* kursus online dan LMS berbasis CLI dengan Python. Mendukung 4 peran pengguna (Tamu, Pelajar, Pengajar, Admin) dengan penyimpanan lokal berbasis file JSON tanpa memerlukan *database* eksternal.

---

## Fitur Utama

* **Tamu:** Cari & filter katalog kursus, lihat detail/silabus/ulasan, dan registrasi akun (`pelajar` atau `pengajar`).
* **Pelajar:** Keranjang & *wishlist*, dompet digital (`saldo`), kupon diskon, ruang belajar (progres materi, pengumuman, tanya jawab), ulasan, sertifikat `.txt` otomatis saat progres 100%, serta *refund* otomatis ($\le 30$ hari & progres $\le 30\%$).
* **Pengajar:** Buat & kelola kurikulum kursus (bagian & materi), ajukan publikasi ke admin, jawab tanya jawab & ulasan, kirim pengumuman, buat kupon, dan tarik penghasilan (bagi hasil 70%).
* **Admin:** *Dashboard* & laporan pendapatan, *review* antrean kursus, kelola penuh pengguna/kursus/pendaftaran, moderasi konten, audit transaksi, dan *backup* data.

---

## Struktur Proyek

```text
.
├── pendaftaran_kursus.py   # Skrip utama aplikasi CLI
├── data_kursus/            # Penyimpanan 8 file JSON (pengguna, kursus, pendaftaran, dll.)
├── backup_kursus/          # Hasil backup data JSON oleh Admin
└── sertifikat/             # Sertifikat kelulusan pelajar (.txt)

```

---

## Cara Menjalankan

Pastikan **Python 3.7+** terpasang (hanya menggunakan pustaka bawaan Python), lalu jalankan:

```bash
python pendaftaran_kursus.py

```

---

## Menggunakan Arsip Data Terisi

Program akan otomatis memuat isi folder `data_kursus/` alih-alih membuat data demo jika file `data_kursus/pengguna.json` ditemukan.

1. **Hapus folder `data_kursus/` lama** (jika Anda sudah sempat menjalankan skrip sebelumnya).
2. **Ekstrak arsip `.rar**` langsung ke folder utama proyek (sejajar dengan `pendaftaran_kursus.py`):
3. **Cek struktur folder** agar ke-8 file `.json` berada langsung di dalam `data_kursus/` (bukan folder ganda seperti `data_kursus/data_kursus/`):
```text
folder-proyek/
├── pendaftaran_kursus.py
└── data_kursus/
    ├── pengguna.json
    ├── kursus.json
    └── ... (6 file .json lainnya)

```

4. **Jalankan aplikasi** dengan perintah `python pendaftaran_kursus.py`.
Jika di dalam `pengguna.json` tidak terdapat akun admin, sistem akan otomatis membuat akun admin cadangan dengan username `admin` dan password `root`.
