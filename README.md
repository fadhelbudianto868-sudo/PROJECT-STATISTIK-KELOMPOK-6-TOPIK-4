# Benchmarking Algoritma Pencarian pada Struktur Data Berbeda

Proyek UAS Statistik (PIF251314), Teknik Informatika, UIN Sultan Syarif Kasim Riau, TA 2026/2027.

Perbandingan waktu lookup **Hash Table (dictionary)** dan **Binary Search (bisect)** pada N = 100.000 dengan pengujian hipotesis berpasangan (Topik 04). Pencarian linear dipakai sebagai pembanding (baseline).

## Anggota Kelompok

| Nama | NIM | Peran |
|------|-----|-------|
| Fadhel Budianto | 12550112172 | System dan Benchmarking Engineer |
| M. Aldho Saputra | 12550112178 | Data Management dan Descriptive Analyst |
| Mhd. Daffie Alkadri | 12550112126 | Inferential Statistical Analyst |

## Hipotesis

- H0: μ_hash = μ_binary
- H1: μ_hash < μ_binary (uji satu arah kiri, α = 0,05)

Uji utama: Wilcoxon Signed-Rank. Pembanding: paired t-test.

## Isi Repositori

| Berkas | Isi | Penanggung jawab |
|--------|-----|------------------|
| `benchmark.py` | Script benchmark (warm-up, seed 42, 30 pengulangan) | Fadhel |
| `hasil.csv` | Dataset mentah 30 pengulangan | Fadhel |
| `lingkungan.txt` | Spesifikasi perangkat dan parameter | Fadhel |
| `analisis_inferensial.py` | Uji asumsi, uji hipotesis, CI, effect size | Daffie |
| `hasil_uji_hipotesis.csv` / `.txt` | Luaran analisis inferensial | Daffie |
| `grafik_asumsi.png` | Histogram dan Q-Q plot selisih (Gambar 3.4) | Daffie |
| `deskriptif/` | Excel analisis deskriptif dan Gambar 3.1 sampai 3.3 | Aldho |

## Cara Menjalankan

Butuh Python 3.10 atau lebih baru (pengujian memakai CPython 3.14.6).

```bash
# 1. Pasang library untuk analisis
pip install -r requirements.txt

# 2. Jalankan benchmark (menghasilkan hasil.csv dan lingkungan.txt)
python benchmark.py

# 3. Jalankan analisis statistik (membaca hasil.csv)
python analisis_inferensial.py
```

Benchmark memakai pustaka standar Python saja (`bisect`, `random`, `time`). Library tambahan hanya dipakai untuk analisis.

## Lingkungan Pengujian

- Laptop MSI Cyborg 15 A13UDXK, Intel Core i7-13620H, RAM 16 GB, SSD NVMe
- Windows 11, CPython 3.14.6

Hasil waktu dapat berbeda di perangkat lain, tetapi pola (hash table lebih cepat dari binary search) seharusnya tetap sama.

## Ringkasan Hasil

- Keputusan: **Tolak H0** pada α = 0,05 (Wilcoxon p ≈ 9,31 × 10⁻¹⁰)
- Hash table lebih cepat pada 30 dari 30 pasangan
- Median: 2,34 ms (hash) vs 6,04 ms (binary) per 10.000 pencarian
