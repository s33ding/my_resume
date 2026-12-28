#!/usr/bin/env python3
"""Build a grouped certificate bundle: Pluralsight-style cover page + the group's PDFs.

Usage: python3 -m portfolio.group_cover "Apache Iceberg" "Iceberg" [...]
  title  = group title shown on the cover
  match  = substring matched against course names in accomplishments.csv (Pluralsight rows)
Output: my_certificates/grouped/<slug>.pdf  (local only, nothing uploaded)
"""

import os
import re
import subprocess
import sys
import tempfile
from datetime import datetime
from urllib.parse import unquote

from portfolio.paths import ROOT

CERTS = os.path.join(ROOT, "my_certificates")
CSV = os.path.join(CERTS, "learning_records", "accomplishments.csv")
OUT = os.path.join(CERTS, "grouped")


def tex_escape(s):
    for a, b in [("&", r"\&"), ("%", r"\%"), ("_", r"\_"), ("#", r"\#")]:
        s = s.replace(a, b)
    return s


def local_pdf(link):
    name = os.path.basename(link.split("?")[0])
    return os.path.join(CERTS, unquote(name))


COVER_TEMPLATE = r"""\documentclass{article}
\usepackage[paperwidth=664pt,paperheight=513pt,margin=0pt]{geometry}
\usepackage[T1]{fontenc}\usepackage{helvet}\renewcommand{\familydefault}{\sfdefault}
\usepackage{graphicx}\usepackage{tikz,xcolor}\usetikzlibrary{calc}
\definecolor{dark}{HTML}{1B1035}\definecolor{magenta}{HTML}{8E2A74}
\definecolor{grey}{HTML}{6B6B80}\definecolor{coral}{HTML}{F05A5B}
\pagestyle{empty}\setlength{\parindent}{0pt}
\begin{document}
\begin{tikzpicture}[remember picture,overlay,shift={(current page.north west)}]
\shade[left color=dark,right color=magenta] (0,0)--(664pt,0)--(664pt,-70pt)--(0,-130pt)--cycle;
\node[anchor=west,inner sep=0pt] at (45pt,-175pt) {\includegraphics[width=125pt,trim=59.5pt 332.5pt 475pt 157.5pt,clip,page=1]{LOGOPATH}};
\node[anchor=north west,text width=560pt] at (45pt,-205pt) {%
 {\color{grey}\small This is to recognize that}\\[3pt]{\Large\bfseries Roberto Diniz}\\[14pt]
 {\color{grey}\small Successfully completed the following courses}\\[3pt]
 {\LARGE\bfseries COVERTITLE}\\[12pt]
 \small COVERITEMS};
\node[anchor=south west,font=\bfseries\small] at (45pt,-480pt) {COVERTOTAL hrs total \,|\, COVERCOUNT courses};
\end{tikzpicture}
\end{document}
"""


def _long_date(iso_date):
    return datetime.strptime(iso_date, "%Y-%m-%d").strftime("%-d %B, %Y")


def cover_tex(title, rows, total):
    logo = os.path.join(
        os.path.dirname(os.path.abspath(__file__)),
        "assets",
        "pluralsight_logo_source.pdf",
    )
    items = "\n".join(
        rf"\textbf{{{tex_escape(row['name'])}}}\hfill"
        rf"{{\color{{grey}}{_long_date(row['date'])} \,|\, {row['hours']} hrs}}"
        r"\\[5pt]"
        for row in rows
    )
    values = {
        "LOGOPATH": logo,
        "COVERTITLE": tex_escape(title),
        "COVERITEMS": items,
        "COVERTOTAL": str(total),
        "COVERCOUNT": str(len(rows)),
    }
    # One pass, so a course name that contains a placeholder word is kept as is.
    return re.sub(
        "|".join(values), lambda match: values[match.group(0)], COVER_TEMPLATE
    )


def load_courses(match):
    """Read name/date/hours from the text of each individual Pluralsight PDF
    (line 1: learner, then course name, then '<d> <Month>, <yyyy> | <h> hrs')."""
    seen = {}
    for fn in sorted(os.listdir(CERTS)):
        if (
            not (fn.startswith("plural_sight_") and fn.endswith(".pdf"))
            or "courses)" in fn
        ):
            continue
        path = os.path.join(CERTS, fn)
        text = subprocess.run(
            ["pdftotext", path, "-"], capture_output=True, text=True
        ).stdout
        lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
        m = re.search(r"(\d{1,2} \w+, \d{4}) \| ([\d.]+) hrs", text)
        if not m or len(lines) < 3:
            continue
        idx = next(i for i, ln in enumerate(lines) if m.group(0) in ln)
        name = " ".join(lines[1:idx])
        if match.lower() not in name.lower():
            continue
        date = datetime.strptime(m.group(1), "%d %B, %Y").strftime("%Y-%m-%d")
        clean = "\n" not in fn
        if name not in seen or clean:
            seen[name] = {"name": name, "date": date, "hours": m.group(2), "path": path}
    return list(seen.values())


def main():
    title, match = sys.argv[1], sys.argv[2]
    rows = load_courses(match)
    if not rows:
        sys.exit("no matching rows")
    total = round(sum(float(r["hours"]) for r in rows), 1)
    os.makedirs(OUT, exist_ok=True)
    slug = re.sub(r"[^a-z0-9]+", "_", title.lower()).strip("_")
    with tempfile.TemporaryDirectory() as td:
        tex = os.path.join(td, "cover.tex")
        open(tex, "w").write(cover_tex(title, rows, total))
        for _ in range(2):  # TikZ remember-picture needs two passes
            subprocess.run(
                ["pdflatex", "-interaction=nonstopmode", "-output-directory", td, tex],
                check=True,
                stdout=subprocess.DEVNULL,
                stdin=subprocess.DEVNULL,
            )
        pdfs = [os.path.join(td, "cover.pdf")] + [r["path"] for r in rows]
        out = os.path.join(OUT, f"plural_sight_{slug}.pdf")
        subprocess.run(["pdfunite", *pdfs, out], check=True)
    print(out, f"({len(rows)} courses, {total} hrs)")


if __name__ == "__main__":
    main()
