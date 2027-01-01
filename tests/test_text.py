from heliboard_dict_builder.text import segments


def words(text):
    return [[t.word for t in s] for s in segments(text)]


def test_apostrophes_et_traits_d_union():
    assert words("J’ai peut-être faim") == [["J'ai", "peut-être", "faim"]]


def test_la_ponctuation_coupe_les_suites():
    assert words("salut, ça va ? oui") == [["salut"], ["ça", "va"], ["oui"]]


def test_donnees_privees_retirees():
    text = "appelle 06 12 34 56 78 ou jean.test@example.com ou https://a.example/x?y=z code AB12 ici"
    assert words(text) == [["appelle"], ["ou"], ["ou"], ["code"], ["ici"]]
    assert words("va sur exemple.fr/page demain") == [["va", "sur"], ["demain"]]


def test_debut_de_phrase():
    flags = [t.starts_sentence for s in segments("Bonjour Paul. Merci, Anna") for t in s]
    assert flags == [True, False, True, False]
