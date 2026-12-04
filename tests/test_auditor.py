import copy
import pytest
import yaml

from src.auditor_id import audit_draf_indonesia, muat_aturan, paragraf_naratif, pisah_kalimat, tokenisasi
from src.schema_proposisi import HasilDiagnostik, Temuan


def codes(text, **kwargs):
    return {t.kode for t in audit_draf_indonesia(text, **kwargs).temuan}


def test_markdown_blocks():
    text = '# Judul\n\n> Kutipan mungkin.\n\n- Penting untuk dicatat bahwa buruk.\n1. Di era modern.\n\n```py\nPenting untuk dicatat.\n```\n\n| a | b |\n|---|---|\n| x | y |\n\nParagraf `penting untuk dicatat` aman.\n\nParagraf akhir mungkin.'
    paragraphs = paragraf_naratif(text)
    assert [p.baris for p in paragraphs] == [16, 18]
    assert len(paragraphs) == 2
    assert 'TRANSLATIONESE_FORMULA' not in codes(text)
    assert text[paragraphs[0].offset:].startswith('Paragraf')
    assert paragraf_naratif('> Di era modern.\n\n| x | y |\n\n```\nDi era modern.\n```') == []


@pytest.mark.parametrize('text,count', [
    ('Schoenfeld et al. (2021) melaporkan hasil. Borg dkk. (2020) membandingkan.', 2),
    ('Temuan (Borg, 1998; Smith et al., 2020) relevan. Hasil lain tersedia.', 2),
    ('Dr. A. Smith memakai Vol. 2 No. 3, hal. 5 dan pp. 6. Temuan baru.', 2),
    ('Nilai 1.25 tercatat pada https://example.org/a.b. DOI 10.1000/xyz. Temuan lanjut.', 3),
    ('RPE dan VO2max measured exertion. Hasilnya ditinjau.', 2),
    ('Kutipan "hasil." Lalu kalimat lain.', 2),
])
def test_sentence_protection(text, count):
    sentences = pisah_kalimat(text)
    assert len(sentences) == count
    assert ' '.join(sentences) == text


def test_tokens():
    tokens = tokenisasi('hypertrophy exertion interoception adherence VO2max RPE 1RM DOMS MAIA-2 terapi massa beban latihan mengukur pengukuran berlatih terukur diukur')
    assert [t.token_asli for t in tokens[:12]] == 'hypertrophy exertion interoception adherence VO2max RPE 1RM DOMS MAIA-2 terapi massa beban'.split()
    assert all(t.token_terlindungi and t.token_normalisasi == t.token_asli for t in tokens[:13])
    assert [t.token_normalisasi for t in tokens[-5:]] == ['ukur', 'ukur', 'latih', 'ukur', 'ukur']
    assert tokenisasi('terapi')[0].token_normalisasi == 'terapi'


def test_rhythm():
    flat = ' '.join(['Atlet berlatih beban secara teratur untuk membangun kekuatan otot secara bertahap.'] * 4)
    assert 'RHYTHM_LOW_VARIATION' in codes(flat)
    assert not any(c.startswith('RHYTHM_') for c in codes('Atlet berlatih. Mereka pulih.'))
    varied = 'Atlet pulih. Latihan ' + ' '.join(['bertahap'] * 55) + '. Hasil tercatat pada sampel ini.'
    assert 'RHYTHM_EXCESSIVE_VARIATION' in codes(varied)


def test_calque():
    assert 'TRANSLATIONESE_FORMULA' in codes('Penting untuk dicatat bahwa hasil berubah.')
    assert 'CALQUE_CONNECTOR' in codes('Hasil naik, di mana perubahan terjadi.')
    assert 'CALQUE_CONNECTOR' not in codes('Kota di mana atlet berlatih memiliki arena.')
    assert 'CALQUE_CONNECTOR' in codes('Protokol berubah, yang mana tidak terduga.')
    assert 'CALQUE_CONNECTOR' not in codes('Yang mana yang Anda pilih?')


def test_hedging():
    assert 'HEDGE_WITHOUT_CONDITION' in codes('Dalam hal ini, hasil mungkin berubah.')
    assert 'HEDGE_WITHOUT_CONDITION' in codes('Pada dasarnya hasil mungkin berubah.')
    assert 'HEDGE_WITHOUT_CONDITION' in codes('Dalam konteks ini hasil mungkin berubah.')
    assert 'HEDGE_WITHOUT_CONDITION' in codes('Pada umumnya hasil mungkin berubah.')
    assert 'HEDGE_WITHOUT_CONDITION' not in codes('Pada sampel atlet, hasil mungkin berubah.')
    assert 'HEDGE_WITHOUT_CONDITION' not in codes('Pada sampel atlet, pemulihan diamati. Hasil mungkin berubah.')
    assert 'HEDGE_WITHOUT_CONDITION' in codes('Pada sampel atlet, pemulihan diamati.\n\nHasil mungkin berubah.')


def test_transitions():
    assert 'TRANSITION_NO_LEXICAL_BRIDGE' in codes('Latihan meningkatkan kekuatan. Selain itu, pola tidur berubah.')
    assert 'TRANSITION_NO_LEXICAL_BRIDGE' not in codes('Latihan meningkatkan kekuatan. Selain itu, latihan menambah massa otot.')
    assert 'FORMAL_TRANSITION_OVERUSE' in codes('Latihan berubah. Selain itu, latihan membaik. Dengan demikian, latihan berlanjut.')
    finding = next(x for x in audit_draf_indonesia('Latihan berubah. Selain itu, tidur membaik.').temuan if x.kode == 'TRANSITION_NO_LEXICAL_BRIDGE')
    assert 'latihan' in finding.kata_kunci_kalimat_sebelumnya


def test_dash_overlap_status():
    assert 'EM_DASH_OVERUSE' in codes('Latihan—secara teratur—baik.')
    assert 'EM_DASH_OVERUSE' not in codes('Latihan—bertahap menghasilkan adaptasi.')
    assert 'EM_DASH_OVERUSE' not in codes('> Latihan—berat—sekali.')
    fact = 'adaptasi neuromuskular berkembang secara bertahap sepanjang latihan'
    result = audit_draf_indonesia(fact + ' pada atlet.', [fact], aktifkan_overlap=True)
    assert 'PATCHWRITING_OVERLAP_REVIEW' in {t.kode for t in result.temuan}
    assert result.status_audit == 'perlu_tinjauan' and result.lolos_audit
    assert 'PATCHWRITING_OVERLAP_REVIEW' not in codes('Latihan beban RPE 1RM 30 kg.', fakta_mentah_terpisah=['latihan beban RPE 1RM 30 kg'], aktifkan_overlap=True)
    assert 'PATCHWRITING_OVERLAP_REVIEW' not in codes(fact, fakta_mentah_terpisah=[fact])
    clean = audit_draf_indonesia('Atlet menjalani protokol latihan.')
    assert clean.status_audit == 'lolos' and clean.total_temuan == 0
    assert len(result.temuan) == result.total_temuan
    assert result.model_validate_json(result.model_dump_json()) == result


def test_input_limits_and_override(tmp_path):
    with pytest.raises(ValueError):
        audit_draf_indonesia('')
    rules = copy.deepcopy(muat_aturan())
    rules['ambang']['maksimal_kata_draf'] = 2
    path = tmp_path / 'rules.yaml'
    path.write_text(yaml.safe_dump(rules), encoding='utf8')
    with pytest.raises(ValueError, match='batas'):
        audit_draf_indonesia('satu dua tiga', path_aturan=path)
    rules['ambang']['maksimal_kata_draf'] = 4
    path.write_text(yaml.safe_dump(rules), encoding='utf8')
    assert audit_draf_indonesia('satu dua tiga', path_aturan=path).status_audit == 'lolos'
    with pytest.raises(ValueError):
        audit_draf_indonesia('teks', ['x' * 501])
    with pytest.raises(ValueError):
        muat_aturan(tmp_path / 'missing.yaml')
    invalid = copy.deepcopy(rules)
    invalid['pola_calque'][0]['regex'] = '['
    path.write_text(yaml.safe_dump(invalid), encoding='utf8')
    with pytest.raises(ValueError, match='Regex'):
        muat_aturan(path)
    invalid['pola_calque'][0]['regex'] = 'aman'
    invalid['ambang']['overlap_tiga_gram'] = 2
    path.write_text(yaml.safe_dump(invalid), encoding='utf8')
    with pytest.raises(ValueError, match='Ambang'):
        muat_aturan(path)


def test_status_gagal_contract():
    result = HasilDiagnostik(lolos_audit=False, status_audit='gagal', total_temuan=1,
        temuan=[Temuan(paragraf=1, kode='CLAIM_CAUSAL_OBSERVATIONAL', tingkat='error',
                       kutipan_lokal='menyebabkan', saran_perbaikan='Batasi klaim.',
                       alasan='Desain observasional.', keyakinan='tinggi')],
        versi_aturan='0.1.0', durasi_ms=0, catatan_batasan='Heuristik')
    assert result.status_audit == 'gagal' and not result.lolos_audit
