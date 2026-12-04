"""Validasi proposisi; tidak memverifikasi sumber atau mutu metodologi."""

from enum import Enum
import re

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator


class PolaRetorika(str, Enum):
    deduktif_klaim = "deduktif_klaim"
    induktif_observasi = "induktif_observasi"
    kontras_batasan = "kontras_batasan"


class DesainStudi(str, Enum):
    eksperimental_rct = "eksperimental_rct"
    eksperimental_non_rct = "eksperimental_non_rct"
    observasional_korelasional = "observasional_korelasional"
    observasional_cross_sectional = "observasional_cross_sectional"
    observasional_kohort = "observasional_kohort"
    observasional_kasus_kontrol = "observasional_kasus_kontrol"
    tinjauan_sistematis = "tinjauan_sistematis"
    meta_analisis = "meta_analisis"
    konseptual = "konseptual"
    kualitatif = "kualitatif"
    metodologis = "metodologis"
    tidak_diketahui = "tidak_diketahui"


class Tingkat(str, Enum):
    error = "error"
    warning = "warning"
    info = "info"


class StatusAudit(str, Enum):
    lolos = "lolos"
    perlu_tinjauan = "perlu_tinjauan"
    gagal = "gagal"


class Keyakinan(str, Enum):
    tinggi = "tinggi"
    sedang = "sedang"
    rendah = "rendah"


class Temuan(BaseModel):
    model_config = ConfigDict(extra="forbid")
    paragraf: int = Field(ge=1)
    kalimat: int | None = Field(default=None, ge=1)
    kode: str
    tingkat: Tingkat
    kutipan_lokal: str = Field(max_length=160)
    panjang_per_kalimat: list[int] | None = None
    kata_kunci_kalimat_sebelumnya: list[str] = Field(default_factory=list)
    saran_perbaikan: str
    alasan: str
    keyakinan: Keyakinan


class HasilDiagnostik(BaseModel):
    model_config = ConfigDict(extra="forbid")
    lolos_audit: bool
    status_audit: StatusAudit
    total_temuan: int
    temuan: list[Temuan]
    versi_aturan: str
    durasi_ms: float = Field(ge=0)
    catatan_batasan: str

    @model_validator(mode="after")
    def konsisten(self):
        status = StatusAudit.gagal if any(t.tingkat == Tingkat.error for t in self.temuan) else StatusAudit.perlu_tinjauan if any(t.tingkat == Tingkat.warning for t in self.temuan) else StatusAudit.lolos
        if self.total_temuan != len(self.temuan) or self.status_audit != status or self.lolos_audit != (status != StatusAudit.gagal):
            raise ValueError("Jumlah atau status temuan tidak konsisten")
        return self


class UnitProposisi(BaseModel):
    model_config = ConfigDict(extra="forbid")
    urutan_paragraf: int = Field(strict=True, gt=0)
    pola_retorika: PolaRetorika
    sumber_sitasi: str
    id_referensi: str | None
    desain_studi: DesainStudi
    fakta_mentah_terpisah: list[str]
    klaim_utama: str
    mekanisme: str | None
    jangkar_empiris: str | list[str]
    batas_kondisi: str | list[str]
    jenis_id_referensi: str | None = None
    jenis_sumber: str | None = None
    populasi: str | None = None
    intervensi_atau_paparan: str | None = None
    pembanding: str | None = None
    outcome: str | None = None
    arah_temuan: str | None = None
    ukuran_sampel: int | None = Field(default=None, gt=0)
    ukuran_efek: str | None = None
    interval_kepercayaan: str | None = None
    nilai_p: str | None = None
    lama_pengamatan: str | None = None
    catatan_keterbatasan: str | None = None
    tingkat_kepastian_penulis: str | None = None

    @field_validator("sumber_sitasi", "klaim_utama")
    @classmethod
    def bukan_kosong(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Tidak boleh kosong")
        return value

    @field_validator("fakta_mentah_terpisah")
    @classmethod
    def fakta_bersih(cls, value: list[str]) -> list[str]:
        if any(not x.strip() for x in value):
            raise ValueError("Fakta mentah tidak boleh kosong/whitespace")
        return value

    @field_validator("jangkar_empiris", "batas_kondisi")
    @classmethod
    def isi_bersih(cls, value: str | list[str]) -> str | list[str]:
        if not value or (isinstance(value, str) and not value.strip()) or (isinstance(value, list) and any(not isinstance(x, str) or not x.strip() for x in value)):
            raise ValueError("Harus berisi teks atau 'belum_dilaporkan'")
        return value

    @field_validator("id_referensi")
    @classmethod
    def format_id(cls, value: str | None) -> str | None:
        if value is not None and not (re.fullmatch(r"\d{1,9}", value) or re.fullmatch(r"10\.\d{4,9}/\S+", value, re.I)):
            raise ValueError("ID harus PMID numerik atau DOI (format dasar saja)")
        return value

    @model_validator(mode="after")
    def fakta_untuk_empiris(self):
        if self.desain_studi != DesainStudi.konseptual and not self.fakta_mentah_terpisah:
            raise ValueError("Klaim empiris membutuhkan fakta mentah")
        if self.desain_studi == DesainStudi.konseptual and not self.fakta_mentah_terpisah and self.jangkar_empiris == "belum_dilaporkan":
            raise ValueError("Proposisi konseptual membutuhkan dasar konseptual")
        return self


_OBSERVASIONAL = {d for d in DesainStudi if d.value.startswith("observasional_")}
_CAUSAL = re.compile(r"\b(menyebabkan(?: secara langsung)?|mengakibatkan|menentukan|memicu|membuktikan secara mutlak)\b", re.I)
_UNIVERSAL = re.compile(r"\b(selalu|pasti|semua|membuktikan secara mutlak)\b", re.I)
_NEGASI = re.compile(r"\b(?:tidak|belum|bukan|tak)\s+(?:dapat\s+)?(?:membuktikan|menyebabkan|mengakibatkan|menentukan|memicu)\b", re.I)
_HIPOTESIS = re.compile(r"\b(?:diduga|hipotesis|mungkin|berpotensi)\b", re.I)


def _temuan(unit: UnitProposisi, kode: str, tingkat: Tingkat, alasan: str, saran: str, pemicu: str = "", keyakinan: Keyakinan = Keyakinan.sedang) -> Temuan:
    return Temuan(paragraf=unit.urutan_paragraf, kode=kode, tingkat=tingkat, kutipan_lokal=(pemicu or unit.klaim_utama)[:160], alasan=alasan, saran_perbaikan=saran, keyakinan=keyakinan)


def periksa_klaim(unit: UnitProposisi) -> list[Temuan]:
    """Heuristik konservatif; bukan penilaian metodologis atau verifikasi hasil."""
    teks = _NEGASI.sub("", unit.klaim_utama)
    hasil = []
    causal = _CAUSAL.search(teks)
    if causal and not _HIPOTESIS.search(teks):
        if unit.desain_studi in _OBSERVASIONAL:
            alasan = f"Pemicu '{causal.group()}' mengatribusikan sebab-akibat pada desain {unit.desain_studi.value}."
            if unit.desain_studi == DesainStudi.observasional_cross_sectional:
                alasan += " Urutan temporal umumnya tidak dapat dipastikan."
            hasil.append(_temuan(unit, "CLAIM_CAUSAL_OBSERVATIONAL", Tingkat.error, alasan, "Nyatakan asosiasi sesuai hasil; jangan atribusikan sebab-akibat.", causal.group(), Keyakinan.tinggi))
        elif unit.desain_studi in {DesainStudi.tinjauan_sistematis, DesainStudi.meta_analisis, DesainStudi.tidak_diketahui}:
            hasil.append(_temuan(unit, "CLAIM_STRENGTH_UNSUPPORTED", Tingkat.warning, f"Pemicu '{causal.group()}' memerlukan appraisal studi primer pada desain {unit.desain_studi.value}.", "Batasi klaim sesuai desain dan kualitas studi primer.", causal.group()))
    if _UNIVERSAL.search(teks) and not any(t.kode == "CLAIM_CAUSAL_OBSERVATIONAL" for t in hasil):
        hasil.append(_temuan(unit, "CLAIM_STRENGTH_UNSUPPORTED", Tingkat.warning, f"Generalisasi universal perlu bukti pada desain {unit.desain_studi.value}.", "Batasi cakupan populasi dan protokol.", _UNIVERSAL.search(teks).group()))
    if re.search(r"\bmemprediksi\b", teks, re.I) and not re.search(r"\b(?:prediksi|model prediktif|regresi prediktif)\b", " ".join(unit.fakta_mentah_terpisah), re.I):
        hasil.append(_temuan(unit, "CLAIM_STRENGTH_UNSUPPORTED", Tingkat.warning, "Klaim prediktif belum didukung fakta analisis prediksi.", "Cantumkan hasil analisis prediktif atau gunakan bahasa asosiasi.", "memprediksi"))
    if re.search(r"\bmeningkatkan\b", teks, re.I) and unit.desain_studi in _OBSERVASIONAL and not unit.intervensi_atau_paparan:
        hasil.append(_temuan(unit, "CLAIM_STRENGTH_UNSUPPORTED", Tingkat.warning, "Kenaikan tanpa intervensi/paparan terlapor tidak memastikan efek.", "Sebutkan perubahan teramati dan batas desain.", "meningkatkan"))
    return hasil


class KoleksiProposisi(BaseModel):
    model_config = ConfigDict(extra="forbid")
    proposisi: list[UnitProposisi] = Field(min_length=1)

    @model_validator(mode="after")
    def urutan_unik(self):
        nomor = [p.urutan_paragraf for p in self.proposisi]
        if nomor != list(range(1, len(nomor) + 1)):
            raise ValueError("Urutan paragraf harus unik dan berurutan mulai dari 1")
        return self

    def diagnostik(self, versi_aturan: str = "0.1.0") -> HasilDiagnostik:
        temuan = [t for p in self.proposisi for t in periksa_klaim(p)]
        for i in range(2, len(self.proposisi)):
            a, b, c = self.proposisi[i-2:i+1]
            if a.pola_retorika == b.pola_retorika == c.pola_retorika and (i == 2 or self.proposisi[i-3].pola_retorika != c.pola_retorika):
                temuan.append(_temuan(c, "RHETORIC_PATTERN_REPETITION", Tingkat.warning, "Pola retorika sama pada sedikitnya tiga paragraf berturut-turut.", "Tinjau apakah susunan argumen tetap jelas; variasi tidak wajib.", c.pola_retorika.value, Keyakinan.rendah))
        sitasi_ids: dict[str, str] = {}
        for p in self.proposisi:
            if p.id_referensi and p.sumber_sitasi in sitasi_ids and sitasi_ids[p.sumber_sitasi] != p.id_referensi:
                temuan.append(_temuan(p, "PROP_CITATION_UNLINKED", Tingkat.warning, "Sitasi sama terhubung ke ID berbeda; mungkin sumber berbeda atau metadata salah.", "Periksa kecocokan sitasi dan ID terhadap sumber asli.", p.sumber_sitasi, Keyakinan.rendah))
            if p.id_referensi:
                sitasi_ids.setdefault(p.sumber_sitasi, p.id_referensi)
            if p.desain_studi == DesainStudi.tidak_diketahui:
                temuan.append(_temuan(p, "STUDY_DESIGN_UNKNOWN", Tingkat.info, "Desain belum diketahui; jangan asumsikan eksperimen.", "Periksa sumber asli untuk menentukan desain.", keyakinan=Keyakinan.tinggi))
        status = StatusAudit.gagal if any(t.tingkat == Tingkat.error for t in temuan) else StatusAudit.perlu_tinjauan if any(t.tingkat == Tingkat.warning for t in temuan) else StatusAudit.lolos
        return HasilDiagnostik(lolos_audit=status != StatusAudit.gagal, status_audit=status, total_temuan=len(temuan), temuan=temuan, versi_aturan=versi_aturan, durasi_ms=0, catatan_batasan="ID dan mutu metodologi belum diverifikasi; diagnostik bukan appraisal.")
