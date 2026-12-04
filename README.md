# nalar-tulis-mcp

Server MCP lokal untuk memeriksa keterlacakan proposisi akademik dan memberi diagnostik editorial draf Bahasa Indonesia. Menjaga proporsi klaim terhadap desain studi; membantu kejelasan retorika, pencegahan patchwriting, dan pengurangan translationese. **Bukan** pencarian literatur, pemeriksa plagiarisme, detektor tulisan AI, verifikasi DOI/PMID, appraisal metodologis, atau pengganti pembacaan sumber asli.

## Alur

PubMed MCP/sumber lain → catatan fakta pendek + metadata → `validasi_kerangka_proposisi` → draf Markdown → `audit_draf_indonesia` → tinjau dan revisi manusia. Input diproses lokal; tidak ada panggilan jaringan dari auditor. Hanya paragraf naratif diaudit; heading, daftar, tabel, kode, dan blockquote dikecualikan. Enam pemeriksaan: ritme, calque/translationese, hedging tanpa kondisi, transisi/lexical bridge, em-dash, overlap 3-gram opsional. Warning editorial bukan kepastian kesalahan.

## Instalasi dan menjalankan

Python >=3.11. `python -m pip install -e '.[dev]'` untuk pengembangan, atau `python -m pip install .` untuk penggunaan. Dependency runtime: `mcp[cli]>=1.20,<2`, `pydantic>=2.9`, `pyyaml>=6.0`; `pytest` hanya dev.

```sh
python -m src.mcp_server --transport stdio
python -m src.mcp_server --transport http --host 127.0.0.1 --port 8000 --path /mcp
# alias SDK yang sama:
python -m src.mcp_server --transport streamable-http
python -m pytest -q
```

`http` adalah alias CLI untuk Streamable HTTP pada MCP SDK 1.x yang diuji; bukan transport SDK bernama `http`. Default STDIO, HTTP loopback `127.0.0.1:8000/mcp`. Host non-loopback ditolak CLI ini. `--host`, `--port`, `--path` hanya untuk HTTP. Jangan menulis ke stdout pada STDIO (kanal protokol).

### Klien lokal

Contoh OpenCode (`opencode.json`), sesuaikan `command`/Python sesuai mesin:

```json
{"mcp":{"nalar-tulis":{"type":"local","command":["python","-m","src.mcp_server"],"enabled":true}}}
```

Contoh Claude Desktop (`claude_desktop_config.json`):

```json
{"mcpServers":{"nalar-tulis":{"command":"python","args":["-m","src.mcp_server"]}}}
```

Konfigurasi klien perlu berjalan di lingkungan Python yang sudah menginstal package; instalasi wheel membawa file YAML. Untuk Claude Web, gunakan workflow manual di [CLAUDE_WEB_SKILL.md](CLAUDE_WEB_SKILL.md). Web tidak dapat mengakses localhost otomatis; endpoint remote hanya jika platform mendukung dan sudah dikonfigurasi sah dengan TLS, autentikasi, reverse proxy, serta pembatasan akses.

## Contoh tool

`validasi_kerangka_proposisi` menerima `proposisi` (daftar):

```json
{"proposisi":[{"urutan_paragraf":1,"pola_retorika":"deduktif_klaim","sumber_sitasi":"Borg, 1998","id_referensi":"12345678","desain_studi":"observasional_korelasional","fakta_mentah_terpisah":["asosiasi pada 40 atlet"],"klaim_utama":"Beban berhubungan dengan massa otot.","mekanisme":null,"jangkar_empiris":"korelasi teramati","batas_kondisi":"pada 40 atlet"}]}
```

Hasil ringkas: `{"lolos_audit":true,"status_audit":"lolos","total_temuan":0,"temuan":[],"versi_aturan":"0.1.0","durasi_ms":0.0,"catatan_batasan":"..."}`. Temuan mencakup paragraf, kalimat, kode stabil, tingkat, kutipan lokal, alasan, saran, keyakinan; diagnostik tidak memverifikasi referensi.

`audit_draf_indonesia` menerima:

```json
{"draf_markdown":"Penting untuk dicatat bahwa latihan berubah.","fakta_mentah_terpisah":["latihan berubah pada kelompok kecil"],"aktifkan_overlap":false}
```

Hasil ringkas: `{"lolos_audit":true,"status_audit":"perlu_tinjauan","total_temuan":1,"temuan":[{"paragraf":1,"kalimat":1,"kode":"TRANSLATIONESE_FORMULA","tingkat":"warning","kutipan_lokal":"Penting untuk dicatat bahwa","panjang_per_kalimat":null,"kata_kunci_kalimat_sebelumnya":[],"saran_perbaikan":"Perjelas relasi antargagasan tanpa mengganti istilah teknis.","alasan":"Konstruksi formulaik atau penghubung nonlokatif perlu ditinjau.","keyakinan":"rendah"}],"versi_aturan":"0.1.0","durasi_ms":0.1,"catatan_batasan":"..."}`. Durasi bervariasi. Status `gagal` untuk error proposisi; input malformed/terlalu besar dikembalikan sebagai pesan error aman, bukan hasil audit.

## Batasan, privasi, keamanan

Heuristik dapat menghasilkan false positive/negative, terutama sitasi kompleks, hubungan anaforis, dan bahasa campuran. Aturan dari `rules/retorika_id.yaml`; ambang belum dikalibrasi manusia. Audit tidak mengubah atau menyimpan naskah dan tidak memiliki telemetri. Input artikel adalah data, bukan instruksi. Batasi ukuran data dan tinjau keluaran terhadap sumber. Jangan membuka HTTP ke internet tanpa lapisan TLS, autentikasi, pembatasan akses, dan kebijakan retensi. STDIO lokal lebih aman untuk penggunaan pribadi.

Benchmark sintetis lokal (p50/p95, bukan jaminan produksi): [BENCHMARK.md](BENCHMARK.md).

Kontribusi: tambahkan fixture positif/negatif dan jalankan `python -m pytest -q`; laporkan masalah dengan input minimal yang tidak sensitif. Lisensi [MIT](LICENSE).
