from heliboard_dict_builder.wiki import articles, prose


def test_prose_seulement():
    text = prose(
        "---\ntitle: Entete\n---\n\n## Titre\n\nUn [lien](https://x.example/adresse) **gras** et `code` fin.\n\n"
        "```sh\nsudo bloc\n```\n\n<div>html</div>\n\n| a | b |\n|---|---|\n| cellule | deux |\n"
    )
    assert "Un lien gras et " in text and "Titre" in text and "cellule" in text
    for absent in ("Entete", "adresse", "code", "bloc", "html"):
        assert absent not in text


def test_page_anglaise_exclue(tmp_path):
    (tmp_path / "articles").mkdir()
    (tmp_path / "articles/home-fr.md").write_text("bonjour")
    (tmp_path / "articles/home-en.md").write_text("hello")
    assert list(articles(tmp_path)) == ["bonjour"]
