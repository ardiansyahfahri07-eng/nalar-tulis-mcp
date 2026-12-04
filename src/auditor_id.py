"""Audit heuristik lokal Bahasa Indonesia; temuan editorial, bukan putusan integritas."""

from copy import deepcopy
from dataclasses import dataclass
from pathlib import Path
import re
from statistics import pstdev
from time import perf_counter

from rules import load_rules as _load_rules
from src.schema_proposisi import HasilDiagnostik, Keyakinan, StatusAudit, Temuan, Tingkat

RULES_PATH = Path(__file__).resolve().parent.parent / "rules" / "retorika_id.yaml"
_WORD = re.compile(r"(?iu)(?<!\w)(?:[A-Za-zÀ-ÿ0-9]+(?:-[A-Za-z0-9]+)?)(?!\w)")
_FENCE = re.compile(r"^\s*(`{3,}|~{3,})")
_LIST = re.compile(r"^\s*(?:[-+*]\s+|\d+[.)]\s+)")
_INLINE = re.compile(r"`+[^`\n]*`+|\$[^$\n]+\$")


def muat_aturan(path: str | Path | None = None) -> dict:
    """Default di-cache; override selalu segar untuk isolasi fixture test."""
    return deepcopy(_load_rules(RULES_PATH)) if path is None else _load_rules.__wrapped__(path)


@dataclass(frozen=True)
class Paragraf:
    nomor: int
    teks: str
    baris: int
    offset: int


@dataclass(frozen=True)
class Token:
    token_asli: str
    token_normalisasi: str
    token_terlindungi: bool


def paragraf_naratif(markdown: str) -> list[Paragraf]:
    """Kembalikan paragraf naratif dengan offset ke sumber asli."""
    result, lines, start_line, start_offset = [], [], 0, 0
    fenced = False
    marker = ""
    offset = 0

    def flush():
        nonlocal lines
        if lines:
            result.append(Paragraf(len(result) + 1, " ".join(lines), start_line, start_offset))
            lines = []

    for number, raw in enumerate(markdown.splitlines(keepends=True), 1):
        line = raw.rstrip("\r\n")
        fence = _FENCE.match(line)
        if fence:
            flush()
            current = fence.group(1)
            if not fenced:
                marker, fenced = current, True
            elif current[0] == marker[0] and len(current) >= len(marker):
                fenced = False
            offset += len(raw)
            continue
        excluded = (fenced or not line.strip() or re.match(r"^\s*(?:#{1,6}\s|>|\|)", line)
                    or _LIST.match(line) or re.match(r"^\s*[-:| ]{3,}\|", line)
                    or line.count("|") >= 2 or re.match(r"^\s*(?:\$\$|\\\[)", line))
        if excluded:
            flush()
        else:
            if not lines:
                start_line, start_offset = number, offset + len(line) - len(line.lstrip())
            clean = _INLINE.sub(" ", line).strip()
            if clean:
                lines.append(clean)
        offset += len(raw)
    flush()
    return result


def pisah_kalimat(teks: str, aturan: dict | None = None) -> list[str]:
    """Masking panjang tetap; titik DOI, URL, sitasi, inisial, dan singkatan aman."""
    aturan = aturan or muat_aturan()
    mask = list(teks)

    def protect(a: int, b: int):
        for i in range(a, b):
            if mask[i] == ".":
                mask[i] = "\ue000"

    for name, pattern in aturan["pola_perlindungan"].items():
        for match in re.finditer(pattern, teks, re.I if name != "inisial" else 0):
            protect(*match.span())
    for abbr in aturan["singkatan_akademik"]:
        for match in re.finditer(r"(?<!\w)" + re.escape(abbr) + r"(?=\W|$)", teks, re.I):
            protect(*match.span())
    # Titik URL/DOI yang terseret hingga akhir kalimat harus tetap menjadi batas.
    for i, char in enumerate(teks):
        if char == "." and (i + 1 == len(teks) or teks[i + 1].isspace()):
            if not re.search(r"\b[A-Z]\.$", teks[:i + 1]) and not any(teks[max(0, i-len(a)+1):i+1].lower() == a.lower() for a in aturan["singkatan_akademik"]):
                mask[i] = "."
    boundaries = [m.end() for m in re.finditer(r"[.!?]+(?:[\"”')\]]+)?(?=\s+|$)", "".join(mask))]
    output, start = [], 0
    for end in boundaries:
        if teks[start:end].strip():
            output.append(teks[start:end].strip())
        start = end
    if teks[start:].strip():
        output.append(teks[start:].strip())
    return output


def tokenisasi(teks: str, aturan: dict | None = None) -> list[Token]:
    aturan = aturan or muat_aturan()
    protected = {x.lower() for x in aturan["istilah_teknis"] + aturan["pengecualian_stemming"]}
    # Tidak mengubah token sumber; stemming hanya ketika pasangan basis eksplisit/konservatif.
    bases = {"mengukur": "ukur", "pengukuran": "ukur", "berlatih": "latih", "terukur": "ukur", "diukur": "ukur", "melakukan": "laku", "peningkatan": "tingkat", "meningkatkan": "tingkat"}
    tokens = []
    for m in _WORD.finditer(teks):
        original = m.group()
        safe = original.lower() in protected or any(c.isdigit() for c in original) or original.isupper() or len(original) <= 5
        tokens.append(Token(original, original if safe else bases.get(original.lower(), original.lower()), safe))
    return tokens


def _finding(p: Paragraf, kode: str, alasan: str, saran: str, snippet: str, aturan: dict,
             kalimat: int | None = None, lengths: list[int] | None = None,
             previous: list[str] | None = None, tingkat: Tingkat = Tingkat.warning,
             confidence: Keyakinan = Keyakinan.rendah) -> Temuan:
    limit = min(160, int(aturan["ambang"]["maksimal_kutipan_lokal"]))
    return Temuan(paragraf=p.nomor, kalimat=kalimat, kode=kode, tingkat=tingkat,
                  kutipan_lokal=snippet[:limit], panjang_per_kalimat=lengths,
                  kata_kunci_kalimat_sebelumnya=previous or [], alasan=alasan,
                  saran_perbaikan=saran, keyakinan=confidence)


def _content(sentence: str, rules: dict) -> set[str]:
    stop = set(rules["stopwords"])
    return {t.token_normalisasi.lower() for t in tokenisasi(sentence, rules) if t.token_normalisasi.lower() not in stop}


def _condition(sentence: str, rules: dict) -> bool:
    cleaned = sentence.lower()
    for phrase in rules["kondisi_kosong"]:
        cleaned = cleaned.replace(phrase, " ")
    return any(re.search(pattern, cleaned, re.I) for pattern in rules["pola_kondisi_substantif"])


def _ngrams(text: str, rules: dict) -> set[tuple[str, ...]]:
    clean = text.lower()
    for phrase in rules["frasa_teknis_umum"]:
        clean = clean.replace(phrase.lower(), " ")
    stop = set(rules["stopwords"]) | {x.lower() for x in rules["istilah_teknis"]}
    words = [t.token_normalisasi.lower() for t in tokenisasi(clean, rules)
             if t.token_normalisasi.lower() not in stop and not any(c.isdigit() for c in t.token_asli)]
    return set(zip(words, words[1:], words[2:]))


def audit_draf_indonesia(draf_markdown: str, fakta_mentah_terpisah: list[str] | None = None,
                         aktifkan_overlap: bool = False, path_aturan: str | Path | None = None) -> HasilDiagnostik:
    """Audit lokal, non-destruktif. Input terlalu besar ditolak sebelum regex mahal."""
    started = perf_counter()
    rules = muat_aturan(path_aturan)
    limits = rules["ambang"]
    if not isinstance(draf_markdown, str) or not draf_markdown.strip():
        raise ValueError("Draf harus teks nonkosong")
    if len(draf_markdown) > limits["maksimal_kata_draf"] * 30 or len(_WORD.findall(draf_markdown)) > limits["maksimal_kata_draf"]:
        raise ValueError("Draf melampaui batas kata/karakter")
    if fakta_mentah_terpisah is not None and (not isinstance(fakta_mentah_terpisah, list)
            or len(fakta_mentah_terpisah) > limits["maksimal_proposisi"]
            or any(not isinstance(x, str) or len(x) > limits["maksimal_karakter_fakta"] for x in fakta_mentah_terpisah)):
        raise ValueError("Fakta mentah melampaui batas atau tidak valid")
    findings = []
    for p in paragraf_naratif(draf_markdown):
        sentences = pisah_kalimat(p.teks, rules)
        lengths = [len(tokenisasi(s, rules)) for s in sentences]
        if len(sentences) >= limits["minimal_kalimat_ritme"] and sum(lengths) >= limits["paragraf_pendek_kata"]:
            deviation = pstdev(lengths)
            if deviation <= limits["ritme_simpangan_rendah"] or (deviation >= limits["ritme_simpangan_tinggi"] and max(lengths) - min(lengths) >= limits["ritme_rentang_tinggi"]):
                code = "RHYTHM_LOW_VARIATION" if deviation <= limits["ritme_simpangan_rendah"] else "RHYTHM_EXCESSIVE_VARIATION"
                findings.append(_finding(p, code, "Panjang kalimat berulang atau terlalu timpang; ini hanya indikator.", "Tinjau pembagian ide dan hubungan antarkalimat, bukan variasi demi variasi.", p.teks, rules, lengths=lengths))
        if p.teks.count("—") > limits["em_dash_per_paragraf"]:
            findings.append(_finding(p, "EM_DASH_OVERUSE", "Em-dash melebihi ambang paragraf.", "Tinjau tanda baca alternatif jika hubungan ide lebih jelas.", p.teks, rules))
        transition_count = 0
        for i, sentence in enumerate(sentences):
            for pattern in rules["pola_calque"]:
                match = re.search(pattern["regex"], sentence, re.I)
                if not match:
                    continue
                if pattern.get("pengecualian") == "lokatif" and ("?" in sentence or any(re.search(r"\b" + re.escape(w) + r"\b", sentence[:match.start()], re.I) for w in rules["pengecualian_lokatif"])):
                    continue
                if pattern.get("pengecualian") == "pertanyaan" and "?" in sentence:
                    continue
                findings.append(_finding(p, pattern["kode"], "Konstruksi formulaik atau penghubung nonlokatif perlu ditinjau.", "Perjelas relasi antargagasan tanpa mengganti istilah teknis.", match.group(), rules, kalimat=i + 1))
            if re.search(r"\b(?:" + "|".join(map(re.escape, rules["hedging"])) + r")\b", sentence, re.I) and not (_condition(sentence, rules) or (i and _condition(sentences[i-1], rules))):
                findings.append(_finding(p, "HEDGE_WITHOUT_CONDITION", "Hedging tidak memiliki batas substantif pada kalimat ini/sebelumnya.", "Sebutkan populasi, protokol, atau kondisi penerapan; hapus hedging bila tidak bermakna.", sentence, rules, kalimat=i + 1))
            transition = next((t for t in rules["transisi_formal"] if re.match(r"^" + re.escape(t) + r"\b", sentence, re.I)), None)
            if transition:
                transition_count += 1
                if i:
                    previous = sorted(_content(sentences[i-1], rules))
                    if not set(previous) & _content(sentence[len(transition):], rules):
                        findings.append(_finding(p, "TRANSITION_NO_LEXICAL_BRIDGE", "Hubungan leksikal dengan kalimat sebelumnya belum tampak; sinonim mungkin valid.", "Perjelas hubungan tambahan, kontras, sebab-akibat, atau simpulan.", sentence, rules, kalimat=i + 1, previous=previous))
        if transition_count > limits["transisi_formal_per_paragraf"]:
            findings.append(_finding(p, "FORMAL_TRANSITION_OVERUSE", "Transisi formal melebihi ambang paragraf.", "Pertahankan hanya transisi yang memperjelas hubungan ide.", p.teks, rules))
        if aktifkan_overlap and fakta_mentah_terpisah:
            draft_grams = _ngrams(p.teks, rules)
            for fact in fakta_mentah_terpisah:
                fact_grams = _ngrams(fact, rules)
                if len(fact_grams) >= 2 and len(draft_grams & fact_grams) / len(fact_grams) >= limits["overlap_tiga_gram"]:
                    findings.append(_finding(p, "PATCHWRITING_OVERLAP_REVIEW", "Frasa nonumum mirip catatan fakta; bukan bukti pelanggaran.", "Tinjau sumber asli dan parafrase berbasis pemahaman; pertahankan angka serta sitasi.", p.teks, rules))
                    break
    status = StatusAudit.gagal if any(f.tingkat == Tingkat.error for f in findings) else StatusAudit.perlu_tinjauan if findings else StatusAudit.lolos
    return HasilDiagnostik(lolos_audit=status != StatusAudit.gagal, status_audit=status,
                           total_temuan=len(findings), temuan=findings, versi_aturan=rules["versi_aturan"],
                           durasi_ms=(perf_counter() - started) * 1000,
                           catatan_batasan="Audit editorial heuristik lokal; bukan appraisal, deteksi plagiarisme, atau verifikasi sitasi.")
