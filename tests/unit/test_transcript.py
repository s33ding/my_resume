from portfolio import transcript as tr


class _Page:
    def __init__(self, text):
        self._t = text

    def extract_text(self):
        return self._t


def _reader(text):
    return lambda path: type("R", (), {"pages": [_Page(text)]})()


TEXT = """Histórico escolar
1/2021 1CIA004 - Programação de Computadores 4.00 80.00 AA Aprovado
2/2021 2CIA010 - Banco de Dados
Relacionais 4.00 80.00 BB Aprovado
1/2022 3CIA020 - Matemática Discreta 4.00 80.00 FF Reprovado
2/2026 7CIA099 - Tópicos Avançados 4.00 Matriculado
"""


def test_parse_transcript_reads_rows_and_rejoins_wrapped_names(monkeypatch):
    monkeypatch.setattr(tr, "PdfReader", _reader(TEXT))
    subjects = tr.parse_transcript("x.pdf")
    assert [s["code"] for s in subjects] == ["CIA004", "CIA010", "CIA020", "CIA099"]
    wrapped = subjects[1]
    assert wrapped["name"] == "Banco de Dados Relacionais"
    assert (wrapped["year"], wrapped["semester"], wrapped["serie"]) == (2021, 2, 2)
    assert subjects[3]["situacao"] == "Matriculado" and subjects[3]["grade"] == ""


def test_load_transcript_returns_empty_list_on_error(monkeypatch):
    monkeypatch.setattr(
        tr.boto3, "Session", lambda **kw: (_ for _ in ()).throw(RuntimeError("x"))
    )
    assert tr.load_transcript_from_dynamodb() == []
