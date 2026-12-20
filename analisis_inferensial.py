"""
Analisis Inferensial - Topik 04: Hash Table vs Binary Search
Proyek UAS Statistik (PIF251314) - Peran: Anggota 3 (Inferential Statistical Analyst)

Cara pakai : python analisis_inferensial.py [path_hasil.csv]
Input      : hasil.csv (kolom: run, linear, hash, binary, urutan) - waktu ms per 10.000 pencarian
Output     : hasil_uji_hipotesis.txt, hasil_uji_hipotesis.csv, grafik_asumsi.png
Kebutuhan  : pandas, numpy, scipy (matplotlib opsional untuk grafik)

Hipotesis (uji satu arah, data berpasangan):
    H0 : mu_hash  = mu_binary   (tidak ada perbedaan rata-rata waktu pencarian)
    H1 : mu_hash  < mu_binary   (Hash Table lebih cepat dari Binary Search)
"""
import sys

import numpy as np
import pandas as pd
from scipy import stats

ALPHA = 0.05       # ditetapkan sebelum analisis
N_BOOT = 10_000    # resampling bootstrap untuk CI median selisih
SEED = 42

path = sys.argv[1] if len(sys.argv) > 1 else "hasil.csv"
df = pd.read_csv(path)
hash_t, bin_t = df["hash"].to_numpy(), df["binary"].to_numpy()
n = len(df)
d = bin_t - hash_t                      # selisih berpasangan: Binary - Hash (positif = Hash lebih cepat)

lines = []
def out(s=""):
    print(s)
    lines.append(s)

out("=" * 64)
out("UJI HIPOTESIS: HASH TABLE vs BINARY SEARCH (data berpasangan)")
out("=" * 64)
out(f"Berkas data : {path}")
out(f"n pasangan  : {n}     alpha = {ALPHA}")
out("H0 : mu_hash = mu_binary")
out("H1 : mu_hash < mu_binary  (uji satu arah kiri)")

# ---------- 1. Statistik ringkas selisih ----------
out("\n[1] RINGKASAN SELISIH (Binary - Hash, ms)")
out(f"    mean   = {d.mean():.4f}   median = {np.median(d):.4f}   SD = {d.std(ddof=1):.4f}")
out(f"    min    = {d.min():.4f}   maks   = {d.max():.4f}")

# ---------- 2. Uji asumsi ----------
sw_d = stats.shapiro(d)
sw_h = stats.shapiro(hash_t)
sw_b = stats.shapiro(bin_t)
lev = stats.levene(hash_t, bin_t, center="median")
out("\n[2] UJI ASUMSI")
out(f"    Shapiro-Wilk selisih : W = {sw_d.statistic:.4f}, p = {sw_d.pvalue:.3e}")
out(f"    Shapiro-Wilk Hash    : W = {sw_h.statistic:.4f}, p = {sw_h.pvalue:.3e}")
out(f"    Shapiro-Wilk Binary  : W = {sw_b.statistic:.4f}, p = {sw_b.pvalue:.3e}")
out(f"    Levene (Hash vs Binary): F = {lev.statistic:.4f}, p = {lev.pvalue:.4f}")
out(f"    Skewness  Hash = {stats.skew(hash_t):.2f}   Binary = {stats.skew(bin_t):.2f}   Selisih = {stats.skew(d):.2f}")
normal = sw_d.pvalue >= ALPHA
out(f"    Kesimpulan: selisih {'berdistribusi normal' if normal else 'TIDAK berdistribusi normal'} (p {'>=' if normal else '<'} {ALPHA})")

# ---------- 3. Uji hipotesis ----------
tt = stats.ttest_rel(hash_t, bin_t, alternative="less")
wx = stats.wilcoxon(hash_t, bin_t, alternative="less")
out("\n[3] HASIL UJI (kiri: mu_hash < mu_binary)")
out(f"    Paired t-test (pembanding) : t = {tt.statistic:.4f}, df = {n-1}, p = {tt.pvalue:.3e}")
out(f"    Wilcoxon Signed-Rank       : W = {wx.statistic:.1f}, p = {wx.pvalue:.3e}")

if normal:
    used, p_used = "Paired t-test (satu arah)", tt.pvalue
else:
    used, p_used = "Wilcoxon Signed-Rank (satu arah)", wx.pvalue
t_crit = stats.t.ppf(ALPHA, n - 1)
out(f"    Uji utama (sesuai asumsi)  : {used}")
out(f"    Nilai kritis t (alpha={ALPHA}, df={n-1}, satu arah kiri) = {t_crit:.4f}")
keputusan = "TOLAK H0" if p_used < ALPHA else "GAGAL TOLAK H0"
out(f"    Aturan keputusan: p = {p_used:.3e} {'<' if p_used < ALPHA else '>='} alpha = {ALPHA}  ->  {keputusan}")

# ---------- 4. CI dan effect size ----------
se = d.std(ddof=1) / np.sqrt(n)
tcrit2 = stats.t.ppf(0.975, n - 1)
ci_lo, ci_hi = d.mean() - tcrit2 * se, d.mean() + tcrit2 * se
rng = np.random.default_rng(SEED)
boot = np.median(rng.choice(d, size=(N_BOOT, n), replace=True), axis=1)
b_lo, b_hi = np.percentile(boot, [2.5, 97.5])
dz = d.mean() / d.std(ddof=1)
ranks = stats.rankdata(np.abs(d))
r_plus, r_minus = ranks[d > 0].sum(), ranks[d < 0].sum()
rbc = (r_plus - r_minus) / (r_plus + r_minus)
pct_mean = (1 - hash_t.mean() / bin_t.mean()) * 100
pct_med = (1 - np.median(hash_t) / np.median(bin_t)) * 100
out("\n[4] CONFIDENCE INTERVAL DAN EFFECT SIZE")
out(f"    CI 95% mean selisih (t)      : [{ci_lo:.4f}, {ci_hi:.4f}] ms")
out(f"    CI 95% median selisih (boot) : [{b_lo:.4f}, {b_hi:.4f}] ms")
out(f"    Cohen's dz (berpasangan)     : {dz:.3f}")
out(f"    Rank-biserial correlation    : {rbc:.3f}  (1 = Hash lebih cepat di semua pasangan)")
out(f"    Hash lebih cepat dari Binary : {pct_mean:.1f}% (berdasarkan mean), {pct_med:.1f}% (berdasarkan median)")
out(f"    Jumlah run Hash < Binary     : {(d > 0).sum()} dari {n}")

# ---------- 5. Pembanding tanpa outlier (analisis sensitivitas) ----------
q1, q3 = np.percentile(d, [25, 75])
iqr = q3 - q1
mask = (d >= q1 - 1.5 * iqr) & (d <= q3 + 1.5 * iqr)
wx_s = stats.wilcoxon(hash_t[mask], bin_t[mask], alternative="less")
tt_s = stats.ttest_rel(hash_t[mask], bin_t[mask], alternative="less")
out("\n[5] ANALISIS SENSITIVITAS (tanpa outlier selisih, aturan IQR 1,5x)")
out(f"    Pasangan dipakai: {mask.sum()} dari {n}")
out(f"    Wilcoxon: W = {wx_s.statistic:.1f}, p = {wx_s.pvalue:.3e}")
out(f"    t-test  : t = {tt_s.statistic:.4f}, p = {tt_s.pvalue:.3e}")
out(f"    Keputusan {'sama' if (wx_s.pvalue < ALPHA) == (p_used < ALPHA) else 'BERBEDA'} dengan analisis utama")

with open("hasil_uji_hipotesis.txt", "w", encoding="utf-8") as f:
    f.write("\n".join(lines) + "\n")

pd.DataFrame([
    ["Shapiro-Wilk selisih", sw_d.statistic, "", sw_d.pvalue],
    ["Levene Hash vs Binary", lev.statistic, "", lev.pvalue],
    ["Paired t-test (kiri)", tt.statistic, n - 1, tt.pvalue],
    ["Wilcoxon Signed-Rank (kiri)", wx.statistic, "", wx.pvalue],
], columns=["uji", "statistik", "df", "p_value"]).to_csv("hasil_uji_hipotesis.csv", index=False)

# ---------- 6. Grafik pendukung asumsi ----------
try:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(1, 2, figsize=(10, 4))
    ax[0].hist(d, bins=12, color="#4C78A8", edgecolor="white")
    ax[0].set_title("Histogram selisih (Binary - Hash)")
    ax[0].set_xlabel("Selisih waktu (ms per 10.000 pencarian)")
    ax[0].set_ylabel("Frekuensi")
    stats.probplot(d, dist="norm", plot=ax[1])
    ax[1].set_title("Q-Q plot selisih")
    ax[1].set_xlabel("Kuantil teoretis normal")
    ax[1].set_ylabel("Selisih terurut (ms)")
    plt.tight_layout()
    plt.savefig("grafik_asumsi.png", dpi=150)
    print("\nGrafik disimpan: grafik_asumsi.png")
except ImportError:
    print("\n(matplotlib tidak terpasang, grafik dilewati)")

print("Hasil disimpan: hasil_uji_hipotesis.txt, hasil_uji_hipotesis.csv")
