"""
Benchmark pencarian: Linear Search vs Binary Search (bisect) vs Hash Table (dict)
Topik 04 - UAS Statistik

Cara pakai : python benchmark.py
Output     : hasil.csv       (waktu dalam ms untuk 10.000 pencarian, 1 baris per run)
             lingkungan.txt  (spesifikasi software & parameter eksperimen)
Tidak butuh library tambahan.
"""
import bisect
import csv
import os
import platform
import random
import sys
import time
from datetime import datetime

N = 100_000        # ukuran dataset
Q = 10_000         # jumlah pencarian per run
RUNS = 30          # jumlah pengulangan
WARMUP = 3         # run pemanasan, tidak dicatat
SEED = 42          # supaya data dan query bisa direproduksi


def linear_search(data, queries):
    found = 0
    for x in queries:
        for v in data:
            if v == x:
                found += 1
                break
    return found


def binary_search(data, queries):
    found, n, bl = 0, len(data), bisect.bisect_left
    for x in queries:
        i = bl(data, x)
        if i < n and data[i] == x:
            found += 1
    return found


def hash_search(data, queries):
    found = 0
    for x in queries:
        if x in data:
            found += 1
    return found


def measure(func, data, queries):
    start = time.perf_counter_ns()
    found = func(data, queries)
    elapsed_ms = (time.perf_counter_ns() - start) / 1e6
    if found != len(queries):
        sys.exit(f"ERROR: {func.__name__} hanya menemukan {found}/{len(queries)}")
    return elapsed_ms


def main():
    rng = random.Random(SEED)
    values = rng.sample(range(10_000_000), N)
    methods = {
        "linear": (linear_search, values),
        "hash": (hash_search, dict.fromkeys(values)),
        "binary": (binary_search, sorted(values)),
    }

    print(f"Warm-up {WARMUP}x (linear memakai query lebih sedikit)...")
    for _ in range(WARMUP):
        queries = rng.choices(values, k=Q)
        for name, (func, data) in methods.items():
            measure(func, data, queries[:200] if name == "linear" else queries)

    t0 = time.time()
    with open("hasil.csv", "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["run", "linear", "hash", "binary", "urutan"])
        for run in range(1, RUNS + 1):
            # query sama untuk ketiga metode dalam satu run (data berpasangan)
            queries = rng.choices(values, k=Q)
            # urutan metode diacak supaya tidak ada yang selalu diuntungkan
            order = list(methods)
            rng.shuffle(order)
            t = {m: measure(*methods[m], queries) for m in order}
            writer.writerow([run, f"{t['linear']:.4f}", f"{t['hash']:.4f}",
                             f"{t['binary']:.4f}", "-".join(order)])
            f.flush()
            print(f"run {run:2}/{RUNS}  linear={t['linear']:9.1f} ms  "
                  f"hash={t['hash']:7.3f} ms  binary={t['binary']:7.3f} ms", flush=True)

    info = [
        f"Waktu eksperimen : {datetime.now():%Y-%m-%d %H:%M}",
        f"OS               : {platform.platform()}",
        f"CPU (terdeteksi) : {platform.processor() or platform.machine()}",
        f"Core logis       : {os.cpu_count()}",
        f"Python           : {platform.python_implementation()} {platform.python_version()}",
        "Library          : standar Python (bisect, random, time)",
        f"Parameter        : N={N}, Q={Q}, RUNS={RUNS}, WARMUP={WARMUP}, SEED={SEED}",
        "Query            : semua ada di dataset (successful search), acak dengan pengembalian",
        "Satuan           : ms per 10.000 pencarian",
        "",
        "ISI MANUAL:",
        "Model CPU        : ",
        "RAM              : ",
        "Penyimpanan      : SSD / HDD",
    ]
    with open("lingkungan.txt", "w") as f:
        f.write("\n".join(info) + "\n")
    print(f"\nSelesai dalam {(time.time() - t0) / 60:.1f} menit. "
          "Cek hasil.csv dan lingkungan.txt")


if __name__ == "__main__":
    main()