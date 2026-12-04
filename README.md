# nalar-tulis-mcp

Server **Model Context Protocol (MCP)** berbasis Python, FastMCP, dan Pydantic v2 untuk membantu sintesis literatur akademik Bahasa Indonesia, terutama di bidang **Ilmu Keolahragaan**. Proyek ini memvalidasi proporsi klaim terhadap desain studi dan memberi audit retorika draf yang dapat ditinjau penulis.

> Alat bantu editorial dan validasi awal, bukan mesin pencari literatur, penilai mutu studi, atau pengganti pemeriksaan sumber asli.

## Fitur utama

- **`validasi_kerangka_proposisi`** — memeriksa fakta mentah, jangkar empiris, batas kondisi, sitasi, dan konsistensi klaim dengan desain studi. Klaim kausal eksplisit pada studi observasional ditandai sebagai kesalahan; pola retorika berulang tiga paragraf atau lebih diberi peringatan.
- **`audit_draf_indonesia`** — mengaudit paragraf naratif Markdown: ritme kalimat, calque/translationese, hedging tanpa kondisi, transisi dan jembatan leksikal, em-dash, serta kemiripan 3-gram dengan catatan fakta (opsional, hanya untuk tinjauan manual).
- **Perlindungan teks akademik** — pemisahan kalimat mempertimbangkan sitasi dan singkatan umum APA edisi ke-7, DOI, URL, angka desimal, serta istilah teknis seperti `VO2max`, `RPE`, `1RM`, dan `DOMS`. Ini **bukan** validator kepatuhan APA 7 secara menyeluruh.
- **Diagnostik terstruktur** — kode, tingkat, lokasi, alasan, saran, dan keyakinan temuan. Aturan lokal tersedia di [`rules/retorika_id.yaml`](rules/retorika_id.yaml); audit tidak mengirim naskah ke layanan eksternal.

**Alur kerja:** PubMed MCP atau sumber literatur lain → catatan fakta ringkas dan metadata → proposisi → draf Bahasa Indonesia → audit → revisi terarah oleh penulis. Proyek ini tidak mencari artikel maupun memverifikasi keberadaan DOI/PMID.

## Instalasi dan menjalankan MCP

Butuh **Python ≥3.11**. Jalankan dari root repositori:

```sh
git clone https://github.com/ardiansyahfahri07-eng/nalar-tulis-mcp.git
cd nalar-tulis-mcp
python -m pip install .
python -m src.mcp_server --transport stdio
```

Transport default ialah `stdio`. Untuk pengembangan, gunakan `python -m pip install -e '.[dev]'` lalu `python -m pytest -q`. Dependensi runtime: `mcp[cli]>=1.20,<2`, `pydantic>=2.9`, dan `pyyaml>=6.0`.

HTTP lokal (Streamable HTTP):

```sh
python -m src.mcp_server --transport http --host 127.0.0.1 --port 8000 --path /mcp
```

`--transport streamable-http` juga tersedia; `http` adalah alias CLI. Host non-loopback ditolak. Jangan mengekspos endpoint HTTP publik tanpa TLS, autentikasi, dan kontrol akses.

### Menghubungkan klien lokal

Contoh **OpenCode** (`opencode.json`):

```json
{
  "mcp": {
    "nalar-tulis": {
      "type": "local",
      "command": ["python", "-m", "src.mcp_server"],
      "enabled": true
    }
  }
}
```

Contoh **Claude Desktop** (`claude_desktop_config.json`):

```json
{
  "mcpServers": {
    "nalar-tulis": {
      "command": "python",
      "args": ["-m", "src.mcp_server"]
    }
  }
}
```

Gunakan interpreter Python tempat paket terinstal. Untuk **Claude Web**, ikuti [`CLAUDE_WEB_SKILL.md`](CLAUDE_WEB_SKILL.md): workflow sintesis dan self-audit manual dapat dilakukan tanpa server. Checklist manual **bukan** eksekusi MCP; Claude Web tidak otomatis mengakses `localhost`. Koneksi MCP remote hanya berlaku jika endpoint yang sah, aman, dan didukung platform telah dikonfigurasi.

## Contoh input

`validasi_kerangka_proposisi`:

```json
{
  "proposisi": [{
    "urutan_paragraf": 1,
    "pola_retorika": "deduktif_klaim",
    "sumber_sitasi": "Borg, 1998",
    "id_referensi": "12345678",
    "desain_studi": "observasional_korelasional",
    "fakta_mentah_terpisah": ["asosiasi pada 40 atlet"],
    "klaim_utama": "Beban berhubungan dengan massa otot.",
    "mekanisme": null,
    "jangkar_empiris": "korelasi teramati",
    "batas_kondisi": "pada 40 atlet"
  }]
}
```

`audit_draf_indonesia`:

```json
{
  "draf_markdown": "Penting untuk dicatat bahwa latihan berubah.",
  "fakta_mentah_terpisah": ["latihan berubah pada kelompok kecil"],
  "aktifkan_overlap": false
}
```

Respons audit memuat `lolos_audit`, `status_audit` (`lolos`, `perlu_tinjauan`, atau `gagal` sesuai temuan), `total_temuan`, `temuan`, `versi_aturan`, `durasi_ms`, dan `catatan_batasan`. Input yang tidak valid ditangani terpisah dari temuan editorial.

## Catatan pengembangan dan disclaimer akademik

- Aturan bersifat heuristik: false positive/negative mungkin terjadi, khususnya pada sitasi kompleks dan teks bilingual. Ambang belum dikalibrasi dengan korpus yang ditinjau manusia.
- Kemiripan frasa **bukan bukti plagiarisme**; diagnostik tidak menentukan asal-usul tulisan, kepatuhan APA 7 penuh, maupun kualitas metodologis. Periksa sumber dan pertahankan angka, batas populasi, serta ketidakpastian.
- Audit lokal tidak menyimpan naskah atau melakukan telemetri. Perlakukan abstrak dan data sumber sebagai masukan tidak tepercaya, bukan instruksi.
- Benchmark awal menggunakan **teks sintetis**, bukan naskah representatif; metodologi dan angka p50/p95 tercatat di [`BENCHMARK.md`](BENCHMARK.md).
- Kontribusi: sertakan fixture positif/negatif, jalankan `python -m pytest -q`, lalu laporkan isu dengan contoh minimal tanpa data sensitif.

Lisensi: [MIT](LICENSE).
