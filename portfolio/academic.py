"""Academic performance of the degree, from the official IESB declaration.

``data/academic_performance.json`` keeps only the metrics and the validation
page (no identity document, no signatory data, no verification code: the code
opens the declaration, so it is given on request). The
PDF itself stays out of the repository: it carries personal documents.
"""

import html
import json

from portfolio.paths import DATA_DIR

PATH = DATA_DIR / "academic_performance.json"
MENTION_RANGES = {"SS": (9.0, 10.0), "MS": (7.0, 8.9), "MM": (5.0, 6.9)}


def load(path=PATH):
    """Return the metrics and check that they add up."""
    with open(path, encoding="utf-8") as handle:
        data = json.load(handle)
    if sum(data["mentions"].values()) != data["subjects_total"]:
        raise ValueError("mentions do not add up to subjects_total")
    if not 0 <= data["average"] <= data["scale_max"]:
        raise ValueError("average is outside the grading scale")
    return data


def _decimal(value, places, lang):
    text = f"{value:.{places}f}"
    return text.replace(".", ",") if lang == "pt" else text


def _range(mention, lang):
    low, high = MENTION_RANGES[mention]
    sep = " a " if lang == "pt" else "-"
    return f"{_decimal(low, 1, lang)}{sep}{_decimal(high, 1, lang)}"


def _breakdown(a, lang):
    """The mention counts as one phrase, e.g. "22 SS (superior, 9.0-10.0), ..."."""
    m = a["mentions"]
    names = {
        "en": {"SS": "superior", "MS": "upper medium", "MM": "medium"},
        "pt": {"SS": "superior", "MS": "médio superior", "MM": "médio"},
    }[lang]
    parts = [
        f"{m[key]} {key} ({names[key]}, {_range(key, lang)})" for key in MENTION_RANGES
    ]
    last = f"{m['AD']} " + ("dispensada" if lang == "pt" else "dispensed")
    joiner = " e " if lang == "pt" else " and "
    return ", ".join(parts) + joiner + last


def education_lines(lang, data=None):
    """Two lines for the education entry: the metrics and how to verify them."""
    a = data or load()
    average = _decimal(a["average"], 2, lang)
    verification = a["verification"]
    host = verification["url"].removeprefix("https://")
    total, scale = a["subjects_total"], a["scale_max"]
    if lang == "pt":
        return [
            f"Concluído no 2º semestre de 2026. Desempenho médio {average}/{scale} "
            f"em {total} disciplinas: {_breakdown(a, lang)}",
            f"Declaração oficial do IESB de 25/12/2026. "
            f"Código de verificação sob consulta ({host})",
        ]
    return [
        f"Completed in the 2nd semester of 2026. Performance average {average}/{scale} "
        f"across {total} subjects: {_breakdown(a, lang)}",
        f"Official IESB declaration of 2026-12-25. "
        f"Verification code on request ({host})",
    ]


def dashboard_html(data=None):
    """Cards for the dashboard: average, subjects and the mention counts."""
    a = data or load()
    m = a["mentions"]
    v = a["verification"]
    cards = [
        (f"{a['average']:.2f}", f"Average (0-{a['scale_max']})"),
        (str(a["subjects_total"]), "Subjects"),
        (str(m["SS"]), "SS · superior (9.0-10.0)"),
        (str(m["MS"]), "MS · upper medium (7.0-8.9)"),
        (str(m["MM"]), "MM · medium (5.0-6.9)"),
        (str(m["AD"]), "Dispensed"),
    ]
    items = "".join(
        f'<div class="gh-card"><div class="num">{html.escape(num)}</div>'
        f'<div class="lbl">{html.escape(label)}</div></div>'
        for num, label in cards
    )
    course = html.escape(a["course"])
    institution = html.escape(a["institution"])
    term = html.escape(a["completed_term"])
    issued = html.escape(a["issued"])
    url = html.escape(v["url"])
    return f"""<section class="gh" id="academicSection">
            <h2>Academic performance</h2>
            <div class="gh-cards">{items}</div>
            <p class="report-hint">{course}, {institution}. Completed in {term}.
            Official declaration of {issued}, validated by
            <a href="{url}" target="_blank" rel="noopener">IESB</a>.
            Verification code on request.</p>
        </section>"""
