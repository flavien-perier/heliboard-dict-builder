import pytest

from heliboard_dict_builder.dicttool import combined
from heliboard_dict_builder.model import build, count_sources, transition_probability, word_probability


def test_sms_deux_fois_plus_lourds_quelle_que_soit_la_taille():
    sms, wiki = count_sources(["je mange"] * 50, ["je code"] * 3)
    assert transition_probability(("je", "mange"), sms, wiki, 2) == pytest.approx(2 / 3)
    assert transition_probability(("je", "code"), sms, wiki, 2) == pytest.approx(1 / 3)
    assert word_probability("mange", sms, wiki, 2) == pytest.approx(2 * word_probability("code", sms, wiki, 2))


def test_une_seule_source_connait_le_mot():
    sms, wiki = count_sources(["bon appétit"], ["le serveur"])
    assert transition_probability(("le", "serveur"), sms, wiki, 2) == 1


def test_mots_et_paires_isoles_exclus():
    model = build(*count_sources(["un deux", "un deux", "un unique"], []))
    assert set(model) == {"un", "deux"}
    assert set(model["un"].next) == {"deux"}


def test_casse():
    sms, _ = count_sources(["Salut Paul", "Salut Paul", "je vois Paul"], [])
    assert sms.words["salut"] == 2 and sms.words["Paul"] == 3


def test_bornes_et_format():
    model = build(*count_sources(["a b c"] * 4 + ["a b"] * 9 + ["a"] * 30, []))
    assert [e.frequency for e in model.values()][0::2] == [221, 75]
    assert all(0 < f <= 255 for e in model.values() for f in e.next.values())
    text = combined(model, 86400)
    assert text.startswith("dictionary=personal:fr,locale=fr,")
    assert "\n word=a,f=221\n  bigram=b,f=" in text


def test_sources_vides():
    assert build(*count_sources([], [])) == {}
