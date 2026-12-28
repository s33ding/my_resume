# Currículo sob medida para cada vaga

Quando eu passar uma descrição de vaga, crie um currículo novo adaptado a ela,
usando somente o que já está documentado nas minhas fontes.

## Regra principal: nunca inventar

- Só inclua ferramentas, cargos, projetos e certificações que existam nas fontes abaixo.
- Se a vaga pede algo que não aparece nas fontes (ex.: Bitbucket, Informatica,
  SAP PowerDesigner, Oracle), NÃO coloque no currículo. Liste a lacuna ao final
  da resposta e pergunte se eu tenho essa experiência.
- Não transforme curso introdutório em experiência profissional. Cursos entram
  em "Certificações e Cursos".
- Não aumente tempo de experiência, nível de senioridade nem escopo de projeto.

## Fontes de informação

1. `config.py`: `resume_data_pt` e `resume_data` (cargos, datas, detalhes, skills, certificados, idiomas).
2. `my_certificates/learning_records/accomplishments.csv`: cursos e certificações.
3. Base de conhecimento `levav-it-empresa-docs` (`~/Obsidian/s33ding/JOB/CNPJ`):
   empresa Levav-IT, atestados de capacidade técnica, contratos.
4. `~/Obsidian/s33ding/JOB/carta-referencia.pdf`: carta de referência da Ti.Saúde
   (Engenheiro de Dados Jr III, 04/07/2022 a 26/11/2025). Confirma cargo, período,
   competência, lealdade, trabalho em equipe e boa comunicação. Não cita tecnologias.

## Ferramentas que eu já uso (base para cruzar com a vaga)

Fonte: `skills` do `config.py` e cargos. Só estas contam como "cobertas".
Se a vaga citar algo fora desta lista, é lacuna.

- Programação: Python, SQL, Bash
- Dados: PySpark, Airflow, Kafka, Trino, Apache Iceberg, Arquitetura Medalhão, Qualidade de Dados, Metabase
- AWS: Lambda, SAM, Glue, S3, Athena, EKS, RDS, API Gateway, Cognito, CloudFront, CodeBuild, IAM
- DevOps: Kubernetes, Docker, Terraform, CI/CD, Prometheus, Grafana, Linux, GitHub
- Bancos: PostgreSQL, MySQL, MongoDB, Redis, OpenSearch, BigQuery (SQL Server só em curso)
- IA: LLMOps, LangFuse, Agentes de IA, Scikit-learn, Streamlit, Power BI

Ainda NÃO documentados (perguntar antes de incluir): Bitbucket, GitHub Actions,
migração de repositórios, GitHub Advanced Security, Informatica, SAP PowerDesigner,
Oracle, DB2, Sybase, modelagem dimensional formal.

Mapeamento por tipo de vaga (o que destacar):

- DevOps/Plataforma: CI/CD, Terraform, EKS/Kubernetes, AWS, Prometheus/Grafana, GitHub Foundations.
- Dados/Modelagem: PostgreSQL, MongoDB, medalhão, catálogo e qualidade de dados, integridade referencial, setor público (FUNASA, Ministério).
- Engenharia de Dados: PySpark, Airflow, Kafka, Iceberg, Athena, Glue, S3 data lake.
- Liderança/Arquitetura: Levav-IT, DataIESB, organização técnica da equipe.

## Passo a passo

1. Ler a vaga e extrair: título, requisitos obrigatórios, diferenciais, escolaridade,
   tempo de experiência, regime e setor.
2. Cruzar cada requisito com as fontes e classificar em: coberto, parcial ou ausente.
3. Escolher o título do currículo conforme a vaga (ex.: "DevOps Engineer",
   "Modelador de Dados / Arquiteto de Dados").
4. Reescrever o resumo com as palavras-chave da vaga que estão cobertas.
5. Reordenar a experiência: destacar os cargos e bullets mais ligados à vaga e
   encurtar os demais. Mantenha cargos, empresas e datas exatamente como em `config.py`.
6. Reorganizar as competências técnicas nas categorias que a vaga usa, listando só
   o que eu realmente uso.
7. Escolher as certificações relevantes (links Credly em `CERT_LINKS` do `config.py`).
8. Verificar escolaridade e tempo de experiência exigidos e dizer se eu cumpro.
9. Gerar e compilar o PDF.
10. Responder com: arquivos gerados, requisitos cobertos e lacunas (itens ausentes).

## Como gerar o arquivo

Use como base o `.tex` mais recente em `latex/` (por exemplo
`latex/roberto-resume-devops-pt-br.tex`), copiando o preâmbulo (tudo antes de
`\begin{document}`) e reescrevendo o corpo.

- Nome do arquivo: `latex/roberto-resume-<tema-da-vaga>-pt-br.tex`
  (ex.: `roberto-resume-devops-pt-br.tex`, `roberto-resume-data-modeler-pt-br.tex`).
- Escapar caracteres do LaTeX: `\&`, `\%`, `\_`, `\#`.
- Compilar dentro de `latex/`:

```bash
pdflatex -interaction=nonstopmode roberto-resume-<tema>-pt-br.tex
pdfinfo roberto-resume-<tema>-pt-br.pdf | grep Pages
rm -f roberto-resume-<tema>-pt-br.{aux,log,out}
```

- Meta: 2 páginas ou menos. Confirmar que o PDF compilou antes de entregar.
- Esses currículos por vaga ficam só em `latex/`. Não alteram `config.py`, o site
  nem o S3, e não rodam `main.py`.
- Se pedir versão em inglês, use `resume_data` do `config.py` e o nome `...-en.tex`.

## Dados fixos do cabeçalho

- Nome: Roberto Moreira Diniz
- Cidade: Brasília, Brasil
- Telefone: +55 (61) 98234-0088
- E-mail: contato@levav.it
- LinkedIn: https://www.linkedin.com/in/s33ding/
- GitHub: https://github.com/s33ding
- Inglês: TOEFL (Out 2020), com link para o certificado

## Dados sensíveis

Não colocar no currículo: CPF, RG, CNPJ, endereço residencial, dados da
empresa vindos de contratos ou certidões. O cliente do setor financeiro é
confidencial e permanece sem nome.

## Arquivos já criados (referência de estilo)

- `latex/roberto-resume-devops-pt-br.tex`: vaga DevOps Sênior (GitHub, CI/CD, Terraform, AWS).
- `latex/roberto-resume-data-modeler-pt-br.tex`: vaga de modelagem de dados (governo, CLT).
