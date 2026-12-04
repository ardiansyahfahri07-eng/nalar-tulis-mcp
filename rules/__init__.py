"""Konfigurasi audit lokal; tidak mengeksekusi isi YAML."""

from functools import lru_cache
from pathlib import Path
import re

import yaml

DEFAULT_PATH = Path(__file__).resolve().parent / "retorika_id.yaml"
LIST_KEYS = ("stopwords", "hedging", "penanda_kondisi", "kondisi_kosong", "transisi_formal", "pengecualian_lokatif", "kata_kausal", "kata_perubahan", "kata_asosiasi", "kata_prediktif", "klaim_universal", "singkatan_akademik", "istilah_teknis", "pengecualian_stemming", "frasa_teknis_umum", "pola_kondisi_substantif")
BOUNDS = {"minimal_kalimat_ritme": (3, 20), "paragraf_pendek_kata": (1, 1000), "paragraf_panjang_kata": (2, 10000), "ritme_simpangan_rendah": (0, 100), "ritme_simpangan_tinggi": (0, 200), "ritme_rentang_tinggi": (1, 1000), "transisi_formal_per_paragraf": (0, 20), "em_dash_per_paragraf": (0, 20), "maksimal_kata_draf": (1, 1000000), "maksimal_proposisi": (1, 10000), "maksimal_karakter_fakta": (1, 100000), "overlap_tiga_gram": (0, 1), "maksimal_kutipan_lokal": (1, 1000)}


@lru_cache(maxsize=16)
def load_rules(path: str | Path | None = None) -> dict:
    """Baca dan validasi rules. Cache dapat dibersihkan via load_rules.cache_clear()."""
    source = Path(path) if path is not None else DEFAULT_PATH
    try:
        data = yaml.safe_load(source.read_text(encoding="utf-8"))
    except (OSError, yaml.YAMLError) as exc:
        raise ValueError(f"Gagal memuat rules {source}: {exc}") from exc
    if not isinstance(data, dict) or not isinstance(data.get("versi_aturan"), str):
        raise ValueError("Rules harus memiliki versi_aturan berupa string")
    for key in LIST_KEYS:
        if not isinstance(data.get(key), list) or not all(isinstance(x, str) and x.strip() for x in data[key]):
            raise ValueError(f"Rules {key} harus berupa daftar string nonkosong")
    patterns = data.get("pola_calque")
    if not isinstance(patterns, list) or not all(isinstance(p, dict) and isinstance(p.get("kode"), str) and isinstance(p.get("regex"), str) for p in patterns):
        raise ValueError("Rules pola_calque tidak valid")
    protection = data.get("pola_perlindungan")
    if not isinstance(protection, dict) or set(protection) != {"doi", "url", "desimal", "inisial", "sitasi_parentetik", "sitasi_naratif"}:
        raise ValueError("Rules pola_perlindungan tidak lengkap")
    try:
        for pattern in data["pola_kondisi_substantif"] + [p["regex"] for p in patterns] + list(protection.values()):
            re.compile(pattern)
    except (re.error, TypeError) as exc:
        raise ValueError(f"Regex rules tidak valid: {exc}") from exc
    thresholds = data.get("ambang")
    if not isinstance(thresholds, dict):
        raise ValueError("Rules ambang tidak ada")
    for key, (minimum, maximum) in BOUNDS.items():
        value = thresholds.get(key)
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not minimum <= value <= maximum:
            raise ValueError(f"Ambang {key} harus dalam rentang {minimum}–{maximum}")
    if thresholds["paragraf_pendek_kata"] >= thresholds["paragraf_panjang_kata"] or thresholds["ritme_simpangan_rendah"] >= thresholds["ritme_simpangan_tinggi"]:
        raise ValueError("Urutan ambang paragraf/ritme tidak valid")
    return data
