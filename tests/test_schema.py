from pathlib import Path

import pytest
from pydantic import ValidationError

from rules import load_rules
from src.schema_proposisi import DesainStudi, HasilDiagnostik, KoleksiProposisi, UnitProposisi


def unit(**changes):
    data = dict(urutan_paragraf=1, pola_retorika="deduktif_klaim", sumber_sitasi="Borg, 1998", id_referensi="12345678", desain_studi="observasional_korelasional", fakta_mentah_terpisah=["asosiasi pada 40 atlet"], klaim_utama="Beban berhubungan dengan massa otot.", mekanisme=None, jangkar_empiris="korelasi teramati", batas_kondisi="pada 40 atlet")
    data.update(changes)
    return UnitProposisi(**data)


@pytest.mark.parametrize("changes", [{"urutan_paragraf": 0}, {"urutan_paragraf": -1}, {"urutan_paragraf": "1"}, {"sumber_sitasi": "  "}, {"pola_retorika": "acak"}, {"desain_studi": "acak"}, {"id_referensi": "abc"}, {"fakta_mentah_terpisah": []}, {"fakta_mentah_terpisah": ["  "]}, {"batas_kondisi": "  "}])
def test_invalid(changes):
    with pytest.raises(ValidationError):
        unit(**changes)


def test_valid_ids_unknown_and_conceptual():
    assert unit(id_referensi="10.1000/xyz").id_referensi == "10.1000/xyz"
    assert unit(desain_studi="tidak_diketahui", batas_kondisi="belum_dilaporkan").desain_studi == DesainStudi.tidak_diketahui
    assert unit(desain_studi="konseptual", fakta_mentah_terpisah=[], jangkar_empiris="teori perilaku").fakta_mentah_terpisah == []
    with pytest.raises(ValidationError):
        unit(desain_studi="konseptual", fakta_mentah_terpisah=[], jangkar_empiris="belum_dilaporkan")
    assert DesainStudi.meta_analisis.value == "meta_analisis"


@pytest.mark.parametrize("desain,klaim,kode", [
    ("observasional_korelasional", "Latihan menyebabkan secara langsung hipertrofi.", "CLAIM_CAUSAL_OBSERVATIONAL"),
    ("observasional_korelasional", "Data membuktikan secara mutlak efeknya.", "CLAIM_CAUSAL_OBSERVATIONAL"),
    ("observasional_cross_sectional", "Paparan mengakibatkan cedera.", "CLAIM_CAUSAL_OBSERVATIONAL"),
    ("observasional_kohort", "Beban memprediksi cedera.", "CLAIM_STRENGTH_UNSUPPORTED"),
    ("eksperimental_rct", "Intervensi selalu meningkatkan semua hasil.", "CLAIM_STRENGTH_UNSUPPORTED"),
    ("tinjauan_sistematis", "Intervensi menyebabkan efek.", "CLAIM_STRENGTH_UNSUPPORTED"),
    ("observasional_korelasional", "Latihan meningkatkan kekuatan.", "CLAIM_STRENGTH_UNSUPPORTED"),
])
def test_guardrail_warning_or_error(desain, klaim, kode):
    result = KoleksiProposisi(proposisi=[unit(desain_studi=desain, klaim_utama=klaim)]).diagnostik()
    assert kode in {t.kode for t in result.temuan}
    assert result.lolos_audit == (kode != "CLAIM_CAUSAL_OBSERVATIONAL")
    assert result.total_temuan == len(result.temuan)
    assert HasilDiagnostik.model_validate_json(result.model_dump_json()) == result


@pytest.mark.parametrize("klaim", ["Beban berkorelasi dengan kekuatan.", "Beban berhubungan dengan kekuatan.", "Studi ini tidak membuktikan kausalitas.", "Peneliti memastikan data tercatat dengan benar."])
def test_no_false_causal(klaim):
    assert not KoleksiProposisi(proposisi=[unit(klaim_utama=klaim)]).diagnostik().temuan


def test_intervention_bounded():
    assert not KoleksiProposisi(proposisi=[unit(desain_studi="eksperimental_rct", klaim_utama="Dalam sampel ini, latihan meningkatkan kekuatan.", intervensi_atau_paparan="latihan")]).diagnostik().temuan


def test_collection_rotation():
    def collection(patterns):
        return KoleksiProposisi(proposisi=[unit(urutan_paragraf=i, pola_retorika=p) for i, p in enumerate(patterns, 1)]).diagnostik()
    assert not collection(["deduktif_klaim"] * 2).temuan
    result = collection(["deduktif_klaim"] * 4)
    assert [t.kode for t in result.temuan] == ["RHETORIC_PATTERN_REPETITION"]
    assert result.status_audit == "perlu_tinjauan" and result.lolos_audit
    assert not collection(["deduktif_klaim", "induktif_observasi", "kontras_batasan"]).temuan
    with pytest.raises(ValidationError):
        KoleksiProposisi(proposisi=[unit(), unit()])
    with pytest.raises(ValidationError):
        KoleksiProposisi(proposisi=[unit(), unit(urutan_paragraf=3)])


def test_citation_conflict():
    result = KoleksiProposisi(proposisi=[unit(), unit(urutan_paragraf=2, id_referensi="87654321")]).diagnostik()
    assert [t.kode for t in result.temuan] == ["PROP_CITATION_UNLINKED"]
    assert result.lolos_audit


def test_rules(tmp_path):
    rules = load_rules()
    assert "dalam hal ini" in rules["kondisi_kosong"]
    assert {"hypertrophy", "MAIA-2", "1RM"} <= set(rules["istilah_teknis"])
    assert load_rules(Path(__file__).resolve().parents[1] / "rules" / "retorika_id.yaml") == rules
    with pytest.raises(ValueError, match="Gagal memuat"):
        load_rules(tmp_path / "missing.yaml")
    malformed = tmp_path / "bad.yaml"
    malformed.write_text("[broken", encoding="utf-8")
    with pytest.raises(ValueError, match="Gagal memuat"):
        load_rules(malformed)
