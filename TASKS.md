# nalar-tulis-mcp — Implementation Tasks

> Status: Fase 0–3 diimplementasikan; fase lanjutan belum dikerjakan  
> Tujuan: membangun repositori open-source `nalar-tulis-mcp` secara bertahap dan dapat diverifikasi.  
> Batas sesi blueprint: dokumen ini tidak mengimplementasikan file kode, YAML, skill, atau unit test.

## Aturan eksekusi coding agent

1. Kerjakan berurutan per fase. Jangan melompati kontrak data atau fixture sebelum mengimplementasikan aturan audit.
2. Sebelum membuat file target, periksa apakah file/fitur sudah ada. Jangan menimpa implementasi yang valid tanpa alasan.
3. Jangan menambah dependency runtime di luar PRD tanpa mencatat alasan dan meminta persetujuan.
4. Jangan membuat klaim bahwa DOI/PMID telah diverifikasi jika tidak ada koneksi ke layanan bibliografi.
5. Jangan mengubah naskah input. Audit harus non-destruktif.
6. Semua istilah dokumentasi memakai framing integritas akademik, kejelasan retorika, pencegahan patchwriting, dan pengurangan translationese.
7. Jangan menulis file lain di luar struktur repositori yang disetujui tanpa memperbarui PRD/TASKS terlebih dahulu.
8. Setiap fase harus menghasilkan ringkasan file berubah, perintah uji, hasil uji, risiko tersisa, dan keputusan yang dibutuhkan.
9. Tidak boleh menyatakan selesai hanya karena proses tidak melempar exception. Periksa output dan assertion.
10. Jika spesifikasi ambigu, pilih perilaku konservatif dan dokumentasikan keputusan; jangan menambah aturan keras yang memaksa gaya penulisan.

## Definition of Done global

- [ ] Semua acceptance criteria PRD terpenuhi.
- [ ] `pytest` lulus 100% pada seluruh suite yang tersedia.
- [ ] Test positif dan negatif tersedia untuk setiap aturan.
- [ ] Kasus APA 7, DOI/URL, singkatan, istilah teknis olahraga/kesehatan, dan teks bilingual lulus.
- [ ] STDIO dan Streamable HTTP berhasil diuji.
- [ ] Path YAML aman dari perubahan current working directory.
- [ ] Tidak ada dependency NLP berat atau network call pada audit lokal.
- [ ] Benchmark p50/p95 dicatat untuk ukuran input yang didefinisikan.
- [ ] README, CLAUDE_WEB_SKILL, lisensi, dan batasan produk konsisten.
- [ ] Tidak ada klaim bahwa tool mendeteksi asal-usul tulisan atau memutuskan plagiarisme.

---

## Fase 0 — Konfirmasi keputusan dan ruang lingkup

### T0.1 Kunci versi runtime
- [ ] Tetapkan Python minimum (rekomendasi 3.11).
- [ ] Tetapkan rentang FastMCP yang kompatibel dan versi Pydantic v2 minimum.
- [ ] Tetapkan versi PyYAML.
- [ ] Catat dependency runtime dan dependency pengembangan secara terpisah.
- [ ] Kriteria selesai: matriks versi dan alasan kompatibilitas tercatat di PRD/pyproject.

### T0.2 Kunci transport
- [ ] Verifikasi apakah versi FastMCP terpilih menerima `http`, `streamable-http`, atau keduanya pada API SDK dan CLI.
- [ ] Tetapkan default host `127.0.0.1` dan port.
- [ ] Tetapkan perilaku argumen CLI yang tidak valid.
- [ ] Kriteria selesai: keputusan transport dapat diuji otomatis dan tidak bergantung asumsi nama alias.

### T0.3 Kunci skema desain studi
- [ ] Putuskan status `meta_analisis` sebagai enum tersendiri atau atribut.
- [ ] Tambahkan `tidak_diketahui` dan tipe observasional lain.
- [ ] Tetapkan aturan untuk studi mixed-methods dan desain yang tidak dapat dipastikan.
- [ ] Kriteria selesai: tidak ada desain yang dipaksa ke kategori yang tidak sesuai.

### T0.4 Kunci profil performa
- [ ] Tetapkan perangkat/runner benchmark referensi.
- [ ] Tetapkan ukuran dokumen benchmark 250, 1.000, 5.000, dan 10.000 kata.
- [ ] Bedakan cold-start dari waktu audit per request.
- [ ] Kriteria selesai: target p95 <50 ms hanya diklaim untuk profil yang disepakati.

---

## Fase 1 — Bootstrap repositori dan packaging

### T1.1 Buat struktur dasar
- [ ] Buat `src/`, `rules/`, dan `tests/`.
- [ ] Tambahkan `src/__init__.py`.
- [ ] Pastikan layout `src` package dapat diimpor secara konsisten.
- [ ] Kriteria selesai: import package bekerja dari instalasi editable.

### T1.2 Buat `pyproject.toml`
- [ ] Definisikan nama package `nalar-tulis-mcp`.
- [ ] Definisikan metadata, deskripsi, versi, Python minimum, dan lisensi MIT.
- [ ] Definisikan dependency runtime: `mcp[cli]`, `pydantic>=2.9`, `pyyaml`.
- [ ] Definisikan `pytest` sebagai dependency pengembangan.
- [ ] Definisikan konfigurasi pytest dan package discovery.
- [ ] Pastikan YAML rules ikut terpaket pada distribusi.
- [ ] Kriteria selesai: instalasi editable berhasil dan metadata package dapat dibaca.

### T1.3 Tambahkan lisensi dan hygiene repo
- [ ] Buat `LICENSE` MIT.
- [ ] Tambahkan `.gitignore` yang sesuai untuk Python dan virtual environment.
- [ ] Pastikan tidak ada secret, cache, atau file lokal yang ikut commit.
- [ ] Kriteria selesai: pemeriksaan struktur repositori bersih.

### T1.4 Uji distribusi
- [ ] Bangun wheel dan source distribution.
- [ ] Instal wheel ke environment bersih.
- [ ] Verifikasi file `retorika_id.yaml` tersedia pada instalasi.
- [ ] Jalankan smoke test import dari direktori kerja di luar repo.
- [ ] Kriteria selesai: package tidak bergantung pada current working directory atau struktur source tree yang tidak ikut distribusi.

---

## Fase 2 — Konfigurasi aturan YAML

### T2.1 Rancang skema konfigurasi
- [ ] Tentukan versi rules.
- [ ] Kelompokkan stopwords, hedging, kondisi, kondisi kosong, transisi, calque, over-claim, singkatan, istilah teknis, pengecualian stemming, frasa umum, dan ambang numerik.
- [ ] Setiap daftar memiliki komentar/metadata rasionalisasi di dokumentasi.
- [ ] Kriteria selesai: setiap aturan yang dapat diubah tanpa kode berada di YAML.

### T2.2 Susun kamus awal Bahasa Indonesia
- [ ] Tambahkan stopwords yang relevan untuk lexical bridge.
- [ ] Tambahkan penanda hedging.
- [ ] Tambahkan penanda kondisi substantif.
- [ ] Tambahkan frasa kondisi kosong yang harus diabaikan.
- [ ] Tambahkan transisi formal.
- [ ] Tambahkan pola calque dan translationese.
- [ ] Tambahkan verba kausal/over-claim dan pola klaim universal.
- [ ] Tambahkan pengecualian konteks lokatif untuk "di mana".
- [ ] Kriteria selesai: kamus memiliki contoh positif dan negatif untuk setiap kategori.

### T2.3 Susun perlindungan teknis dan sitasi
- [ ] Tambahkan singkatan Indonesia/Inggris yang diminta.
- [ ] Tambahkan istilah Ilmu Keolahragaan dan kesehatan: hypertrophy, exertion, interoception, adherence, VO2max, RPE, 1RM, DOMS, MAIA-2, dan istilah lain yang ditemukan pada fixture.
- [ ] Tambahkan pola DOI, URL, angka desimal, inisial, serta sitasi.
- [ ] Tambahkan frasa teknis umum yang dikecualikan dari overlap.
- [ ] Kriteria selesai: semua token terlindungi dipertahankan oleh tokenizer/stemmer.

### T2.4 Tetapkan ambang numerik
- [ ] Tetapkan minimal kalimat untuk ritme.
- [ ] Tetapkan rentang panjang paragraf.
- [ ] Tetapkan ambang variasi ritme awal.
- [ ] Tetapkan batas transisi formal dan em-dash.
- [ ] Tetapkan batas ukuran input dan jumlah proposisi.
- [ ] Tetapkan ambang 3-gram awal dari fixture, bukan asumsi tanpa data.
- [ ] Kriteria selesai: tidak ada angka magic tersebar di modul.

### T2.5 Validasi dan load rules
- [ ] Implementasikan validasi struktur YAML.
- [ ] Validasi regex saat konfigurasi dimuat.
- [ ] Validasi rentang ambang dan key wajib.
- [ ] Terapkan path default berbasis `Path(__file__).resolve().parent.parent / "rules" / "retorika_id.yaml"`.
- [ ] Sediakan override path untuk test.
- [ ] Cache rules dalam proses.
- [ ] Kriteria selesai: malformed/missing rules menghasilkan error jelas; konfigurasi valid dapat dimuat dari cwd mana pun.

---

## Fase 3 — Model proposisi dan validasi evidence

### T3.1 Definisikan enum
- [ ] Buat enum `pola_retorika`.
- [ ] Buat enum `desain_studi`.
- [ ] Buat enum tingkat temuan dan status audit.
- [ ] Sertakan nilai `tidak_diketahui`.
- [ ] Kriteria selesai: serialisasi dan validasi enum deterministik.

### T3.2 Implementasikan `UnitProposisi`
- [ ] Tambahkan seluruh field wajib PRD.
- [ ] Tambahkan field rekomendasi yang disetujui: jenis sumber, populasi, paparan/intervensi, pembanding, outcome, arah temuan, ukuran sampel/efek, keterbatasan.
- [ ] Tetapkan field opsional dengan nullability eksplisit.
- [ ] Gunakan konfigurasi Pydantic v2 yang sesuai.
- [ ] Kriteria selesai: model menerima data valid dan menolak tipe/field wajib yang tidak valid.

### T3.3 Validasi field
- [ ] `urutan_paragraf` harus integer positif.
- [ ] `sumber_sitasi` tidak boleh kosong.
- [ ] ID PMID/DOI diperiksa format dasar.
- [ ] Fakta mentah empiris wajib tersedia untuk klaim empiris.
- [ ] Fakta mentah tidak boleh berupa whitespace atau daftar kosong tanpa alasan.
- [ ] Batas kondisi harus eksplisit atau ditandai belum dilaporkan.
- [ ] Kriteria selesai: seluruh kondisi memiliki test positif dan negatif.

### T3.4 Validasi klaim terhadap desain
- [ ] Buat kategori bahasa asosiasi, prediktif, kausal, perubahan/intervensi, dan universal.
- [ ] Tolak/beri error pada klaim kausal eksplisit untuk desain observasional.
- [ ] Jangan menolak klaim asosiasi yang sesuai.
- [ ] Tandai kata "meningkatkan" berdasarkan konteks desain/intervensi, bukan sebagai kata terlarang universal.
- [ ] Jangan menganggap RCT otomatis menjamin kausalitas yang kuat atau generalisasi.
- [ ] Jangan menganggap tinjauan sistematis otomatis membuktikan kausalitas.
- [ ] Kriteria selesai: test matriks desain × jenis klaim lulus.

### T3.5 Validasi koleksi proposisi
- [ ] Buat kontrak dokumen/koleksi untuk validasi antarparagraf.
- [ ] Periksa urutan paragraf unik dan konsisten.
- [ ] Tandai pengulangan pola retorika tiga paragraf atau lebih sebagai warning.
- [ ] Jangan menolak dua paragraf bertetangga yang memakai pola sama.
- [ ] Periksa referensi berulang dan ID yang tampak bertentangan tanpa mengasumsikan duplikasi sebagai kesalahan.
- [ ] Kriteria selesai: validasi koleksi tidak memerlukan konteks yang tidak tersedia pada model tunggal.

### T3.6 Definisikan model diagnostik
- [ ] Tambahkan `lolos_audit`, `status_audit`, `total_temuan`, `temuan`.
- [ ] Tambahkan `versi_aturan`, `durasi_ms`, dan `catatan_batasan`.
- [ ] Setiap temuan memiliki paragraf, kalimat, kode, tingkat, alasan, saran, dan keyakinan.
- [ ] Tambahkan `panjang_per_kalimat` dan `kata_kunci_kalimat_sebelumnya`.
- [ ] Kriteria selesai: schema output stabil dan serializable.

---

## Fase 4 — Preprocessing Markdown dan segmentasi kalimat

### T4.1 Pisahkan blok Markdown
- [ ] Deteksi heading.
- [ ] Deteksi blockquote.
- [ ] Deteksi bullet dan numbered list.
- [ ] Deteksi fenced code block dan inline code.
- [ ] Deteksi tabel dan rumus yang jelas.
- [ ] Pertahankan nomor baris dan offset teks.
- [ ] Kriteria selesai: hanya paragraf naratif yang masuk audit default.

### T4.2 Lindungi sitasi dan singkatan
- [ ] Implementasikan masking sementara dengan pemetaan offset.
- [ ] Lindungi `et al.`, `dkk.`, `dll.`, `dsb.`, `hal.`, `pp.`, `vol.`, `no.`, `fig.`, `tab.`, `dr.`, `prof.`, `vs.`.
- [ ] Lindungi sitasi parentetik dan naratif.
- [ ] Lindungi inisial penulis, DOI, URL, angka desimal, dan token teknis.
- [ ] Pulihkan teks asli setelah segmentasi.
- [ ] Kriteria selesai: tidak ada teks sitasi yang hilang/berubah dan batas kalimat sesuai fixture.

### T4.3 Implementasikan sentence splitter
- [ ] Pisahkan kalimat setelah tanda akhir yang valid.
- [ ] Jangan pecah pada singkatan yang dilindungi.
- [ ] Tangani tanda tanya/seru dan tanda kutip.
- [ ] Tangani sitasi di akhir kalimat.
- [ ] Tangani teks campuran Indonesia-Inggris.
- [ ] Kriteria selesai: seluruh fixture segmentasi lulus dan offset menunjuk teks sumber.

---

## Fase 5 — Tokenisasi dan stemmer konservatif

### T5.1 Tokenisasi
- [ ] Pertahankan token asli.
- [ ] Pisahkan token teknis, angka, satuan, singkatan, dan kata biasa.
- [ ] Jangan memodifikasi teks sumber.
- [ ] Kriteria selesai: tokenisasi stabil pada teks Indonesia, Inggris, dan campuran.

### T5.2 Perlindungan istilah
- [ ] Lindungi istilah teknis dari YAML.
- [ ] Lindungi sitasi, DOI, URL, nama instrumen, angka, dan singkatan.
- [ ] Kriteria selesai: token teknis tetap identik pada hasil normalisasi.

### T5.3 Stemmer ringan
- [ ] Implementasikan penghapusan imbuhan secara konservatif sesuai PRD.
- [ ] Tangani awalan meN-, peN-, ber-, ter-, di-.
- [ ] Tangani akhiran -kan, -an, -i.
- [ ] Terapkan guardrail kata dasar <=5 karakter.
- [ ] Terapkan daftar pengecualian dan validasi hasil.
- [ ] Jika ragu, pertahankan token asli.
- [ ] Kriteria selesai: tidak ada over-stemming pada fixture kata rawan dan istilah teknis.

### T5.4 Uji lexical normalization
- [ ] Uji pasangan bentuk berimbuhan dan kata dasar yang valid.
- [ ] Uji kata pendek yang tidak boleh dipotong.
- [ ] Uji istilah teknis Inggris/Latin.
- [ ] Uji kata dengan awalan yang tampak seperti imbuhan tetapi merupakan bagian kata dasar.
- [ ] Kriteria selesai: lexical bridge bekerja tanpa mengubah token sumber.

---

## Fase 6 — Implementasi enam aturan audit

### T6.1 Ritme kalimat terkendali
- [ ] Hitung jumlah kata per kalimat.
- [ ] Hitung `pstdev` hanya jika minimal tiga kalimat.
- [ ] Perhitungkan panjang paragraf dan kalimat ekstrem.
- [ ] Kecualikan heading, kutipan, bullet, tabel, rumus, dan paragraf nonnaratif.
- [ ] Keluarkan warning dengan saran yang mengutamakan alur ide.
- [ ] Kriteria selesai: kasus ritme terlalu datar dan terlalu bervariasi terdeteksi; paragraf pendek/terstruktur tidak mendapat false positive.

### T6.2 Calque dan translationese
- [ ] Deteksi formula metadiskursif.
- [ ] Deteksi pembuka/penutup generik.
- [ ] Deteksi "di mana" sebagai penghubung nonlokatif.
- [ ] Deteksi "yang mana" pada konstruksi nonbaku.
- [ ] Deteksi pola kontras formulaik berulang.
- [ ] Tambahkan pengecualian untuk pemakaian lokatif dan kutipan.
- [ ] Kriteria selesai: pasangan contoh bermasalah dan contoh sah lulus sesuai ekspektasi.

### T6.3 Conditional hedging
- [ ] Deteksi hedging.
- [ ] Deteksi kondisi substantif pada kalimat yang sama.
- [ ] Izinkan kondisi yang jelas dari kalimat sebelumnya dalam paragraf sama.
- [ ] Abaikan frasa kosong seperti "dalam hal ini", "pada dasarnya", "pada umumnya", "dalam konteks ini".
- [ ] Jangan menganggap kata depan saja sebagai kondisi.
- [ ] Keluarkan saran spesifik tentang populasi/kondisi/protokol yang belum dijelaskan.
- [ ] Kriteria selesai: hedging tanpa kondisi ditandai; hedging dengan konteks yang sah tidak ditandai.

### T6.4 Transisi formal dan lexical bridging
- [ ] Hitung transisi formal per paragraf.
- [ ] Tandai penggunaan berlebih sebagai warning.
- [ ] Bandingkan token konten kalimat transisi dengan kalimat sebelumnya.
- [ ] Gunakan stopwords dan normalisasi konservatif.
- [ ] Turunkan tingkat keyakinan jika relasi mungkin anaforis/sinonim.
- [ ] Saran menyebut hubungan logis yang perlu diperjelas.
- [ ] Kriteria selesai: transisi tanpa hubungan terdeteksi; transisi dengan jembatan leksikal yang sah tidak ditandai.

### T6.5 Em-dash
- [ ] Hitung em-dash per paragraf naratif.
- [ ] Warning jika melebihi ambang YAML.
- [ ] Abaikan kutipan dan blok yang dikecualikan.
- [ ] Kriteria selesai: satu em-dash lolos; jumlah di atas ambang menghasilkan warning.

### T6.6 Anti-patchwriting 3-gram
- [ ] Implementasikan fitur opsional.
- [ ] Bandingkan teks draft dengan fakta mentah terpisah.
- [ ] Abaikan stopwords, istilah teknis, nama instrumen, angka, satuan, dan frasa umum.
- [ ] Terapkan ambang dari YAML.
- [ ] Hasilkan warning tinjauan manual saja.
- [ ] Jangan memberi label plagiarisme atau kesimpulan pelanggaran.
- [ ] Kriteria selesai: overlap tinggi pada frasa nonumum terdeteksi; overlap istilah teknis/fakta numerik umum tidak menghasilkan tuduhan.

---

## Fase 7 — Orkestrasi audit dan diagnostik

### T7.1 Pipeline audit
- [ ] Implementasikan urutan preprocessing → segmentasi → tokenisasi → aturan audit → agregasi.
- [ ] Pastikan setiap aturan dapat diaktifkan/nonaktifkan secara eksplisit.
- [ ] Pastikan konfigurasi rules dimuat satu kali per proses.
- [ ] Kriteria selesai: audit deterministik dan tidak mengubah input.

### T7.2 Diagnostik spesifik
- [ ] Isi semua field diagnostik.
- [ ] Pastikan nomor paragraf/kalimat akurat.
- [ ] Batasi panjang kutipan lokal.
- [ ] Sertakan alasan dan saran per temuan.
- [ ] Sertakan keyakinan.
- [ ] Kriteria selesai: agent dapat merevisi satu kalimat bermasalah tanpa menulis ulang seluruh dokumen.

### T7.3 Status audit
- [ ] `lolos_audit=false` jika ada error atau kegagalan fatal.
- [ ] Warning saja menghasilkan `status_audit=perlu_tinjauan` dan tidak otomatis dianggap gagal keras.
- [ ] Info tidak menggagalkan audit.
- [ ] Kriteria selesai: status konsisten dengan severity dan terdokumentasi.

### T7.4 Batas input dan error
- [ ] Terapkan batas ukuran draft dan jumlah proposisi.
- [ ] Tangani YAML invalid, regex invalid, tipe input salah, dan teks kosong.
- [ ] Jangan mengembalikan stack trace atau isi naskah penuh.
- [ ] Kriteria selesai: semua error operasional dapat ditangani agent secara aman.

---

## Fase 8 — FastMCP server dan CLI

### T8.1 Buat `validasi_kerangka_proposisi`
- [ ] Daftarkan tool.
- [ ] Gunakan model input/output Pydantic.
- [ ] Panggil validator koleksi.
- [ ] Kembalikan error/warning/info yang terstruktur.
- [ ] Kriteria selesai: tool dapat dipanggil melalui MCP client dan mengembalikan schema yang stabil.

### T8.2 Buat `audit_draf_indonesia`
- [ ] Daftarkan tool.
- [ ] Terima Markdown dan fakta/proposisi opsional.
- [ ] Panggil pipeline audit.
- [ ] Kembalikan diagnostik terarah.
- [ ] Kriteria selesai: tool dapat dipanggil melalui MCP client.

### T8.3 Implementasikan CLI
- [ ] Tambahkan `--transport` default `stdio`.
- [ ] Tambahkan pilihan HTTP/Streamable HTTP sesuai versi dependency.
- [ ] Tambahkan `--host`, `--port`, dan `--path`.
- [ ] Validasi kombinasi argumen.
- [ ] Pastikan log STDIO tidak mencemari stdout protokol.
- [ ] Kriteria selesai: help CLI jelas dan semua mode berjalan.

### T8.4 Uji transport
- [ ] Jalankan STDIO melalui MCP Inspector/client.
- [ ] Verifikasi kedua tool terdaftar.
- [ ] Jalankan HTTP lokal pada loopback.
- [ ] Verifikasi endpoint Streamable HTTP.
- [ ] Uji port sedang digunakan dan transport tidak valid.
- [ ] Kriteria selesai: STDIO dan HTTP integration test lulus.

---

## Fase 9 — Dokumentasi dan workflow pengguna

### T9.1 README Bahasa Indonesia
- [ ] Tulis tujuan, non-tujuan, arsitektur, dan alur data.
- [ ] Tulis persyaratan dan instalasi.
- [ ] Tulis cara menjalankan STDIO dan HTTP.
- [ ] Berikan contoh konfigurasi OpenCode.
- [ ] Berikan contoh konfigurasi Claude Desktop.
- [ ] Jelaskan Claude Web: workflow manual atau remote endpoint yang benar-benar dapat dijangkau dan didukung.
- [ ] Jelaskan input/output kedua tools.
- [ ] Jelaskan diagnostik, batasan, privasi, dan keamanan.
- [ ] Tambahkan kontribusi dan lisensi MIT.
- [ ] Kriteria selesai: instruksi diverifikasi pada environment bersih.

### T9.2 CLAUDE_WEB_SKILL.md
- [ ] Susun alur PubMed MCP → ekstraksi fakta → pemetaan desain → proposisi → sintesis Indonesia → self-audit.
- [ ] Instruksikan agent untuk tidak mengarang metadata.
- [ ] Bedakan abstrak dan full text.
- [ ] Instruksikan pembatasan klaim sesuai desain studi.
- [ ] Sertakan checklist bahasa dan sitasi.
- [ ] Tegaskan checklist manual bukan eksekusi server lokal.
- [ ] Gunakan framing positif dan bertanggung jawab.
- [ ] Kriteria selesai: workflow dapat dijalankan tanpa server lokal.

### T9.3 Audit konsistensi dokumentasi
- [ ] Pastikan nama tools sama di README, PRD, dan server.
- [ ] Pastikan perintah CLI sama dengan implementasi aktual.
- [ ] Pastikan contoh schema sesuai model.
- [ ] Pastikan tidak ada klaim performa tanpa benchmark.
- [ ] Pastikan tidak ada klaim verifikasi bibliografi tanpa koneksi.
- [ ] Kriteria selesai: dokumentasi tidak menjanjikan kemampuan yang belum ada.

---

## Fase 10 — Unit test dan adversarial test

Semua test di bawah harus menjadi bagian suite `pytest`. Gunakan fixture pendek dan terkontrol. Setiap aturan wajib memiliki minimal satu kasus positif (seharusnya terdeteksi) dan satu kasus negatif (seharusnya tidak terdeteksi). Untuk aturan kompleks, tambahkan kasus batas.

### T10.1 Model proposisi
- [ ] Terima semua field wajib yang valid.
- [ ] Tolak `urutan_paragraf` nol/negatif.
- [ ] Tolak `sumber_sitasi` kosong.
- [ ] Tolak enum yang tidak dikenal.
- [ ] Terima PMID/DOI dengan format dasar yang benar.
- [ ] Tolak ID dengan format jelas tidak valid.
- [ ] Terima desain `tidak_diketahui` tanpa memalsukan klasifikasi.
- [ ] Tolak klaim empiris tanpa fakta mentah.
- [ ] Terima proposisi konseptual dengan basis konseptual yang dijelaskan.
- [ ] Terima batas kondisi `belum_dilaporkan` sebagai status eksplisit.

### T10.2 Guardrail kausalitas
- [ ] Observasional + "menyebabkan secara langsung" → error.
- [ ] Observasional + "membuktikan secara mutlak" → error.
- [ ] Observasional + "berkorelasi dengan" → tidak error.
- [ ] Observasional + "berhubungan dengan" → tidak error.
- [ ] Observasional + klaim prediktif tanpa bukti prediksi → warning/error sesuai kebijakan.
- [ ] Cross-sectional + klaim sebab-akibat → error.
- [ ] RCT + klaim efek intervensi yang dibatasi → tidak otomatis error.
- [ ] RCT + generalisasi universal → warning.
- [ ] Tinjauan sistematis + klaim kausal tanpa appraisal → warning, bukan persetujuan otomatis.
- [ ] Kata "memastikan" dalam konteks nonkausal yang sah tidak diblokir secara global.
- [ ] Kalimat negasi seperti "studi ini tidak membuktikan kausalitas" tidak salah ditandai sebagai klaim kausal.

### T10.3 Rotasi retorika
- [ ] Dua paragraf bertetangga dengan pola sama → diterima.
- [ ] Tiga paragraf atau lebih dengan pola sama → warning.
- [ ] Pola berbeda → tidak ada warning repetisi.
- [ ] Urutan paragraf duplikat → error validasi koleksi.
- [ ] Urutan paragraf tidak berurutan → hasil sesuai kebijakan yang terdokumentasi.

### T10.4 Markdown preprocessing
- [ ] Heading tidak diaudit sebagai paragraf.
- [ ] Blockquote dikecualikan dari audit default.
- [ ] Bullet list tidak digabung sebagai prosa.
- [ ] Numbered list tidak digabung sebagai prosa.
- [ ] Fenced code tidak diaudit.
- [ ] Inline code dilindungi.
- [ ] Tabel tidak dihitung dalam ritme.
- [ ] Paragraf naratif setelah heading tetap ditemukan dengan nomor lokasi benar.

### T10.5 Sentence splitter APA 7 dan bilingual
- [ ] `Schoenfeld et al. (2021)` tidak terpotong setelah `al.`.
- [ ] `(Schoenfeld et al., 2021)` tetap utuh.
- [ ] `(Borg, 1998; Smith et al., 2020)` tetap utuh.
- [ ] `dkk.`, `dll.`, `dsb.` tidak memicu pemotongan.
- [ ] `hal.`, `pp.`, `Vol.`, `No.`, `Fig.`, `Tab.` dilindungi.
- [ ] `dr.`, `prof.`, `vs.` dilindungi.
- [ ] Inisial nama penulis tidak memecah kalimat.
- [ ] Angka desimal dan nilai statistik tidak memecah kalimat.
- [ ] DOI dan URL tidak memecah kalimat.
- [ ] Titik akhir kalimat setelah sitasi tetap memisahkan kalimat.
- [ ] Tanda kutip dan tanda kurung tetap seimbang pada output segmentasi.
- [ ] Teks Indonesia-Inggris campuran tidak kehilangan token.

### T10.6 Tokenisasi dan stemmer
- [ ] Awalan meN- pada contoh valid dinormalisasi sesuai aturan.
- [ ] Awalan peN- pada contoh valid dinormalisasi sesuai aturan.
- [ ] `ber-`, `ter-`, `di-` diuji pada kata yang benar.
- [ ] Sufiks `-kan`, `-an`, `-i` diuji pada contoh valid.
- [ ] Kata dasar <=5 huruf tidak di-stem agresif.
- [ ] Kata yang awalan hurufnya menyerupai imbuhan tetapi bukan imbuhan dipertahankan.
- [ ] `hypertrophy`, `exertion`, `interoception`, `adherence`, `VO2max` tetap utuh.
- [ ] `RPE`, `1RM`, `DOMS`, `MAIA-2` tetap utuh.
- [ ] DOI, URL, sitasi, angka, satuan, dan nama instrumen tetap utuh.
- [ ] Ketidakpastian stemming menghasilkan token asli, bukan pemaksaan bentuk dasar.

### T10.7 Aturan ritme
- [ ] Paragraf dengan dua kalimat → tidak dihitung.
- [ ] Tiga kalimat dengan panjang hampir sama → warning sesuai ambang.
- [ ] Paragraf dengan variasi wajar → tidak mendapat warning berlebihan.
- [ ] Variasi ekstrem akibat satu kalimat sangat panjang → warning.
- [ ] Paragraf pendek tidak salah ditandai.
- [ ] Kutipan, bullet, tabel, dan rumus tidak memengaruhi statistik.
- [ ] Saran tidak meminta variasi tanpa alasan semantik.

### T10.8 Calque dan translationese
- [ ] "Penting untuk dicatat bahwa" → warning.
- [ ] Pembuka "Di era ..." yang generik → warning.
- [ ] Penutup "Secara keseluruhan" yang repetitif → warning.
- [ ] "di mana" sebagai penghubung nonlokatif → warning.
- [ ] "di mana" untuk lokasi → tidak ditandai.
- [ ] "yang mana" sebagai penghubung nonbaku → warning.
- [ ] "yang mana" dalam konteks yang sah → tidak otomatis ditandai.
- [ ] "bukan hanya ... melainkan juga ..." → warning sesuai frekuensi/konteks.
- [ ] Kutipan langsung tidak diberi temuan seolah-olah suara penulis.
- [ ] Saran perbaikan tidak mengganti istilah teknis.

### T10.9 Conditional hedging
- [ ] "mungkin" tanpa kondisi dalam paragraf → warning.
- [ ] "cenderung" dengan kondisi pada kalimat yang sama → tidak warning.
- [ ] Hedging dengan kondisi substantif pada kalimat sebelumnya → tidak warning.
- [ ] `dalam hal ini` tidak dihitung sebagai kondisi.
- [ ] `pada dasarnya` tidak dihitung sebagai kondisi.
- [ ] `pada umumnya` tidak dihitung sebagai kondisi.
- [ ] `dalam konteks ini` tidak dihitung sebagai kondisi.
- [ ] Kata `pada` tanpa konteks substantif tidak otomatis lolos.
- [ ] Kondisi tidak diwariskan melintasi batas paragraf.
- [ ] Kalimat tanpa hedging tidak dipaksa menambah hedging.

### T10.10 Transisi dan lexical bridge
- [ ] Lebih dari satu transisi formal dalam paragraf → warning.
- [ ] Satu transisi dengan token konten relevan dari kalimat sebelumnya → lolos.
- [ ] Transisi tanpa jembatan leksikal → warning.
- [ ] Stopwords saja tidak dihitung sebagai jembatan.
- [ ] Token teknis yang sama dapat menjadi petunjuk jembatan.
- [ ] Sinonim/rujukan anaforis tidak dipastikan salah; gunakan keyakinan rendah atau warning.
- [ ] Hubungan sebab-akibat tidak otomatis disimpulkan hanya dari frasa "oleh karena itu".

### T10.11 Em-dash
- [ ] Nol em-dash → lolos.
- [ ] Satu em-dash → lolos.
- [ ] Dua em-dash pada paragraf naratif → warning.
- [ ] Em-dash dalam kutipan yang dikecualikan tidak dihitung.
- [ ] Tanda hubung biasa bukan em-dash.

### T10.12 N-gram overlap
- [ ] Fakta mentah dan draft dengan frasa nonumum identik → warning review.
- [ ] Fakta mentah berupa istilah teknis umum → tidak ada tuduhan.
- [ ] Angka/satuan yang sama → tidak cukup untuk warning.
- [ ] Nama instrumen dan nama variabel → dikecualikan.
- [ ] Fakta mentah kosong → fitur dilewati dengan catatan.
- [ ] Fitur nonaktif → tidak ada temuan overlap.
- [ ] Hasil tidak pernah menyatakan plagiarisme atau kepastian penyalinan.
- [ ] Fakta mentah berupa abstrak utuh → warning kualitas input.

### T10.13 Diagnostik
- [ ] `total_temuan` sama dengan jumlah item.
- [ ] `lolos_audit` false jika terdapat error.
- [ ] Warning saja menghasilkan `perlu_tinjauan`.
- [ ] Info saja tidak menggagalkan audit.
- [ ] Lokasi paragraf/kalimat tepat.
- [ ] `panjang_per_kalimat` tersedia untuk temuan ritme.
- [ ] `kata_kunci_kalimat_sebelumnya` tersedia untuk transisi.
- [ ] Saran spesifik dan tidak kosong.
- [ ] Kutipan lokal tidak melebihi batas.
- [ ] Output dapat diserialisasi.

### T10.14 Path dan konfigurasi
- [ ] Load rules dari cwd root repo.
- [ ] Load rules dari cwd direktori lain.
- [ ] Load rules dari instalasi editable.
- [ ] Load rules dari wheel terinstal.
- [ ] Missing YAML menghasilkan error jelas.
- [ ] YAML malformed menghasilkan error jelas.
- [ ] Regex invalid menghasilkan error jelas.
- [ ] Nilai ambang di luar rentang ditolak.
- [ ] Cache tidak membuat perubahan konfigurasi test bocor antar-test.

### T10.15 MCP dan CLI
- [ ] Kedua tool terdaftar pada STDIO.
- [ ] Tool validasi menerima input valid.
- [ ] Tool validasi menolak input malformed.
- [ ] Tool audit mengembalikan diagnostik.
- [ ] Tool audit tidak memerlukan internet.
- [ ] Default transport adalah STDIO.
- [ ] HTTP berjalan pada loopback dan port yang ditentukan.
- [ ] Port konflik menghasilkan pesan aman.
- [ ] Transport tidak valid menghasilkan pesan CLI yang jelas.
- [ ] Log tidak mencemari stdout STDIO.
- [ ] Uji request terlalu besar dan penolakan batas input.
- [ ] Pastikan tidak ada stack trace sensitif dalam respons normal.

---

## Fase 11 — Adversarial review dan kalibrasi

### T11.1 Uji false positive
- [ ] Siapkan paragraf akademik Indonesia yang baik dengan dua pola retorika berulang secara wajar.
- [ ] Siapkan paragraf dengan sitasi APA 7 padat.
- [ ] Siapkan paragraf Ilmu Keolahragaan yang kaya istilah teknis.
- [ ] Siapkan paragraf dengan banyak angka, satuan, rumus, dan singkatan.
- [ ] Siapkan kutipan dan nama instrumen.
- [ ] Tinjau setiap temuan bersama reviewer manusia.
- [ ] Kriteria selesai: false positive kritis diperbaiki atau aturan diturunkan menjadi info/disabled-by-default.

### T11.2 Uji false negative
- [ ] Siapkan contoh klaim kausal dari studi cross-sectional.
- [ ] Siapkan contoh generalisasi dari sampel sempit.
- [ ] Siapkan contoh hedging tanpa batas kondisi.
- [ ] Siapkan transisi formal berulang tanpa hubungan logis.
- [ ] Siapkan contoh calque yang jelas.
- [ ] Siapkan overlap frasa nonumum terhadap fakta mentah.
- [ ] Kriteria selesai: pola yang jelas terdeteksi tanpa memperbesar false positive secara tidak proporsional.

### T11.3 Kalibrasi ambang
- [ ] Kumpulkan fixture yang ditinjau manusia.
- [ ] Pisahkan contoh positif dan negatif.
- [ ] Catat alasan pemilihan ambang.
- [ ] Ubah ambang hanya dengan test yang relevan.
- [ ] Kriteria selesai: setiap ambang punya dasar empiris internal dan tidak dipilih hanya agar semua paragraf mendapat variasi.

### T11.4 Review klaim metodologis
- [ ] Pastikan tidak ada label desain yang otomatis menyatakan kualitas tinggi.
- [ ] Pastikan studi observasional tidak ditafsirkan kausal.
- [ ] Pastikan abstrak tidak dianggap full text.
- [ ] Pastikan sintesis lintas studi mempertahankan perbedaan populasi/protokol/outcome.
- [ ] Kriteria selesai: reviewer dapat menelusuri setiap klaim ke proposisi dan sumber.

---

## Fase 12 — Benchmark, release, dan publikasi

### T12.1 Benchmark
- [ ] Benchmark 250 kata.
- [ ] Benchmark 1.000 kata.
- [ ] Benchmark 5.000 kata.
- [ ] Benchmark 10.000 kata.
- [ ] Catat p50 dan p95.
- [ ] Pisahkan cold-start dan audit warm.
- [ ] Catat perangkat, Python, versi dependency, dan versi rules.
- [ ] Kriteria selesai: klaim performa di README sesuai hasil benchmark.

### T12.2 Pemeriksaan keamanan dan privasi
- [ ] Pastikan audit tidak melakukan network call.
- [ ] Pastikan tidak ada telemetry.
- [ ] Pastikan log tidak menyimpan teks penuh.
- [ ] Pastikan HTTP default loopback.
- [ ] Pastikan dokumentasi remote menjelaskan TLS/auth/access control.
- [ ] Pastikan batas ukuran input berfungsi.
- [ ] Kriteria selesai: checklist keamanan ditandatangani reviewer.

### T12.3 Pemeriksaan rilis
- [ ] Jalankan seluruh `pytest`.
- [ ] Jalankan lint/type check jika ditambahkan dan disetujui sebagai dev dependency.
- [ ] Jalankan smoke test STDIO.
- [ ] Jalankan smoke test HTTP.
- [ ] Bangun wheel dan sdist.
- [ ] Instal package dari artefak build pada environment bersih.
- [ ] Periksa README, PRD, TASKS, skill, LICENSE, dan metadata package.
- [ ] Kriteria selesai: semua test lulus 100%, artefak terpasang, dokumentasi akurat.

### T12.4 Publikasi GitHub
- [ ] Pastikan nama repo `nalar-tulis-mcp`.
- [ ] Pastikan lisensi MIT.
- [ ] Tambahkan deskripsi dan topik yang relevan.
- [ ] Tambahkan issue template hanya jika disetujui pada tahap implementasi.
- [ ] Buat tag versi awal setelah semua acceptance criteria terpenuhi.
- [ ] Kriteria selesai: repositori publik dapat diinstal dan dijalankan mengikuti README.

---

## Urutan eksekusi yang disarankan

1. Fase 0 — kunci keputusan.
2. Fase 1 — bootstrap dan packaging.
3. Fase 2 — YAML rules.
4. Fase 3 — schema dan guardrail evidence.
5. Fase 4 — Markdown dan sentence splitter.
6. Fase 5 — tokenizer/stemmer.
7. Fase 6 — enam aturan audit.
8. Fase 7 — diagnostik.
9. Fase 8 — MCP/CLI.
10. Fase 10 — unit dan integration test berjalan terus sejak fase awal; jangan menunggu akhir.
11. Fase 9 — dokumentasi diselaraskan dengan perilaku aktual.
12. Fase 11 — adversarial review dan kalibrasi.
13. Fase 12 — benchmark dan rilis.

**Catatan:** meskipun Fase 10 ditempatkan setelah implementasi inti agar daftar mudah dibaca, coding agent wajib menulis dan menjalankan test bersamaan dengan setiap task implementasi. Jangan menumpuk semua pengujian di akhir.
