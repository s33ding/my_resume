from portfolio import group_cover as gc


def test_tex_escape_covers_latex_specials():
    assert gc.tex_escape("R&D 100% C#_x") == r"R\&D 100\% C\#\_x"


def test_local_pdf_decodes_the_url_and_drops_the_query():
    path = gc.local_pdf(
        "https://s33ding.s3.amazonaws.com/accomplishments/plural%20sight_A.pdf?x=1"
    )
    assert path.endswith("my_certificates/plural sight_A.pdf")


def test_cover_tex_lists_every_course_and_escapes_names():
    rows = [{"name": "Spark & Delta", "date": "2025-03-04", "hours": "1.5"}]
    tex = gc.cover_tex("Spark", rows, 1.5)
    assert r"Spark \& Delta" in tex and "4 March, 2025" in tex
