"""Resume content, file locations and publishing settings.

Paths are absolute (built from the repository root), so they do not depend on
the current directory. Names in the S3 bucket come from the file names.
"""

from pathlib import Path

from portfolio import academic
from portfolio.paths import ROOT

upload = 1
# The English presentation (docs/presentation/build.sh). Published as /presentation.pdf.
path_presentation_pdf = str(ROOT / "docs" / "presentation" / "portfolio.pdf")
file_name_presentation = "presentation.pdf"
# Set to True after docs/ is pushed to GitHub. Until then the shortcuts to the
# case study and the documentation would be 404 links.
docs_published = False
bucket_name = "robertomdiniz"

# Dates not confirmed yet: fill in here (format "Mon YYYY", e.g. "May 2026").
# A warning is printed at the end of this file if a TODO is left before upload.
DATAIESB_START_EN = "Jan 2024"
DATAIESB_START_PT = "Jan 2024"
DATAIESB_END_EN = "Nov 2026"
DATAIESB_END_PT = "Nov 2026"

# Local files
path_resume_latex = str(ROOT / "latex" / "roberto-resume")
path_resume_latex_pt = str(ROOT / "latex" / "roberto-resume-pt-br")
path_resume_pdf = f"{path_resume_latex}.pdf"
path_resume_pdf_pt = f"{path_resume_latex_pt}.pdf"
path_index_html = str(ROOT / "site" / "index.html")
path_index_html_pt = str(ROOT / "site" / "index-pt-br.html")
path_styles_css = str(ROOT / "site" / "styles.css")
path_qr_code = str(ROOT / "site" / "media" / "qr_code.png")
path_qr_code_pt = str(ROOT / "site" / "media" / "qr_code-pt-br.png")

accomplishments_csv = str(
    ROOT / "my_certificates" / "learning_records" / "accomplishments.csv"
)
accomplishments_html = str(ROOT / "site" / "accomplishments.html")
dash_html = str(ROOT / "site" / "dash.html")

# Keys in the S3 bucket (the page name is the key)
path_accomplishments_html = "accomplishments.html"
path_dash_html = "dash.html"

# "Next goals" API (backend/ SAM stack, output GoalsUrl).
# dash.html fetches it at runtime.
# Goals shown first, with a progress card, on the dashboard. The names must match
# the ItemID in the ProgressTracker table (see: python3 -m portfolio.pdi_goal list --goals).
priority_goals = [
    "Certified Kubernetes Administrator (CKA) - KodeKloud",
    "AWS Machine Learning Associates - KodeKloud",
]

goals_api_url = "https://1j0guararl.execute-api.us-east-1.amazonaws.com/prod/goals"

# File names, used as S3 keys
file_name_resume = Path(path_resume_pdf).name
file_name_resume_pt = Path(path_resume_pdf_pt).name
file_name_index = Path(path_index_html).name
file_name_index_pt = Path(path_index_html_pt).name
file_name_styles = Path(path_styles_css).name
file_name_qr_code = Path(path_qr_code).name
file_name_qr_code_pt = Path(path_qr_code_pt).name

for _path in (
    path_resume_pdf,
    path_resume_pdf_pt,
    path_index_html,
    path_styles_css,
    path_qr_code,
    path_qr_code_pt,
):
    Path(_path).parent.mkdir(parents=True, exist_ok=True)


# Certificates (shared links/dates; credly links without tracking params)
CERT_LINKS = {
    "dva": "https://www.credly.com/badges/c90e1b8d-a98d-41f7-9084-724fbf3660bd",
    "kcna": "https://www.credly.com/badges/c7f64b7f-6389-491a-8358-7738ddf68deb",
    "github": "https://www.credly.com/badges/94f4f4dd-00a8-4d5e-a179-45f94c5ef785",
    "clf": "https://www.credly.com/badges/e84a8faf-0385-4c17-b24e-f8caa5ff1e88",
}


# Resume Data
resume_data = {
    "name": "Roberto Moreira Diniz",
    "title": "Data Architect",
    "contact": {
        "city": "Brasilia, Brazil",
        "phone": "+55(61) 98234-0088",
        "email": "contato@levav.it",
        "linkedin": "https://www.linkedin.com/in/s33ding/",
        "github": "https://github.com/s33ding",
    },
    "about": (
        "Data Architect and Engineer with 5 years of experience building data platforms on AWS and Kubernetes, across healthcare, government and education. "
        "I design and run serverless, event-driven and streaming architectures, big data pipelines and infrastructure for generative AI, with a focus on automation (CI/CD, Terraform) and observability. "
        "Founder of Levav-IT, a data architecture and platform consultancy. "
        "AWS Certified Developer – Associate | KCNA"
    ),
    "experience": [
        {
            "position": "DataOps Engineer (Contract)",
            "company": "NeoLabsAI",
            "location": "Remote",
            "dates": "Jul 2026 - Present",
            "details": [
                "Contract role (remote). Skills: Apache Kafka, Python, Multicloud, Leadership Development, Serverless Computing, Big Data, Kubernetes, Data Engineering, ETL, CI/CD, Data Science, MongoDB, Neo4j, Streaming, Web Scraping"
            ],
        },
        {
            "position": "Founder & Data Architect",
            "company": "Levav-IT",
            "location": "Brasilia, Brazil",
            "dates": "May 2026 - Present",
            "details": [
                "Founded a data engineering consultancy and currently build the data solutions behind a fraud detection application on banking transactions for a financial sector client (confidential)"
            ],
        },
        {
            "position": "Volunteer (Part-time)",
            "company": "Br.ino",
            "location": "Brasilia, Brazil (on-site)",
            "dates": "May 2026 - Jul 2026",
            "details": [
                "Volunteered to democratize technology for younger generations, assisting in robotics workshops and educational initiatives"
            ],
        },
        {
            "position": "Researcher - Data Infrastructure Lead (funasa.dataiesb.com)",
            "company": "BigData FUNASA Project - FUNASA and IESB",
            "location": "Brasilia, Brazil",
            "dates": "Mar 2026 - Sep 2026",
            "details": [
                "Led the on-premises Kubernetes (K8s) data platform (Spark, Airflow, Trino, OpenSearch, SeaweedFS) that serves 16 public FUNASA dashboards and a generative AI assistant for querying the data",
                "Automated deployments with CI/CD and implemented observability for AI (LangFuse) and infrastructure (Prometheus, Grafana)",
            ],
        },
        {
            "position": "Cloud Infrastructure Lead - DataIESB Platform (dataiesb.com)",
            "company": "DataIESB - IESB",
            "location": "Brasilia, Brazil",
            "dates": f"{DATAIESB_START_EN} - {DATAIESB_END_EN}",
            "details": [
                "Designed and operate the serverless AWS infrastructure (S3, CloudFront, API Gateway, Lambda, Cognito) where students publish data projects, provisioning the whole environment, including EKS, with Terraform and CI/CD",
                "Structure the team's technical organization, defining processes and responsibilities",
            ],
        },
        {
            "position": "Data Engineer (Contract)",
            "company": "NuageIT",
            "location": "Brasilia, Brazil",
            "dates": "Dec 2025 - Mar 2026",
            "details": [
                "Built streaming and big data pipelines on AWS using Kafka, Apache Iceberg and Athena"
            ],
        },
        {
            "position": "Data Engineer",
            "company": "Ti.Saude",
            "location": "Recife, Brazil (remote)",
            "dates": "Jul 2022 - Nov 2025",
            "details": [
                "Implemented the company big data platform on EKS: PySpark and Airflow in production, an S3 data lake with medallion architecture, and Metabase dashboards for business teams",
                "Built a CI/CD automation platform that runs internal scripts, including certificate transfer, data catalog and recurring ETLs",
                "Developed serverless solutions (Lambda, S3) that export structured and unstructured customer data",
                "Migrated doctor and clinic data across environments, using cascading inserts to preserve referential integrity, and supported the deployment of AI and data applications, using pytest",
                "Worked on data quality control for the company's data pipelines",
            ],
        },
        {
            "position": "President",
            "company": "DatAí - Junior Enterprise",
            "location": "Brasilia, Brazil",
            "dates": "Nov 2021 - Feb 2024",
            "details": [
                "Founded DatAí and led its business organization from the ground up, structuring governance, roles and responsibilities, and internal processes",
                "Built and led the team, coordinating projects from planning to delivery",
                "Represented the organization and managed its operations as President",
            ],
        },
        {
            "position": "Data Engineering Intern",
            "company": "Ministry of Communications",
            "location": "Brasilia, Brazil",
            "dates": "Nov 2021 - Apr 2022",
            "details": [
                "Supported data integration for nationwide internet connectivity projects"
            ],
        },
    ],
    "education": {
        "degree": "Bachelor's degree in Data Science and Artificial Intelligence",
        "institution": "Instituto de Educação Superior de Brasília (IESB)",
        "dates": "Feb 2021 - 2026 (completed)",
        "details": academic.education_lines("en"),
    },
    "education-2": {
        "degree": "Bachelor's degree in Architecture and Urbanism",
        "institution": "Centro Universitário de Brasília (UniCEUB)",
        "dates": "Graduated on September 16, 2020",
    },
    "certificates": [
        {
            "course": "AWS Certified Developer Associate (DVA-C02)",
            "link": CERT_LINKS["dva"],
            "date": "2025-03-17",
            "expires": "2028-03-17",
        },
        {
            "course": "Kubernetes and Cloud Native Associate (KCNA)",
            "link": CERT_LINKS["kcna"],
            "date": "2025-07-31",
            "expires": "",
        },
        {
            "course": "GitHub Foundations",
            "link": CERT_LINKS["github"],
            "date": "2025-05-18",
            "expires": "",
        },
        {
            "course": "AWS Certified Cloud Practitioner (CLF-C01)",
            "link": CERT_LINKS["clf"],
            "date": "2023-11-20",
            "expires": "2028-03-17",
        },
    ],
    "skills": [
        "Programming: Python, SQL, Bash",
        "Data Engineering: PySpark, Airflow, Kafka, Trino, Apache Iceberg, Medallion Architecture, Data Quality",
        "AWS: Lambda, SAM, Glue, S3, Athena, EKS, RDS, API Gateway, Cognito, CloudFront, CodeBuild, IAM",
        "DevOps: Kubernetes, Docker, Terraform, CI/CD, Prometheus, Grafana, Linux",
        "Databases: PostgreSQL, MySQL, MongoDB, Redis, OpenSearch, BigQuery",
        "AI & Visualization: LLMOps, LangFuse, AI Agents, Scikit-learn, Metabase, Streamlit, Power BI",
    ],
    "languages": [
        {
            "language": "English",
            "certification": "TOEFL (Oct 2020)",
            "link": "http://robertomdiniz.s3-website-us-east-1.amazonaws.com/accomplishments/english_TOEFL_my_score.pdf",
        }
    ],
    "resume_download_link": f"https://{bucket_name}.s3.amazonaws.com/{file_name_resume}",
    "qr_code": f"https://{bucket_name}.s3.amazonaws.com/{file_name_qr_code}",
    "site_translated": f"https://{bucket_name}.s3.amazonaws.com/{file_name_index_pt}",
    "site_link": f"https://{bucket_name}.s3.amazonaws.com/{file_name_index}",
    "accomplishments": f"https://{bucket_name}.s3.amazonaws.com/{path_accomplishments_html}",
    "dash": "https://roberto.levav.it/dash.html",
}


resume_data_pt = {
    "name": "Roberto Moreira Diniz",
    "title": "Arquiteto de Dados",
    "contact": {
        "city": "Brasília, Brasil",
        "phone": "+55(61) 98234-0088",
        "email": "contato@levav.it",
        "linkedin": "https://www.linkedin.com/in/s33ding/",
        "github": "https://github.com/s33ding",
    },
    "about": (
        "Arquiteto e Engenheiro de Dados com 5 anos de experiência em plataformas de dados em AWS e Kubernetes, nos setores de saúde, governo e educação. "
        "Projeto e opero arquiteturas serverless, orientadas a eventos e de streaming, pipelines de big data e infraestrutura para IA generativa, com foco em automação (CI/CD, Terraform) e observabilidade. "
        "Fundador da Levav-IT, consultoria de arquitetura e plataformas de dados. "
        "AWS Certified Developer – Associate | KCNA"
    ),
    "experience": [
        {
            "position": "Engenheiro DataOps (Contrato)",
            "company": "NeoLabsAI",
            "location": "Remoto",
            "dates": "Jul 2026 - Atual",
            "details": [
                "Contrato remoto. Competências: Apache Kafka, Python, Multicloud, Desenvolvimento de Liderança, Computação Serverless, Big Data, Kubernetes, Engenharia de Dados, ETL, CI/CD, Ciência de Dados, MongoDB, Neo4j, Streaming, Web Scraping"
            ],
        },
        {
            "position": "Fundador & Data Architect",
            "company": "Levav-IT",
            "location": "Brasília, Brasil",
            "dates": "Mai 2026 - Atual",
            "details": [
                "Fundei uma consultoria de engenharia de dados e atualmente construo as soluções de dados de uma aplicação antifraude em transações bancárias para um cliente do setor financeiro (confidencial)"
            ],
        },
        {
            "position": "Voluntário (Meio período)",
            "company": "Br.ino",
            "location": "Brasília, Brasil (presencial)",
            "dates": "Mai 2026 - Jul 2026",
            "details": [
                "Atuei como voluntário na democratização da tecnologia para as novas gerações, auxiliando em oficinas de robótica e iniciativas educacionais"
            ],
        },
        {
            "position": "Pesquisador - Líder de Infraestrutura de Dados (funasa.dataiesb.com)",
            "company": "Projeto BigData FUNASA - FUNASA e IESB",
            "location": "Brasília, Brasil",
            "dates": "Mar 2026 - Set 2026",
            "details": [
                "Liderei a plataforma de dados on-premise em Kubernetes (K8s) (Spark, Airflow, Trino, OpenSearch, SeaweedFS) que sustenta 16 painéis públicos da FUNASA e um assistente de IA generativa para consultar os dados",
                "Automatizei os deploys com CI/CD e implementei observabilidade de IA (LangFuse) e de infraestrutura (Prometheus, Grafana)",
            ],
        },
        {
            "position": "Líder de Infraestrutura em Nuvem - Plataforma DataIESB (dataiesb.com)",
            "company": "DataIESB - IESB",
            "location": "Brasília, Brasil",
            "dates": f"{DATAIESB_START_PT} - {DATAIESB_END_PT}",
            "details": [
                "Projetei e administro a infraestrutura serverless na AWS (S3, CloudFront, API Gateway, Lambda, Cognito) onde alunos publicam projetos de dados, provisionando todo o ambiente, incluindo EKS, com Terraform e CI/CD",
                "Estruturo a organização técnica da equipe, definindo processos e responsabilidades",
            ],
        },
        {
            "position": "Engenheiro de Dados (Contrato)",
            "company": "NuageIT",
            "location": "Brasília, Brasil",
            "dates": "Dez 2025 - Mar 2026",
            "details": [
                "Construí pipelines de streaming e big data na AWS usando Kafka, Apache Iceberg e Athena"
            ],
        },
        {
            "position": "Engenheiro de Dados",
            "company": "Ti.Saúde",
            "location": "Recife, Brasil (remoto)",
            "dates": "Jul 2022 - Nov 2025",
            "details": [
                "Implementei a plataforma de big data da empresa em EKS: PySpark e Airflow em produção, data lake em S3 com arquitetura medalhão e painéis Metabase para as áreas de negócio",
                "Construí uma plataforma de automação com CI/CD que executa scripts internos, incluindo transferência de certificados, catálogo de dados e ETLs recorrentes",
                "Desenvolvi soluções serverless (Lambda, S3) que exportam dados estruturados e não estruturados de clientes",
                "Migrei dados de médicos e clínicas entre ambientes, usando inserções em cascata para preservar a integridade referencial, e apoiei o deploy de aplicações de IA e dados, utilizando pytest",
                "Atuei no controle de qualidade de dados dos pipelines da empresa",
            ],
        },
        {
            "position": "Presidente",
            "company": "DatAí - Empresa Júnior",
            "location": "Brasília, Brasil",
            "dates": "Nov 2021 - Fev 2024",
            "details": [
                "Fundei a DatAí e liderei sua organização desde o início, estruturando governança, papéis e responsabilidades e processos internos",
                "Formei e liderei a equipe, coordenando projetos do planejamento à entrega",
                "Representei a organização e conduzi suas operações como Presidente",
            ],
        },
        {
            "position": "Estagiário em Engenharia de Dados",
            "company": "Ministério das Comunicações",
            "location": "Brasília, Brasil",
            "dates": "Nov 2021 - Abr 2022",
            "details": [
                "Apoiei a integração de dados em projetos de conectividade de internet em âmbito nacional"
            ],
        },
    ],
    "education": {
        "degree": "Bacharelado em Ciência de Dados e Inteligência Artificial",
        "institution": "Instituto de Educação Superior de Brasília (IESB)",
        "dates": "Fev 2021 - 2026 (concluído)",
        "details": academic.education_lines("pt"),
    },
    "education-2": {
        "degree": "Bacharelado em Arquitetura e Urbanismo",
        "institution": "Centro Universitário de Brasília (UniCEUB)",
        "dates": "Graduado em 16 de Setembro de 2020",
    },
    "certificates": [
        {
            "course": "AWS Certified Developer Associate (DVA-C02)",
            "link": CERT_LINKS["dva"],
            "platform": "Amazon Web Services",
            "date": "2025-03-17",
            "expires": "2028-03-17",
        },
        {
            "course": "Kubernetes and Cloud Native Associate (KCNA)",
            "link": CERT_LINKS["kcna"],
            "platform": "The Linux Foundation",
            "date": "2025-07-31",
            "expires": "",
        },
        {
            "course": "GitHub Foundations",
            "link": CERT_LINKS["github"],
            "platform": "GitHub",
            "date": "2025-05-18",
            "expires": "",
        },
        {
            "course": "AWS Certified Cloud Practitioner (CLF-C01)",
            "link": CERT_LINKS["clf"],
            "platform": "Amazon Web Services",
            "date": "2023-11-20",
            "expires": "2028-03-17",
        },
    ],
    "skills": [
        "Programação: Python, SQL, Bash",
        "Engenharia de Dados: PySpark, Airflow, Kafka, Trino, Apache Iceberg, Arquitetura Medalhão, Qualidade de Dados",
        "AWS: Lambda, SAM, Glue, S3, Athena, EKS, RDS, API Gateway, Cognito, CloudFront, CodeBuild, IAM",
        "DevOps: Kubernetes, Docker, Terraform, CI/CD, Prometheus, Grafana, Linux",
        "Bancos de Dados: PostgreSQL, MySQL, MongoDB, Redis, OpenSearch, BigQuery",
        "IA e Visualização: LLMOps, LangFuse, Agentes de IA, Scikit-learn, Metabase, Streamlit, Power BI",
    ],
    "languages": [
        {
            "language": "Inglês",
            "certification": "TOEFL (Out 2020)",
            "link": "http://robertomdiniz.s3-website-us-east-1.amazonaws.com/accomplishments/english_TOEFL_my_score.pdf",
        }
    ],
    "resume_download_link": f"https://{bucket_name}.s3.amazonaws.com/{file_name_resume_pt}",
    "qr_code": f"https://{bucket_name}.s3.amazonaws.com/{file_name_qr_code_pt}",
    "site_translated": f"https://{bucket_name}.s3.amazonaws.com/{file_name_index}",
    "site_link": f"https://{bucket_name}.s3.amazonaws.com/{file_name_index_pt}",
    "accomplishments": f"https://{bucket_name}.s3.amazonaws.com/{path_accomplishments_html}",
    "dash": "https://roberto.levav.it/dash.html",
}


# Guard: avoid publishing a resume with unfilled dates
if upload and ("TODO" in str(resume_data) or "TODO" in str(resume_data_pt)):
    print("WARNING: TODO dates are still in config.py. Fill them in before uploading.")
