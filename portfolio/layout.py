"""Shared page frame for roberto.levav.it: head, navbar, footer, theme switch.

The look comes from site/styles.css (the Levav-IT design tokens). Every page
uses these helpers so the three pages stay consistent.
"""

import html

SITE = "https://roberto.levav.it"

LABELS = {
    "en": {
        "resume": "Resume",
        "courses": "Courses",
        "dashboard": "Dashboard",
        "switch": "PT",
        "switch_href": "index-pt-br.html",
        "home": "index.html",
        "light": "Light",
        "dark": "Dark",
        "theme_aria": "Switch between dark and light theme",
        "nav_aria": "Main navigation",
        "built": "Built on AWS. Source:",
    },
    "pt": {
        "resume": "Currículo",
        "courses": "Cursos",
        "dashboard": "Painel",
        "switch": "EN",
        "switch_href": "index.html",
        "home": "index-pt-br.html",
        "light": "Claro",
        "dark": "Escuro",
        "theme_aria": "Alternar entre tema escuro e claro",
        "nav_aria": "Navegação principal",
        "built": "Feito na AWS. Código:",
    },
}

FAVICON = (
    "data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'%3E"
    "%3Crect width='100' height='100' rx='18' fill='%23050505'/%3E"
    "%3Ctext x='50' y='68' font-size='56' font-family='monospace' font-weight='700' "
    "text-anchor='middle' fill='%2338bdf8'%3ER%3C/text%3E%3C/svg%3E"
)

# Runs before the page paints: dark is the default, "light" is a saved choice.
THEME_INIT = """<script>
(function () {
  var t = null;
  try { t = localStorage.getItem("theme"); } catch (e) {}
  if (t === "light") document.documentElement.setAttribute("data-theme", "light");
})();
</script>"""

# Pages without charts use this. The dashboard replaces these functions with
# its own, which also rebuild the charts.
THEME_SCRIPT = """<script>
function isLight() { return document.documentElement.getAttribute("data-theme") === "light"; }
function setThemeUI() {
  var icon = document.getElementById("themeIcon");
  var label = document.getElementById("themeLabel");
  if (!icon || !label) return;
  icon.textContent = isLight() ? "\\u263E" : "\\u2600";
  label.textContent = isLight() ? label.dataset.dark : label.dataset.light;
}
function toggleTheme() {
  var next = isLight() ? "dark" : "light";
  try { localStorage.setItem("theme", next); } catch (e) {}
  if (next === "light") document.documentElement.setAttribute("data-theme", "light");
  else document.documentElement.removeAttribute("data-theme");
  setThemeUI();
}
setThemeUI();
</script>"""


def head(title, description, canonical, lang="en", extra=""):
    """Return everything from the doctype to the opening <body> tag."""
    return f"""<!DOCTYPE html>
<html lang="{"pt-BR" if lang == "pt" else "en"}">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(description)}">
<meta name="theme-color" content="#050505">
<link rel="canonical" href="{canonical}">
<link rel="icon" href="{FAVICON}">
<link rel="preload" href="media/fonts/rubik-400.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="styles.css">
{THEME_INIT}
{extra}
</head>
<body>
"""


def navbar(lang="en", active="resume", switch=True):
    """Fixed glass navbar. ``active`` is resume, courses or dashboard."""
    t = LABELS[lang]
    links = [
        ("resume", t["home"], t["resume"]),
        ("courses", "accomplishments.html", t["courses"]),
        ("dashboard", "dash.html", t["dashboard"]),
    ]
    items = "".join(
        f'<li><a class="navbar__link{" navbar__link--active" if key == active else ""}"'
        f' href="{href}"{" aria-current=" + chr(34) + "page" + chr(34) if key == active else ""}>'
        f"{label}</a></li>"
        for key, href, label in links
    )
    lang_switch = (
        f'<a class="chip-btn" href="{t["switch_href"]}" hreflang="{t["switch"].lower()}">'
        f"{t['switch']}</a>"
        if switch
        else ""
    )
    return f"""<nav class="navbar" aria-label="{t["nav_aria"]}">
  <div class="navbar__inner">
    <a class="navbar__brand" href="{t["home"]}">Roberto <span>Diniz</span></a>
    <ul class="navbar__links">{items}</ul>
    <div class="navbar__tools">
      {lang_switch}
      <button class="chip-btn" id="themeToggle" type="button" onclick="toggleTheme()" aria-label="{t["theme_aria"]}">
        <span id="themeIcon" aria-hidden="true">&#9728;</span>
        <span id="themeLabel" data-light="{t["light"]}" data-dark="{t["dark"]}">{t["light"]}</span>
      </button>
    </div>
  </div>
</nav>
"""


def footer(lang="en"):
    """Site footer with the repository link."""
    t = LABELS[lang]
    return f"""<footer class="site-footer">
  <p>Roberto Moreira Diniz &middot; Brasília, Brazil</p>
  <ul class="site-footer__links">
    <li><a href="mailto:contato@levav.it">contato@levav.it</a></li>
    <li><a href="https://www.linkedin.com/in/s33ding/">LinkedIn</a></li>
    <li><a href="https://github.com/s33ding">GitHub</a></li>
    <li>{t["built"]} <a href="https://github.com/s33ding/my_resume">my_resume</a></li>
  </ul>
</footer>
"""
