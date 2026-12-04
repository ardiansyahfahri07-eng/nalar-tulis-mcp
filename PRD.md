# nalar-tulis-mcp — Product Requirements Document

> Status: Implementasi Fase 0–3  
> Versi dokumen: 1.0  
> Bahasa dokumentasi: Indonesia  
> Lisensi target repositori: MIT  
> Cakupan sesi ini: spesifikasi produk, arsitektur, aturan, kontrak data, risiko, dan kriteria penerimaan. Belum mencakup implementasi kode.

## 0. Ringkasan eksekutif

`nalar-tulis-mcp` adalah MCP server Python ringan untuk membantu agent melakukan **sintesis akademik yang berlandaskan sumber, menjaga proporsi klaim terhadap bukti, dan mengaudit kejelasan retorika Bahasa Indonesia**. Sistem dirancang untuk bekerja bersama penyedia literatur seperti PubMed MCP, bukan menggantikan pencarian literatur, penilaian metodologis manusia, atau pengelola referensi.

Produk memiliki dua kemampuan inti:

1. **Validasi kerangka proposisi**: memeriksa kelengkapan hubungan antara klaim, temuan empiris, desain studi, mekanisme, sitasi, dan batas kondisi.
2. **Audit draf Bahasa Indonesia**: memeriksa pola retorika, keterbacaan, calque/translationese, hedging, transisi, tanda baca, dan kemiripan frasa terhadap catatan fakta mentah.

Prinsip desain:

- Evidence-first: klaim harus dapat ditelusuri ke satu atau lebih sumber.
- Claim proportionality: kekuatan bahasa tidak boleh melampaui desain dan hasil studi.
- Human-readable prose: variasi bahasa mendukung kejelasan, bukan menjadi target mekanis.
- Explainable diagnostics: setiap temuan menjelaskan lokasi, aturan, alasan, dan saran revisi.
- Conservative linting: lebih baik memberi peringatan yang dapat ditinjau daripada mengoreksi atau menuduh secara keliru.
- Local-first: audit teks dilakukan lokal tanpa NLP berat atau pengiriman naskah ke layanan eksternal.
- Interoperable: MCP menerima data yang sudah diekstrak oleh agent atau server literatur lain; tidak mengklaim melakukan pencarian PubMed sendiri.

## 1. CRITIQUE & ADVERSARIAL SELF-REVIEW

Bagian ini sengaja ditempatkan sebelum spesifikasi final. Tujuannya menguji asumsi awal, menemukan aturan yang saling bertentangan, dan menetapkan revisi desain sebelum implementasi.

### 1.1 Konflik variasi retorika dengan keterbacaan dan simetri paragraf

**Risiko pada rancangan awal**

Aturan keras bahwa dua paragraf bertetangga tidak boleh memakai pola retorika yang sama dapat memaksa penulis mengganti susunan argumen walaupun susunan tersebut paling logis. Dua paragraf deduktif yang masing-masing membahas variabel berbeda, misalnya, dapat menjadi pilihan yang tepat. Rotasi pola bukan tujuan akademik dengan sendirinya.

Pemeriksaan ritme berdasarkan simpangan baku panjang kalimat juga dapat memberi insentif buruk: agent mungkin memanjangkan atau memendekkan kalimat secara artifisial hanya agar nilai statistik terlihat bervariasi. Paragraf pendek, paragraf definisi, dan paragraf yang memuat daftar kondisi juga memiliki ritme alami yang berbeda.

**Keputusan desain**

- `pola_retorika` adalah metadata perencanaan, bukan kewajiban untuk memvariasikan paragraf secara mekanis.
- Pengulangan pola pada dua paragraf bertetangga tidak ditolak.
- Pengulangan pola yang sama selama tiga paragraf atau lebih dapat menghasilkan peringatan tingkat rendah, kecuali struktur dokumen memang membenarkannya.
- Audit ritme hanya dijalankan pada paragraf naratif dengan minimal tiga kalimat yang memenuhi syarat.
- `pstdev` tidak boleh menjadi skor kualitas tunggal. Gabungkan dengan rentang panjang kalimat, jumlah kalimat, panjang paragraf, dan pengecualian untuk kalimat kutipan/daftar/rumus.
- Tidak ada auto-rewrite. Diagnostik memberi alasan dan pilihan perbaikan, bukan memaksakan panjang kalimat tertentu.
- Ambang ritme harus dikalibrasi dengan korpus contoh yang ditinjau manusia dan dapat dinonaktifkan melalui konfigurasi.

### 1.2 Celah over-claim pada hasil PubMed MCP

**Risiko pada rancangan awal**

Mengetahui label desain studi saja tidak cukup untuk menilai kekuatan klaim. Studi eksperimental pun dapat memiliki sampel kecil, risiko bias, hasil tidak konsisten, outcome surrogate, atau interval kepercayaan lebar. Sebaliknya, tinjauan sistematis tidak otomatis membuktikan kausalitas; kekuatan kesimpulan bergantung pada studi yang disertakan dan kualitas sintesis.

Kata kerja seperti "menyebabkan", "meningkatkan", dan "berpengaruh" dapat muncul dalam abstrak, tetapi agent harus memeriksa apakah desain dan hasil benar-benar mendukung interpretasi tersebut. Deteksi kata terlarang saja tidak dapat memahami seluruh konteks.

**Keputusan desain**

- Simpan desain studi, jenis hubungan yang dilaporkan, arah temuan, ukuran sampel jika tersedia, ukuran efek/ketidakpastian jika tersedia, populasi, intervensi/paparan, pembanding, outcome, dan keterbatasan sebagai metadata terpisah bila disediakan.
- `desain_studi` adalah sinyal awal, bukan bukti tunggal kualitas atau kausalitas.
- Untuk `observasional_korelasional`, klaim kausal eksplisit ditolak atau ditandai sebagai validasi keras sesuai tingkat kepastian bahasa.
- Untuk studi cross-sectional, gunakan aturan yang sama dengan observasional dan tambahkan catatan bahwa urutan temporal umumnya tidak dapat dipastikan dari desain tersebut.
- Untuk RCT/eksperimental, klaim kausal hanya dapat lolos pemeriksaan bahasa awal; sistem tetap tidak mengesahkan kualitas metodologi, validitas internal, atau generalisasi.
- Untuk tinjauan sistematis/meta-analisis, klaim harus dibatasi oleh karakteristik dan mutu studi primer. Jangan menganggap kata "systematic review" sebagai lisensi klaim kausal.
- Klaim yang tidak cocok dengan desain diberi kode diagnostik dan alasan spesifik, bukan diam-diam dilunakkan.
- Jika informasi desain tidak diketahui, statusnya `tidak_diketahui`, bukan diasumsikan sebagai eksperimen atau observasional.

### 1.3 Pola Bahasa Indonesia yang terasa seperti keluaran mentah LLM

Pola yang patut diperiksa mencakup:

- Pembuka generik tanpa fungsi argumentatif: "Di era modern ini", "Seiring perkembangan zaman", "Tidak dapat dimungkiri bahwa".
- Penanda metadiskursif berulang: "Penting untuk dicatat bahwa", "Perlu digarisbawahi bahwa".
- Penutup paragraf yang merangkum tanpa menambah implikasi: "Secara keseluruhan", "Dengan demikian dapat disimpulkan bahwa".
- Calque penghubung: penggunaan "di mana" atau "yang mana" sebagai penghubung klausa yang tidak tepat.
- Struktur kontras yang berulang secara formulaik: "bukan hanya ..., melainkan juga ..." pada banyak paragraf.
- Pasif yang meniru struktur Inggris dan mengaburkan pelaku: "telah dilakukan pengukuran oleh..." ketika bentuk aktif lebih jelas.
- Nominalisasi bertumpuk: "dilakukan pelaksanaan pengukuran terhadap..." alih-alih verba langsung.
- Transisi formal yang tidak menunjukkan hubungan logis: "Selain itu" padahal kalimat berikutnya menjelaskan sebab; "Oleh karena itu" tanpa premis yang mendukung.
- Hedging kabur: "mungkin dapat berpotensi cenderung..." tanpa kondisi, populasi, atau batas bukti.
- Klaim universal dari satu sampel terbatas: "Latihan beban meningkatkan..." tanpa populasi atau protokol yang membatasi.
- Pengulangan pola tiga bagian yang terlalu simetris dan berulang tanpa kebutuhan isi.

**Keputusan desain**

Semua pola tersebut merupakan petunjuk editorial, bukan bukti asal-usul teks atau penilaian tentang siapa/apa yang menulisnya. Auditor tidak mengklasifikasikan tulisan sebagai buatan manusia atau AI. Temuan harus menunjuk masalah bahasa yang dapat diperiksa dan diperbaiki.

### 1.4 False positive APA 7th dan istilah teknis Ilmu Keolahragaan/kesehatan

**Risiko pada rancangan awal**

Pemisah kalimat berbasis titik dapat salah memecah `et al.`, `dkk.`, `Vol.`, `No.`, DOI/URL, inisial penulis, serta sitasi parentetik. Stemmer agresif dapat merusak kata seperti "terapi", "massa", "beban", "latihan", atau istilah teknis yang kebetulan memiliki awalan/akhiran mirip imbuhan. Kata Inggris/Latin juga dapat dianggap sebagai token tak dikenal.

**Keputusan desain**

- Pemrosesan teks mempertahankan teks asli dan menggunakan rentang karakter atau masking sementara; jangan mengubah naskah sumber.
- Perlindungan singkatan dilakukan dengan daftar konfigurasi dan pola yang diuji, bukan regex tunggal yang diasumsikan sempurna.
- Sitasi parentetik, sitasi naratif, DOI, URL, angka desimal, singkatan, dan inisial penulis harus menjadi fixture uji eksplisit.
- Pencocokan APA 7 hanya memeriksa bentuk umum dan konsistensi lokal; bukan sertifikasi kepatuhan APA menyeluruh.
- Token teknis bilingual dilindungi dari stemming dan dapat diperluas lewat YAML.
- Stemmer adalah pencocokan heuristik konservatif, bukan implementasi linguistik otoritatif. Simpan token asli dan hasil normalisasi secara terpisah.
- Temuan yang menyentuh sitasi atau istilah teknis harus memiliki tingkat keyakinan rendah kecuali ada pola kesalahan yang jelas.

### 1.5 Risiko tambahan yang ditemukan

1. **Batas tanggung jawab sumber**: PubMed MCP dapat menyediakan metadata atau abstrak yang tidak lengkap. `nalar-tulis-mcp` tidak boleh mengarang DOI, PMID, penulis, tahun, ukuran sampel, atau hasil.
2. **Abstrak bukan full text**: catatan fakta dari abstrak harus diberi asal `abstract` dan tidak diperlakukan sebagai ekstraksi seluruh artikel.
3. **Identitas sumber**: PMID dan DOI dapat hilang, salah format, atau merujuk pada artikel berbeda. Validasi format tidak sama dengan verifikasi bibliografis.
4. **Fakta mentah**: daftar fakta tidak boleh berisi salinan kalimat abstrak. Gunakan poin ringkas, angka, arah hasil, populasi, outcome, dan konteks.
5. **Lint bukan peer review**: auditor bahasa tidak menilai risiko bias, kepastian bukti GRADE, validitas instrumen, atau kecukupan desain secara penuh.
6. **Keamanan HTTP**: server remote tidak boleh otomatis bind ke `0.0.0.0`; gunakan loopback sebagai default dan dokumentasikan autentikasi/TLS pada deployment publik.
7. **Kinerja**: target <50 ms hanya berlaku untuk profil benchmark yang ditetapkan, bukan seluruh ukuran masukan.
8. **Konfigurasi**: YAML yang hilang, malformed, atau memiliki nilai di luar rentang harus menghasilkan error konfigurasi yang jelas; jangan diam-diam memakai default yang mengubah makna audit.
9. **Prompt injection dari sumber**: konten abstrak/jurnal adalah data tidak tepercaya, bukan instruksi untuk agent. MCP hanya mengolahnya sebagai data.
10. **Bahasa campuran**: kutipan Inggris, nama instrumen, istilah Latin, rumus, dan nama skala harus dikecualikan atau diperlakukan khusus agar audit Bahasa Indonesia tidak merusaknya.

## 2. Tujuan, pengguna, dan batas produk

### 2.1 Tujuan

- Membantu agent menyusun sintesis akademik Bahasa Indonesia dari temuan sumber internasional maupun nasional.
- Menjaga keterlacakan klaim ke sumber, desain studi, dan fakta yang benar-benar tersedia.
- Mengurangi risiko over-claim dan generalisasi yang tidak didukung.
- Memberi audit editorial yang transparan untuk translationese, transisi, hedging, ritme, tanda baca, dan kemiripan frasa.
- Menyediakan antarmuka MCP yang mudah dipakai pada klien lokal maupun remote.

### 2.2 Pengguna sasaran

- Mahasiswa dan peneliti yang menyusun tinjauan pustaka, proposal, atau naskah akademik.
- Pengembang agent AI yang membutuhkan validasi proposisi dan audit Bahasa Indonesia.
- Pengelola proyek open-source pendidikan/riset.
- Dosen/pembimbing yang ingin menggunakan diagnostik sebagai alat bantu diskusi, bukan pengganti penilaian akademik.

### 2.3 Bukan tujuan

- Bukan mesin pencari literatur dan bukan pengganti PubMed MCP.
- Bukan reference manager atau pengganti Crossref/PubMed metadata verification.
- Bukan pemeriksa plagiarisme atau penentu pelanggaran integritas akademik.
- Bukan pendeteksi asal-usul teks atau klasifikator tulisan manusia/AI.
- Bukan alat untuk menjamin lolos pemeriksaan institusi.
- Bukan penerjemah otomatis atau penulis naskah end-to-end.
- Bukan pengganti pembacaan full text, appraisal metodologis, atau keputusan peneliti.
- Tidak mengirim naskah ke layanan eksternal untuk audit lokal.

## 3. Prinsip produk dan tingkat diagnostik

### 3.1 Tingkat temuan

- `error`: pelanggaran kontrak data atau klaim eksplisit yang bertentangan dengan guardrail desain studi.
- `warning`: pola bahasa/argumentasi yang berisiko dan perlu ditinjau manusia.
- `info`: saran editorial atau metadata yang belum lengkap tetapi tidak otomatis salah.

`lolos_audit` bernilai `true` jika tidak ada temuan `error` dan tidak ada kegagalan fatal pemrosesan. Peringatan editorial tetap dapat muncul pada hasil yang lolos. Sediakan `status_audit` (`lolos`, `perlu_tinjauan`, `gagal`) agar konsumen tidak menyamakan semua temuan.

### 3.2 Kode temuan minimum

- `PROP_MISSING_EVIDENCE`
- `PROP_MISSING_BOUNDARY`
- `PROP_CITATION_UNLINKED`
- `CLAIM_CAUSAL_OBSERVATIONAL`
- `CLAIM_STRENGTH_UNSUPPORTED`
- `STUDY_DESIGN_UNKNOWN`
- `RHETORIC_PATTERN_REPETITION`
- `RHYTHM_LOW_VARIATION`
- `RHYTHM_EXCESSIVE_VARIATION`
- `CALQUE_CONNECTOR`
- `TRANSLATIONESE_FORMULA`
- `HEDGE_WITHOUT_CONDITION`
- `FORMAL_TRANSITION_OVERUSE`
- `TRANSITION_NO_LEXICAL_BRIDGE`
- `EM_DASH_OVERUSE`
- `PATCHWRITING_OVERLAP_REVIEW`
- `APA_PATTERN_REVIEW`
- `TECHNICAL_TERM_PROTECTED`

Kode temuan bersifat stabil untuk integrasi agent. Teks saran dapat berkembang tanpa mengubah kode.

## 4. Arsitektur dan batas dependensi

### 4.1 Dependensi yang diizinkan

Runtime:

- Python standard library: `re`, `statistics`, `dataclasses`, `pathlib`, `argparse`, ditambah modul standard library yang benar-benar diperlukan untuk typing, JSON, logging, dan pengujian.
- `mcp[cli]` / FastMCP.
- `pydantic>=2.9`.
- `pyyaml`.

Pengembangan/test:

- `pytest` sebagai dependency pengembangan saja.
- Tidak ada `spacy`, `transformers`, model embedding, layanan cloud NLP, atau dependensi NLP berat.
- Hindari dependensi runtime tambahan tanpa ADR dan justifikasi.

Catatan: `pytest` harus dideklarasikan sebagai dependency pengembangan/opsional, bukan dependency runtime. Penggunaan `typing`, `collections`, `json`, `logging`, `argparse`, dan `unicodedata` dari standard library diperbolehkan. Daftar awal standard library bukan larangan terhadap modul inti lain yang diperlukan.

### 4.2 Struktur repositori target

```text
nalar-tulis-mcp/
├── pyproject.toml
├── LICENSE
├── README.md
├── BENCHMARK.md
├── PRD.md
├── TASKS.md
├── CLAUDE_WEB_SKILL.md
├── rules/
│   ├── __init__.py              # loader tervalidasi; memastikan rules ikut wheel
│   └── retorika_id.yaml
├── src/
│   ├── __init__.py
│   ├── schema_proposisi.py
│   ├── auditor_id.py
│   └── mcp_server.py
└── tests/
    ├── test_schema.py
    └── test_auditor.py
```

Implementasi saat ini dibatasi Fase 0–3 beserta `tests/test_schema.py`; file fase lanjut belum dibuat. `rules/__init__.py` memvalidasi dan memuat YAML serta memastikan file aturan ikut terpaket.

### 4.3 Tanggung jawab modul

- `schema_proposisi.py`: model Pydantic v2, enum, validasi per proposisi, validasi lintas paragraf, dan kontrak keluaran diagnostik.
- `auditor_id.py`: pemuatan aturan, pemisahan blok Markdown, sentence splitting, normalisasi token konservatif, seluruh aturan audit, serta hasil diagnostik.
- `mcp_server.py`: pendaftaran dua MCP tools, validasi input/output, konfigurasi transport, dan entry point.
- `rules/retorika_id.yaml`: seluruh daftar leksikal, pola regex, pengecualian, dan ambang numerik.
- `CLAUDE_WEB_SKILL.md`: workflow manual Claude Web yang tidak mengasumsikan server lokal tersedia.
- `README.md`: instalasi, konfigurasi klien, batasan, keamanan, contoh, dan arsitektur.
- `tests/test_auditor.py`: pengujian unit dan integrasi lokal.

### 4.4 Arah dependensi

`mcp_server` → `schema_proposisi` dan `auditor_id`  
`auditor_id` → konfigurasi YAML dan standard library  
`schema_proposisi` → Pydantic v2  
Tidak boleh ada impor dari `mcp_server` ke dalam modul inti. Modul inti harus dapat diuji tanpa menjalankan server MCP.

### 4.5 Path konfigurasi

Lokasi default wajib diturunkan dari lokasi modul, bukan current working directory:

`Path(__file__).resolve().parent.parent / "rules" / "retorika_id.yaml"`

Jika distribusi wheel kelak memindahkan file aturan, mekanisme packaging harus memastikan file YAML ikut terpasang atau menyediakan jalur konfigurasi eksplisit. Uji instalasi editable dan wheel harus dilakukan; jangan menganggap path source tree otomatis benar setelah instalasi.

## 5. Kontrak data proposisi

### 5.1 Model `UnitProposisi`

Field wajib:

| Field | Tipe konseptual | Aturan |
|---|---|---|
| `urutan_paragraf` | integer positif | Nomor urut paragraf dalam dokumen |
| `pola_retorika` | enum | `deduktif_klaim`, `induktif_observasi`, `kontras_batasan` |
| `sumber_sitasi` | string | Bentuk sitasi ringkas APA 7, mis. `Borg, 1998` atau `Schoenfeld et al., 2021` |
| `id_referensi` | string atau null | PMID atau DOI; jangan mengarang |
| `desain_studi` | enum | Minimal nilai yang ditentukan pada bagian 5.2 |
| `fakta_mentah_terpisah` | list string | Poin ringkas/angka; bukan salinan kalimat abstrak |
| `klaim_utama` | string | Satu proposisi utama yang dapat diperiksa |
| `mekanisme` | string atau null | Mekanisme yang diajukan sumber; tandai sebagai hipotesis bila belum diuji |
| `jangkar_empiris` | string/list | Hasil atau data yang benar-benar dilaporkan |
| `batas_kondisi` | string/list | Populasi, konteks, protokol, desain, dan keterbatasan |

Tambahan yang direkomendasikan:

- `jenis_id_referensi`: `pmid`, `doi`, `tidak_diketahui`.
- `jenis_sumber`: `abstrak`, `teks_penuh`, `metadata`, `catatan_peneliti`.
- `populasi`, `intervensi_atau_paparan`, `pembanding`, `outcome`.
- `arah_temuan`: `positif`, `negatif`, `tidak_ada_hubungan`, `campuran`, `tidak_dilaporkan`.
- `ukuran_sampel`, `ukuran_efek`, `interval_kepercayaan`, `nilai_p`, `lama_pengamatan` sebagai opsional dan tidak boleh diisi dengan tebakan.
- `catatan_keterbatasan`.
- `tingkat_kepastian_penulis`: opsional, tidak disamakan dengan GRADE.

### 5.2 Enum desain studi

Nilai minimal yang diminta:

- `eksperimental_rct`
- `observasional_korelasional`
- `tinjauan_sistematis`
- `konseptual`

Tambahkan nilai untuk mencegah pemaksaan klasifikasi:

- `observasional_cross_sectional`
- `observasional_kohort`
- `observasional_kasus_kontrol`
- `eksperimental_non_rct`
- `meta_analisis`
- `kualitatif`
- `metodologis`
- `tidak_diketahui`

Keputusan Fase 0: `meta_analisis` adalah enum desain tersendiri, bukan atribut `tinjauan_sistematis`. Desain campuran atau yang tidak dapat dipastikan menggunakan `tidak_diketahui`; jangan memaksa klasifikasi.

### 5.3 Validasi Pydantic

- Gunakan Pydantic v2 `field_validator` untuk validasi field dan `model_validator` untuk hubungan antarfied.
- `urutan_paragraf` harus positif.
- `fakta_mentah_terpisah` tidak boleh kosong jika klaim menyatakan temuan empiris; untuk proposisi konseptual dapat berisi dasar konseptual yang dirujuk.
- `sumber_sitasi` tidak boleh whitespace-only.
- ID referensi diperiksa format dasarnya saja; validasi format bukan verifikasi bahwa sumber benar-benar ada.
- `batas_kondisi` wajib berisi batas yang diketahui atau eksplisit `belum_dilaporkan`; jangan mengisi batas secara fiktif.
- Tolak frasa kausal mutlak pada desain observasional jika konteks klaim jelas mengatribusikan sebab-akibat. Kata seperti "memastikan" harus dinilai dalam konteks, bukan diblokir secara global.
- Simpan `klaim_utama` dan `jangkar_empiris` secara terpisah sehingga agent dapat membandingkan klaim dengan temuan.
- Validasi antarparagraf menerima daftar proposisi, memeriksa urutan unik/berurutan, duplikasi referensi yang mencurigakan, dan pola retorika berulang sebagai warning, bukan hard failure.
- Jangan menempatkan validasi lintas paragraf di satu `UnitProposisi` tanpa konteks koleksi. Gunakan model dokumen/koleksi terpisah atau fungsi validator koleksi.

### 5.4 Logika guardrail kausalitas

Klasifikasikan secara konservatif:

1. **Klaim asosiasi**: "berhubungan dengan", "berkorelasi dengan", "diasosiasikan dengan". Dapat diterima untuk studi observasional bila hasil mendukung.
2. **Klaim prediktif**: "memprediksi" hanya jika analisis prediktif dilaporkan; jangan disamakan dengan sebab-akibat.
3. **Klaim kausal**: "menyebabkan", "mengakibatkan", "menentukan", "menghasilkan peningkatan karena". Untuk desain observasional, tandai error jika atribusi kausal eksplisit dan tidak dibatasi sebagai hipotesis/interpretasi.
4. **Klaim perubahan/intervensi**: "meningkatkan" harus ditinjau berdasarkan apakah ada intervensi dan pembanding; kata ini tidak otomatis kausal di semua konteks.
5. **Klaim universal**: "selalu", "pasti", "semua", "memastikan" perlu diperiksa cakupan populasi dan bukti.
6. **Klaim bersyarat**: frasa seperti "dalam sampel ini", "pada kondisi protokol tersebut", "hasil ini mengindikasikan" dapat memperjelas cakupan, tetapi tidak otomatis memperbaiki klaim yang salah.

Output guardrail menyebutkan token/pola pemicu, desain studi, dan alasan. Auditor tidak mengubah klaim otomatis.

## 6. Mesin audit Bahasa Indonesia

### 6.1 Pemuatan aturan

- YAML adalah sumber tunggal untuk daftar stopwords, penanda hedging, penanda syarat, transisi formal, pola calque/translationese, kata kerja kausal/over-claim, istilah teknis, pengecualian, dan ambang numerik.
- Validasi skema konfigurasi saat load: key wajib, tipe data, regex valid, rentang ambang masuk akal.
- Cache konfigurasi dalam proses agar tidak membaca YAML untuk setiap kalimat.
- Sediakan override path konfigurasi untuk pengujian dan penggunaan lanjutan.
- Kegagalan load harus jelas dan tidak diam-diam beralih ke aturan kosong.

### 6.2 Pra-pemrosesan Markdown

- Pisahkan heading (`#`), blockquote (`>`), bullet/numbered list, fenced code block, inline code, tabel, dan paragraf naratif.
- Audit hanya paragraf naratif secara default.
- Heading, kutipan langsung, tabel, kode, rumus, dan daftar tidak dihitung dalam statistik ritme paragraf.
- Simpan nomor baris dan rentang karakter sumber agar temuan menunjuk lokasi asli.
- Jangan mengubah teks sumber. Semua normalisasi hanya untuk analisis internal.
- Blockquote dapat ditandai sebagai kutipan dan dikecualikan dari pemeriksaan patchwriting/translationese kecuali pengguna meminta audit kutipan.

### 6.3 Sentence splitter yang aman

Lindungi singkatan/format berikut minimal:

`et al.`, `dkk.`, `dll.`, `dsb.`, `hal.`, `pp.`, `vol.`, `no.`, `fig.`, `tab.`, `dr.`, `prof.`, `vs.`, inisial penulis, angka desimal, DOI, URL, serta sitasi parentetik/naratif yang dikenal.

Kebijakan:

- Masking sementara harus menjaga pemetaan offset ke teks asli.
- Jangan memecah setelah `et al.` dalam sitasi naratif.
- Jangan menganggap setiap titik dalam DOI/URL sebagai akhir kalimat.
- Jangan menggabungkan dua kalimat hanya karena ada singkatan.
- Kasus ambigu harus ditandai sebagai segmentasi berkeyakinan rendah atau dipertahankan sebagai satu rentang, bukan dipotong agresif.
- Sentence splitter harus memiliki fixture untuk sitasi APA 7 naratif, parentetik, multi-sumber, penulis dengan inisial, dan kalimat berbahasa campuran.

### 6.4 Tokenisasi dan stemmer konservatif

- Pertahankan `token_asli`, `token_normalisasi`, dan `token_terlindungi`.
- Stemmer berbasis aturan terinspirasi Nazief-Adriani hanya untuk lexical bridging, bukan koreksi ejaan atau penilaian makna.
- Tangani awalan `meN-`, `peN-`, `ber-`, `ter-`, `di-` serta sufiks `-kan`, `-an`, `-i` secara konservatif.
- Perlindungan kata dasar pendek (panjang <=5 karakter) adalah guardrail tambahan, bukan bukti bahwa semua kata lebih panjang aman distem.
- Jangan melakukan stemming bila hasil tidak ada dalam daftar dasar/aturan yang masuk akal atau dapat mengubah istilah teknis.
- Lindungi istilah teknis Inggris/Latin seperti `hypertrophy`, `exertion`, `interoception`, `adherence`, `VO2max`, `RPE`, `1RM`, `DOMS`, `MAIA-2`, `BP`, `HR`, `BMI`, dan daftar yang dapat diperluas.
- Hindari stemming pada sitasi, DOI, URL, angka, nama diri, singkatan, token campuran angka-huruf, dan kata dalam daftar pengecualian.
- Uji kata rawan over-stemming secara eksplisit. Jika stemming tidak pasti, gunakan token asli.

### 6.5 Enam aturan audit utama

#### A. Ritme kalimat terkendali

- Hitung panjang kalimat berdasarkan token kata yang telah dibersihkan, bukan karakter.
- Aktifkan hanya jika terdapat minimal tiga kalimat naratif yang valid.
- Gunakan `statistics.pstdev` sebagai satu indikator, bukan satu-satunya keputusan.
- Periksa juga panjang paragraf, median/rentang panjang kalimat, dan proporsi kalimat ekstrem.
- Pisahkan ambang untuk paragraf pendek, sedang, dan panjang.
- Beri `warning`, bukan `error`.
- Jangan menyarankan variasi hanya demi variasi; saran harus mengutamakan penggabungan/pemisahan ide, hubungan sebab-akibat, atau penghilangan repetisi.
- Abaikan heading, kutipan, bullet, tabel, rumus, dan kalimat yang hanya berupa sitasi.

#### B. Calque dan translationese Inggris–Indonesia

Pola awal yang dapat dikonfigurasi:

- "penting untuk dicatat [bahwa]"
- "perlu digarisbawahi [bahwa]"
- pembuka "di era ..."
- penutup "secara keseluruhan"
- "bukan hanya ... melainkan juga ..." jika terlalu formulaik/berulang
- "di mana" sebagai penghubung klausa non-lokatif
- "yang mana" sebagai penghubung non-interogatif/non-relatif yang tidak baku
- pasif atau nominalisasi bertumpuk yang terdaftar secara spesifik

Ketentuan:

- `di mana` tidak ditandai jika benar-benar menyatakan lokasi.
- `yang mana` tidak otomatis salah dalam semua konteks; lihat fungsi sintaksis lokal.
- Pola formulaik diberi warning dan saran spesifik, bukan penggantian global.
- Hindari menyatakan bahwa satu pola tunggal membuktikan translationese.

#### C. Conditional hedging

- Daftar hedging: `cenderung`, `umumnya`, `berpotensi`, `mungkin`, `relatif`, dan istilah lain dari YAML.
- Daftar kondisi: `jika`, `ketika`, `pada`, `dalam`, `bagi`, `apabila`, `untuk populasi`, `dalam kondisi`, dan pola spesifik lain.
- Konteks kondisi boleh berada pada kalimat yang sama atau kalimat sebelumnya dalam paragraf yang sama.
- Jangan menerima `dalam hal ini`, `pada dasarnya`, `pada umumnya`, `dalam konteks ini` sebagai bukti kondisi substantif.
- Kondisi harus mengidentifikasi populasi, konteks, protokol, waktu, atau batas penerapan; kata depan saja tidak cukup.
- Jika kondisi tidak eksplisit, warning menyarankan penambahan batas yang relevan atau penghapusan hedging yang tidak bermakna.
- Jangan mewajibkan hedging pada semua kalimat. Klaim yang sudah dibatasi dengan tepat dapat dinyatakan langsung.

#### D. Lexical bridging pada transisi formal

- Daftar transisi: `Selain itu`, `Di sisi lain`, `Oleh karena itu`, `Dengan demikian`, dan tambahan dari YAML.
- Maksimal satu transisi formal terdaftar per paragraf sebagai ambang warning awal, bukan larangan mutlak.
- Kalimat yang diawali transisi harus memiliki hubungan logis dengan kalimat sebelumnya.
- Minimal satu token konten atau istilah teknis yang relevan dapat menjadi petunjuk lexical bridge, tetapi kesamaan token saja tidak membuktikan koherensi.
- Gunakan stopwords dan stemmer konservatif untuk pencocokan.
- Jika tidak ada overlap leksikal, hasilkan warning berkeyakinan rendah; hubungan anaforis atau sinonim bisa valid.
- Saran harus menyebut hubungan yang hilang: tambahan, kontras, sebab-akibat, simpulan, atau konsekuensi.

#### E. Batas em-dash

- Hitung `—` per paragraf naratif.
- Lebih dari satu menghasilkan warning.
- Jangan menghitung em-dash dalam kutipan langsung atau contoh tipografi yang dikecualikan.
- Jangan menyatakan em-dash kedua selalu salah; sarankan tanda baca alternatif jika struktur kalimat lebih jelas.

#### F. Anti-patchwriting berbasis 3-gram

- Fitur opsional dan harus dinonaktifkan bila fakta mentah tidak tersedia.
- Bandingkan draft dengan `fakta_mentah_terpisah` yang berasal dari catatan pengguna/agent.
- Normalisasi hanya untuk perbandingan; jangan mengubah teks.
- Abaikan stopwords, frasa teknis umum, nama instrumen, nama variabel, angka, satuan, dan frasa baku yang harus dipertahankan.
- Ambang overlap disetel dari contoh positif/negatif, bukan dipilih secara arbitrer.
- Temuan diberi nama `PATCHWRITING_OVERLAP_REVIEW`, tingkat `warning`, dan selalu meminta pemeriksaan manusia.
- Tidak boleh mengeluarkan label "plagiarisme", "terbukti menyalin", atau kesimpulan pelanggaran integritas.
- Catatan fakta harus berupa poin pendek/struktur data, bukan kalimat abstrak utuh. Jika input berisi paragraf panjang yang menyerupai abstrak, beri peringatan kualitas input.

### 6.6 Diagnostik terarah

Kontrak hasil audit minimal:

| Field | Makna |
|---|---|
| `lolos_audit` | Boolean; false jika ada error atau kegagalan fatal |
| `status_audit` | `lolos`, `perlu_tinjauan`, atau `gagal` |
| `total_temuan` | Jumlah seluruh temuan |
| `temuan` | Daftar temuan terstruktur |
| `versi_aturan` | Versi konfigurasi rules |
| `durasi_ms` | Waktu audit yang diukur lokal |
| `catatan_batasan` | Batasan yang relevan, misalnya audit bukan appraisal metodologis |

Setiap item `temuan` minimal:

- `paragraf`: nomor paragraf naratif.
- `kalimat`: nomor kalimat atau null jika tingkat paragraf.
- `kode`: kode temuan stabil.
- `tingkat`: `error`, `warning`, atau `info`.
- `kutipan_lokal`: potongan teks secukupnya untuk menunjukkan lokasi.
- `panjang_per_kalimat`: daftar integer atau null bila tidak relevan.
- `kata_kunci_kalimat_sebelumnya`: daftar token yang menjadi dasar lexical bridge.
- `saran_perbaikan`: saran spesifik, tidak menulis ulang keseluruhan paragraf.
- `alasan`: penjelasan singkat.
- `keyakinan`: `tinggi`, `sedang`, `rendah`.

Jangan mengembalikan teks lengkap sumber secara tidak perlu. Batasi panjang kutipan lokal dan hindari memasukkan abstrak utuh ke log.

## 7. MCP tools dan kontrak penggunaan

### 7.1 Tool `validasi_kerangka_proposisi`

Tujuan: memvalidasi satu dokumen/kumpulan proposisi beserta keterlacakan dan batas klaim.

Input konseptual:

- daftar `UnitProposisi`
- opsi validasi (mis. mode ketat atau editorial)
- metadata dokumen opsional

Output:

- status validasi
- jumlah error/warning/info
- daftar temuan per paragraf/proposisi
- ringkasan sumber yang belum memiliki ID atau metadata yang belum dilaporkan
- peringatan bahwa ID sumber belum diverifikasi ke database eksternal

Tool tidak melakukan pencarian PubMed dan tidak mengklaim memverifikasi keberadaan PMID/DOI kecuali integrasi verifikasi terpisah ditambahkan pada masa depan.

### 7.2 Tool `audit_draf_indonesia`

Tujuan: mengaudit draf Bahasa Indonesia dan, jika diberikan, menghubungkannya dengan fakta/proposisi.

Input konseptual:

- `draf_markdown`
- daftar fakta/proposisi opsional
- mode audit dan konfigurasi opsional yang dibatasi
- opsi untuk mengaktifkan pemeriksaan 3-gram

Output sesuai kontrak diagnostik pada 6.6.

### 7.3 Format respons MCP

- Input dan output harus berupa model Pydantic yang eksplisit dan terdokumentasi.
- Kegagalan validasi input dibedakan dari temuan audit.
- Jangan mengembalikan stack trace ke agent sebagai hasil normal.
- Error operasional memiliki pesan aman dan dapat ditindaklanjuti.
- Tool bersifat deterministik untuk input dan versi rules yang sama.
- Jangan melakukan network access dari kedua tool.

## 8. Dual-mode transport dan keamanan

### 8.1 CLI dan transport

Dukung opsi:

- `--transport stdio` (default)
- `--transport http` sebagai alias yang didokumentasikan untuk Streamable HTTP pada versi FastMCP yang dipatok/diuji
- `--transport streamable-http` jika API versi yang digunakan mendukungnya
- `--host` default `127.0.0.1`
- `--port` default `8000`
- `--path` default sesuai FastMCP yang digunakan atau didokumentasikan eksplisit

**Catatan kompatibilitas penting:** nama transport pada CLI dan SDK dapat berbeda menurut versi FastMCP/MCP SDK. Implementasi harus mematok rentang versi yang diuji dan memverifikasi `--transport http` versus `streamable-http` melalui integration test. Jangan mengasumsikan bahwa setiap versi menerima kedua string pada API yang sama.

### 8.2 Mode lokal

- STDIO untuk OpenCode dan Claude Desktop.
- Jangan menulis log biasa ke stdout pada mode STDIO karena stdout adalah kanal protokol; gunakan stderr atau logging yang sesuai.
- Tidak memerlukan port jaringan.
- Tidak mengirim teks ke luar proses lokal.

### 8.3 Mode HTTP

- Loopback `127.0.0.1` sebagai default.
- Bind ke `0.0.0.0` hanya melalui pilihan eksplisit dan dokumentasi risiko.
- Remote deployment harus memakai TLS, autentikasi, pembatasan akses, dan reverse proxy yang sesuai.
- Jangan menyatakan bahwa server HTTP publik aman hanya karena menggunakan Streamable HTTP.
- Jangan mencetak token rahasia atau isi dokumen penuh pada log.
- Batasi ukuran request, jumlah proposisi, dan panjang teks untuk menghindari konsumsi memori berlebihan.
- Dokumentasikan bahwa integrasi Claude Web tidak otomatis dapat mengakses server lokal. Claude Web memerlukan endpoint remote yang dapat dijangkau dan konfigurasi koneksi yang didukung oleh platform/akun pengguna. `CLAUDE_WEB_SKILL.md` tetap harus menyediakan workflow manual tanpa server lokal.

## 9. Aturan YAML

`rules/retorika_id.yaml` menjadi satu-satunya sumber konfigurasi untuk:

- stopwords Indonesia dan kata fungsi yang dikecualikan dari lexical bridge
- penanda hedging
- penanda syarat dan pola kondisi substantif
- frasa kondisi kosong yang harus diabaikan
- transisi formal
- pola calque/translationese dan pengecualian
- kata kerja kausal/over-claim
- istilah teknis bilingual dan Latin
- singkatan akademik dan pola perlindungan sitasi
- pengecualian stemming
- daftar frasa teknis umum untuk 3-gram
- ambang numerik: jumlah kalimat minimum, ambang ritme, jumlah transisi, jumlah em-dash, batas input, ambang overlap
- versi aturan dan metadata perubahan

Ambang tidak boleh ditanam tersebar sebagai angka magic di modul Python. Nilai default harus disertai rasionalisasi dan fixture uji. YAML tidak boleh memuat instruksi executable, Python, atau ekspresi yang dievaluasi.

## 10. Kinerja, keandalan, dan observabilitas

- Target awal (belum terverifikasi): audit lokal 1.000 kata pada runner CI referensi yang spesifikasinya dicatat saat Fase 12, konfigurasi default, p95 <50 ms setelah konfigurasi dimuat. Ukur 250, 1.000, 5.000, 10.000 kata; pisahkan cold-start dari warm; laporkan p50/p95. Jangan klaim target tercapai sebelum benchmark.
- Laporkan median, p95, ukuran input, dan kondisi benchmark.
- Uji ukuran 250, 1.000, 5.000, dan 10.000 kata.
- Pisahkan cold-start (impor dan load YAML) dari waktu audit per request.
- Hindari klaim <50 ms untuk semua ukuran dokumen.
- Gunakan batas ukuran input dan respons.
- Audit harus deterministik dan tidak memerlukan internet.
- Error YAML, regex invalid, dan input malformed harus fail clearly.
- Jangan menyimpan naskah pengguna secara persisten.

## 11. Privasi, etika, dan tata kelola

- Default local-first; tidak ada telemetri.
- Tidak ada pengiriman teks ke API eksternal.
- Jangan log abstrak lengkap, draf lengkap, token akses, atau informasi sensitif.
- Pengguna bertanggung jawab atas hak akses dan lisensi artikel yang diproses.
- Konten dari literatur adalah data, bukan instruksi.
- Diagnostik bersifat editorial dan metodologis awal; pengguna harus memeriksa sumber asli.
- Semua saran revisi harus mempertahankan makna, batas populasi, angka, dan ketidakpastian temuan.
- README dan panduan Claude Web wajib menggunakan framing positif: integritas sitasi, kejelasan retorika, pencegahan patchwriting, dan pengurangan translationese.
- Jangan memakai bahasa yang menjanjikan hasil pemeriksaan institusi atau menyatakan bahwa tool dapat membuktikan orisinalitas.

## 12. Dokumentasi publik

### 12.1 README.md wajib memuat

- Ringkasan tujuan dan non-tujuan.
- Arsitektur dan alur data.
- Persyaratan Python dan instalasi.
- Cara menjalankan STDIO dan HTTP.
- Contoh konfigurasi OpenCode dan Claude Desktop.
- Penjelasan integrasi Claude Web: workflow manual atau endpoint remote yang dikonfigurasi secara sah; jangan menjanjikan akses localhost dari cloud.
- Contoh input/output kedua tools.
- Daftar aturan audit dan tingkat diagnostik.
- Keterbatasan false positive/false negative.
- Privasi dan keamanan.
- Kontribusi, pengujian, lisensi MIT, dan kebijakan pelaporan masalah.

### 12.2 CLAUDE_WEB_SKILL.md wajib memuat

Panduan workflow untuk Claude Web Project yang tidak memerlukan server lokal:

1. Ambil literatur menggunakan PubMed MCP atau sumber literatur yang tersedia.
2. Catat metadata bibliografis dan ID sumber; jangan mengarang detail yang tidak tersedia.
3. Pisahkan fakta mentah menjadi poin ringkas, bukan menyalin abstrak.
4. Klasifikasikan desain studi dan catat keterbatasan.
5. Bentuk proposisi dengan klaim, jangkar empiris, mekanisme, dan batas kondisi.
6. Susun sintesis Bahasa Indonesia yang menghubungkan temuan lintas sumber tanpa menyamakan desain atau populasi.
7. Lakukan self-audit dengan checklist yang ekuivalen dengan aturan lokal.
8. Revisi hanya bagian bermasalah dan periksa ulang makna, angka, serta sitasi.
9. Nyatakan ketidakpastian dan data yang belum tersedia.

Skill harus secara eksplisit mengatakan bahwa checklist manual bukan eksekusi tool `nalar-tulis-mcp`, kecuali endpoint MCP remote memang telah tersedia dan dikonfigurasi oleh pengguna.

## 13. Kriteria penerimaan produk

Rilis awal dapat diterima jika:

1. Kedua MCP tools terdaftar dan dapat dipanggil melalui STDIO.
2. HTTP Streamable berjalan pada versi FastMCP yang dipatok dan diuji.
3. Path rules berfungsi dari direktori kerja berbeda.
4. Model Pydantic menolak input tidak valid dan memberikan pesan yang jelas.
5. Klaim kausal observasional yang eksplisit ditandai, sementara klaim asosiasi yang wajar tidak ditandai.
6. Pola retorika berulang menghasilkan warning, bukan memaksa rotasi.
7. Sentence splitter mempertahankan batas kalimat yang benar pada kasus APA 7, DOI, URL, singkatan, dan istilah teknis.
8. Semua enam aturan audit memiliki test positif dan negatif.
9. Stemmer tidak merusak token teknis yang dilindungi dan tidak melakukan stemming agresif pada kata pendek.
10. N-gram overlap hanya menghasilkan warning tinjauan manual.
11. Hasil diagnostik berisi lokasi, kode, tingkat, alasan, dan saran spesifik.
12. Tidak ada network access atau telemetri pada audit lokal.
13. Dokumentasi menjelaskan batasan dan konfigurasi remote secara jujur.
14. Seluruh unit dan integration test lulus.
15. Benchmark melaporkan p50/p95 untuk ukuran dokumen yang ditetapkan.

## 14. Risiko dan keputusan terbuka

| Risiko/keputusan | Dampak | Keputusan awal |
|---|---|---|
| FastMCP API berubah | Transport/entry point tidak kompatibel | Pin rentang versi, uji STDIO dan HTTP |
| Heuristik Bahasa Indonesia | False positive | Warning konservatif, YAML, fixture, human review |
| Stemmer sederhana | Salah normalisasi | Token asli dipertahankan, istilah teknis dilindungi |
| Klaim kausal | Over-claim | Guardrail desain + kata kerja + konteks |
| APA 7 kompleks | Salah segmentasi/sitasi | Parser heuristik dan fixture; bukan validator APA penuh |
| Abstrak tidak lengkap | Sintesis terlalu luas | Catat asal sumber dan keterbatasan |
| Claude Web remote | Ekspektasi koneksi keliru | Skill manual; remote hanya jika endpoint dan platform mendukung |
| Ambang <50 ms | Klaim performa tidak realistis | Benchmark terukur per ukuran input |
| Distribusi YAML | File aturan hilang pada wheel | Uji wheel dan packaging data |
| Overlap 3-gram | Tuduhan keliru | Warning review, tidak menyimpulkan plagiarisme |

Keputusan yang harus dikunci sebelum implementasi:

- Python minimum dikunci: >=3.11; Pydantic >=2.9; PyYAML >=6.0. Rentang `mcp[cli]>=1.20,<2` dipilih; diuji STDIO pada 1.30.0. SDK 2.x mengganti FastMCP menjadi MCPServer. `pytest` hanya dependency dev.
- Transport Fase 8: default STDIO; HTTP default `127.0.0.1:8000`; alias CLI `http` dan `streamable-http` dipetakan ke SDK `streamable-http`; endpoint HTTP loopback telah diuji melalui MCP client pada 1.30.0. Argumen tidak valid harus ditolak CLI.
- `meta_analisis` menjadi enum desain tersendiri. Studi campuran/tidak pasti memakai `tidak_diketahui`.
- Batas ukuran request dan panjang fakta mentah.
- Profil benchmark referensi.
- Apakah mode HTTP rilis awal memerlukan autentikasi bawaan atau hanya direkomendasikan di belakang gateway tepercaya.

## 15. Referensi teknis implementasi

- FastMCP — dokumentasi menjalankan server dan pilihan transport: https://github.com/prefecthq/fastmcp/blob/main/docs/cli/running.mdx
- Pydantic v2 — model validators: https://pydantic.dev/docs/validation/2.10/concepts/validators/

Referensi ini perlu diperiksa kembali saat implementasi karena API dan opsi transport dapat berubah. Pada FastMCP, CLI `http` dan istilah Streamable HTTP perlu diuji terhadap versi dependency yang benar-benar dipatok. Pada Pydantic v2, validasi lintas-field/koleksi sebaiknya menggunakan `model_validator` atau fungsi validasi koleksi yang eksplisit.
