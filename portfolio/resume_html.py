"""Resume pages (English and pt-BR) in the Levav-IT design.

Content comes from ``portfolio.config``; the look from ``site/styles.css``;
the frame (head, navbar, footer) from ``portfolio.layout``.
"""

import html

from portfolio import config, layout

BUCKET_URL = f"https://{config.bucket_name}.s3.amazonaws.com"
EN_PDF = f"{BUCKET_URL}/{config.file_name_resume}"
PT_PDF = f"{BUCKET_URL}/{config.file_name_resume_pt}"

AWS_SERVICES = [
    ("s3", "Amazon S3"),
    ("cloudfront", "Amazon CloudFront"),
    ("dynamodb", "Amazon DynamoDB"),
    ("lambda", "AWS Lambda"),
    ("api-gateway", "Amazon API Gateway"),
]

TEXT = {
    "en": {
        "title": "Resume",
        "about": "About",
        "experience": "Professional Experience",
        "skills": "Technical Skills",
        "education": "Education",
        "certifications": "Certifications",
        "languages": "Languages",
        "download": "Download resume (PDF)",
        "dashboard": "Dashboard",
        "courses": "All courses",
        "share": "Share profile (QR)",
        "view_cert": "View certificate",
        "badge": "View badge",
        "issued": "Issued",
        "expires": "Expires",
        "labels": {
            "hub": "Shortcuts",
            "experience": "Career",
            "skills": "Stack",
            "certifications": "Proof",
            "education": "Background",
            "how": "Behind the site",
        },
        "hub": "Go straight to what you need",
        "how": "How this site works",
        "aws": "Runs on AWS",
        "hub_groups": [
            (
                "My material",
                [
                    ("Resume (PDF, English)", "{pdf_en}"),
                    ("Currículo (PDF, português)", "{pdf_pt}"),
                    ("Presentation (PDF, English)", "presentation.pdf"),
                    ("All courses and certificates", "accomplishments.html"),
                    ("Dashboard", "dash.html"),
                ],
            ),
            (
                "Goals and analysis",
                [
                    ("Next goals and progress", "dash.html#goalsSection"),
                    ("Where my activity goes", "dash.html#comboSection"),
                    ("Certifications and expiry", "dash.html#certExpirySection"),
                    (
                        "Progress tracker",
                        "https://s33ding-progress.s3.amazonaws.com/index.html",
                    ),
                ],
            ),
            (
                "Code and documents",
                [
                    ("Repository", "https://github.com/s33ding/my_resume"),
                    (
                        "Case study",
                        "https://github.com/s33ding/my_resume/blob/main/docs/case-study.md",
                    ),
                    (
                        "Documentation",
                        "https://github.com/s33ding/my_resume/tree/main/docs",
                    ),
                    ("GitHub profile", "https://github.com/s33ding"),
                ],
            ),
        ],
        "how_cards": [
            (
                "Compile",
                "One data file and one CSV generate this site and the PDF resumes.",
            ),
            (
                "Organize the study plan",
                "Courses, certificates and the PDI (study plan) live in DynamoDB and the CSV, kept in sync by one command.",
            ),
            (
                "Translate",
                "The same data feeds English and Brazilian Portuguese, and a test checks that both keep the same structure.",
            ),
            (
                "Adapt with agents",
                "AI agents tailor the resume to each opportunity using only documented facts, and list the gaps instead of inventing.",
            ),
            (
                "See where energy goes",
                "The dashboard compares GitHub (public and private), university subjects and courses, to show when focus moves, for example from courses to private repositories.",
            ),
            (
                "Reach goals with a clear view",
                "Next goals with progress, and shortcuts to jump to the place I want.",
            ),
        ],
    },
    "pt": {
        "title": "Currículo",
        "about": "Sobre mim",
        "experience": "Experiência profissional",
        "skills": "Competências técnicas",
        "education": "Formação acadêmica",
        "certifications": "Certificações",
        "languages": "Idiomas",
        "download": "Baixar currículo (PDF)",
        "dashboard": "Painel",
        "courses": "Todos os cursos",
        "share": "Compartilhar perfil (QR)",
        "view_cert": "Ver certificado",
        "badge": "Ver selo",
        "issued": "Emitido",
        "expires": "Expira",
        "labels": {
            "hub": "Atalhos",
            "experience": "Carreira",
            "skills": "Stack",
            "certifications": "Provas",
            "education": "Formação",
            "how": "Por trás do site",
        },
        "hub": "Vá direto ao que precisa",
        "how": "Como este site funciona",
        "aws": "Roda na AWS",
        "hub_groups": [
            (
                "Meu material",
                [
                    ("Currículo (PDF, português)", "{pdf_pt}"),
                    ("Resume (PDF, inglês)", "{pdf_en}"),
                    ("Apresentação (PDF, inglês)", "presentation.pdf"),
                    ("Todos os cursos e certificados", "accomplishments.html"),
                    ("Painel", "dash.html"),
                ],
            ),
            (
                "Metas e análise",
                [
                    ("Próximas metas e progresso", "dash.html#goalsSection"),
                    ("Para onde vai minha atividade", "dash.html#comboSection"),
                    ("Certificações e validade", "dash.html#certExpirySection"),
                    (
                        "Acompanhador de progresso",
                        "https://s33ding-progress.s3.amazonaws.com/index.html",
                    ),
                ],
            ),
            (
                "Código e documentos",
                [
                    ("Repositório", "https://github.com/s33ding/my_resume"),
                    (
                        "Estudo de caso (inglês)",
                        "https://github.com/s33ding/my_resume/blob/main/docs/case-study.md",
                    ),
                    (
                        "Documentação",
                        "https://github.com/s33ding/my_resume/tree/main/docs",
                    ),
                    ("Perfil no GitHub", "https://github.com/s33ding"),
                ],
            ),
        ],
        "how_cards": [
            (
                "Compilar",
                "Um arquivo de dados e um CSV geram este site e os currículos em PDF.",
            ),
            (
                "Organizar o PDI",
                "Cursos, certificados e o PDI (plano de estudo) ficam no DynamoDB e no CSV, sincronizados por um comando.",
            ),
            (
                "Traduzir",
                "Os mesmos dados alimentam inglês e português do Brasil, e um teste confere que os dois mantêm a mesma estrutura.",
            ),
            (
                "Adaptar com agentes",
                "Agentes de IA adaptam o currículo a cada oportunidade usando só fatos documentados, e listam as lacunas em vez de inventar.",
            ),
            (
                "Ver para onde vai a energia",
                "O painel compara GitHub (público e privado), disciplinas da faculdade e cursos, para mostrar quando o foco muda, por exemplo de cursos para repositórios privados.",
            ),
            (
                "Alcançar metas com visão clara",
                "Próximas metas com progresso e atalhos para ir direto ao lugar que quero.",
            ),
        ],
    },
}


def esc(value):
    return html.escape(str(value), quote=True)


def _section(label, title, body, tonal=False, anchor=""):
    cls = "section section--tonal" if tonal else "section"
    inner = (
        f'<div class="section__body">'
        f'<p class="section__label">{esc(label)}</p>'
        f'<h2 class="section__title">{esc(title)}</h2>'
        f'<div class="section__divider"></div>{body}</div>'
    )
    return f'<section class="{cls}" id="{anchor}">{inner}</section>\n'


def _job(job):
    items = "".join(f"<li>{esc(detail)}</li>" for detail in job["details"])
    return f"""<article class="card job">
  <div class="job__head">
    <h3 class="job__role">{esc(job["position"])}</h3>
    <span class="job__dates">{esc(job["dates"])}</span>
  </div>
  <p class="job__company">{esc(job["company"])}, {esc(job["location"])}</p>
  <ul class="job__list">{items}</ul>
</article>"""


def _skill(entry):
    name, _, values = entry.partition(":")
    chips = "".join(
        f'<span class="chip">{esc(v.strip())}</span>'
        for v in values.split(",")
        if v.strip()
    )
    return (
        f'<div class="card"><p class="skill__name">{esc(name)}</p>'
        f'<div class="chips">{chips}</div></div>'
    )


def _education(entry):
    items = "".join(f"<li>{esc(line)}</li>" for line in entry.get("details", []))
    details = f'<ul class="job__list">{items}</ul>' if items else ""
    return f"""<div class="card">
  <h3 class="job__role">{esc(entry["degree"])}</h3>
  <p class="job__company">{esc(entry["institution"])}</p>
  <p class="job__dates">{esc(entry["dates"])}</p>
  {details}
</div>"""


def _certificate(cert, text):
    meta = f"{text['issued']} {esc(cert['date'])}"
    if cert.get("expires"):
        meta += f" &middot; {text['expires']} {esc(cert['expires'])}"
    return f"""<a class="card cert" href="{esc(cert["link"])}" target="_blank" rel="noopener">
  <p class="cert__name">{esc(cert["course"])}</p>
  <p class="cert__meta">{meta}</p>
  <span class="cert__link">{text["badge"]} &rarr;</span>
</a>"""


def _language(entry, text):
    return (
        f'<div class="card"><h3 class="job__role">{esc(entry["language"])}</h3>'
        f'<p class="job__company">{esc(entry["certification"])}</p>'
        f'<a class="cert__link" href="{esc(entry["link"])}" target="_blank" '
        f'rel="noopener">{text["view_cert"]} &rarr;</a></div>'
    )


def _hub(text):
    """Grouped shortcut cards."""
    urls = {"{pdf_en}": EN_PDF, "{pdf_pt}": PT_PDF}
    groups = []
    for title, links in text["hub_groups"]:
        links = [
            (label, url)
            for label, url in links
            if config.docs_published or "/docs" not in url
        ]
        items = "".join(
            f'<li><a class="hub__link" href="{esc(urls.get(url, url))}">'
            f"{esc(label)}</a></li>"
            for label, url in links
        )
        groups.append(
            f'<div class="card hub__group"><p class="skill__name">{esc(title)}</p>'
            f'<ul class="hub__list">{items}</ul></div>'
        )
    return f'<div class="cards cards--3">{"".join(groups)}</div>'


def _how(text):
    cards = "".join(
        f'<div class="card"><h3 class="job__role">{esc(name)}</h3>'
        f'<p class="job__company">{esc(body)}</p></div>'
        for name, body in text["how_cards"]
    )
    icons = "".join(
        f'<li class="aws-strip__item"><img src="media/aws/{file}.svg" alt="" '
        f'width="32" height="32">{name}</li>'
        for file, name in AWS_SERVICES
    )
    strip = (
        f'<div class="aws-strip"><p class="aws-strip__label">{esc(text["aws"])}</p>'
        f'<ul class="aws-strip__list">{icons}</ul></div>'
    )
    return f'<div class="cards cards--3">{cards}</div>{strip}'


def build_page(data, lang):
    """Return the complete HTML of the resume page for ``lang`` ("en" or "pt")."""
    text = TEXT[lang]
    contact = data["contact"]
    phone_digits = "".join(ch for ch in contact["phone"] if ch.isdigit())
    page_url = f"{layout.SITE}/{layout.LABELS[lang]['home']}"
    out = layout.head(
        f"{data['name']} - {text['title']}",
        f"{data['title']}. {data['about'][:140]}",
        page_url,
        lang,
    )
    out += layout.navbar(lang, "resume")
    out += f"""<header class="hero">
  <div class="hero__inner">
    <p class="hero__label">{esc(data["title"])} &middot; {esc(contact["city"])}</p>
    <h1 class="hero__title"><span class="hero__name">{esc(data["name"])}</span></h1>
    <div class="section__divider"></div>
    <p class="hero__about">{esc(data["about"])}</p>
    <p class="hero__contact">
      <a href="mailto:{esc(contact["email"])}">{esc(contact["email"])}</a>
      <a href="https://wa.me/{phone_digits}">{esc(contact["phone"])}</a>
      <a href="{esc(contact["linkedin"])}">LinkedIn</a>
      <a href="{esc(contact["github"])}">GitHub</a>
    </p>
    <div class="hero__actions">
      <a class="btn btn--primary" href="{esc(data["resume_download_link"])}">{text["download"]}</a>
      <a class="btn btn--ghost" href="{esc(data["dash"])}">{text["dashboard"]}</a>
      <a class="btn btn--ghost" href="{esc(data["accomplishments"])}">{text["courses"]}</a>
      <a class="btn btn--ghost" href="{esc(data["qr_code"])}">{text["share"]}</a>
    </div>
  </div>
</header>
<main>
"""
    jobs = "".join(_job(job) for job in data["experience"])
    labels = text["labels"]
    out += _section(labels["hub"], text["hub"], _hub(text), anchor="shortcuts")
    out += _section(
        labels["experience"],
        text["experience"],
        f'<div class="timeline">{jobs}</div>',
        anchor="experience",
    )
    skills = "".join(_skill(s) for s in data["skills"])
    out += _section(
        labels["skills"],
        text["skills"],
        f'<div class="cards">{skills}</div>',
        tonal=True,
        anchor="skills",
    )
    certs = "".join(_certificate(c, text) for c in data["certificates"])
    out += _section(
        labels["certifications"],
        text["certifications"],
        f'<div class="cards">{certs}</div>',
        anchor="certifications",
    )
    study = "".join(_education(data[key]) for key in ("education", "education-2"))
    langs = "".join(_language(entry, text) for entry in data["languages"])
    out += _section(
        labels["education"],
        f"{text['education']} & {text['languages']}",
        f'<div class="cards cards--3">{study}{langs}</div>',
        tonal=True,
        anchor="education",
    )
    out += _section(labels["how"], text["how"], _how(text), anchor="how")
    out += "</main>\n" + layout.footer(lang)
    out += layout.THEME_SCRIPT + "\n</body>\n</html>\n"
    return out


def create_html_resume(data, path):
    with open(path, "w", encoding="utf-8") as file:
        file.write(build_page(data, "en"))


def create_html_resume_pt(data, path):
    with open(path, "w", encoding="utf-8") as file:
        file.write(build_page(data, "pt"))
