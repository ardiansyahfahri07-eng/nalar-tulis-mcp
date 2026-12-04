# Benchmark awal (Gelombang 3)

Perangkat: Windows 11 10.0.26300, AMD64 Family 25 Model 117 Stepping 2 (AuthenticAMD); Python 3.13.14; rules 0.1.0. `audit_draf_indonesia`, konfigurasi YAML warm, tanpa fakta overlap, teks sintetis berulang 7 kata/kalimat pada satu paragraf; 20 pengukuran tiap ukuran; p95 = sampel ke-19 dari 20 terurut. Cold-start tidak diukur; ini bukan representasi naskah akademik nyata.

| Kata | p50 (ms) | p95 (ms) |
|---:|---:|---:|
| 250 | 4.55 | 4.86 |
| 1.000 | 26.27 | 29.03 |
| 5.000 | 279.34 | 295.49 |
| 10.000 | 1002.57 | 1012.40 |

Target p95 <50 ms pada 1.000 kata tercapai pada profil sintetis ini saja; lakukan benchmark ulang dengan korpus representatif sebelum klaim kinerja produk.
