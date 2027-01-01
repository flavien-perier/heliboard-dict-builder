from heliboard_dict_builder.sms import sent_messages

SENT = '<sms address="1" date="10" type="2" body="bonjour toi"/>\n'
RECEIVED = '<sms address="1" date="11" type="1" body="secret"/>\n'


def read(tmp_path, **files):
    for name, body in files.items():
        (tmp_path / f"{name}.xml").write_text(body)
    warnings = []
    return list(sent_messages(tmp_path, warnings.append)), warnings


def smses(content):
    return f"<?xml version='1.0' encoding='UTF-8'?>\n<smses>\n{content}</smses>"


def test_seulement_les_envoyes(tmp_path):
    mms = '<mms date="{0}" msg_box="{0}"><parts><part ct="image/png" text="null" data="eA=="/><part ct="text/plain" text="m{0}"/></parts></mms>\n'
    content = smses(SENT + RECEIVED + mms.format(1) + mms.format(2))
    assert read(tmp_path, a=content) == (["bonjour toi", "m2"], [])


def test_sans_doublon_entre_sauvegardes(tmp_path):
    other = SENT.replace('"10"', '"12"')
    assert read(tmp_path, a=smses(SENT), b=smses(SENT + other))[0] == ["bonjour toi"] * 2


def test_fichiers_vide_et_tronque(tmp_path):
    messages, warnings = read(tmp_path, a="", b=f"<smses>\n{SENT}<sms body=\"sec", c=smses(SENT.replace("10", "13")))
    assert messages == ["bonjour toi"] * 2
    assert len(warnings) == 2 and not any("sec" in w for w in warnings)


def test_emoji_en_paires_de_substitution(tmp_path):
    content = smses(SENT.replace("toi", "&#55357;&#56832; toi &#233;"))
    messages, warnings = read(tmp_path, a=content)
    assert messages[0].split() == ["bonjour", "toi", "é"] and not warnings
