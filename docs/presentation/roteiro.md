# Roteiro da apresentação

Versão gerada em `portfolio.pdf` (15 slides, pt-BR, 16:9, fundo escuro). Regenerar: `bash docs/presentation/build.sh`.
Nada aqui vai além das fontes: este repositório, `config.py`, `accomplishments.csv` e `docs/`. As capturas de tela são do
site em tema escuro; os ícones são os oficiais da AWS (Architecture Icons).

## Premissas
- **Público:** entrevistador técnico ou recrutador de dados e nuvem, que viu o currículo.
- **Duração:** 10 a 12 minutos. Slides de captura de tela levam cerca de 40 s cada.
- **Mensagem principal:** "Um sistema pequeno e completo na AWS que facilita compilar, organizar, traduzir e adaptar meu
  currículo, e me dá visão de para onde vai a minha energia."
- **Confidencial:** o cliente do setor financeiro não aparece. Sem CPF, RG, CNPJ ou endereço.

## Slides
| # | Título | Visual | Fonte |
|---|---|---|---|
| 1 | Capa | Nome, cargo, site | `portfolio/config.py` |
| 2 | Um currículo só vale se a prova bate com ele | 80 cursos, 210,4 h, 11 plataformas | `docs/case-study.md` |
| 3 | Facilitar o trabalho e dar visão para chegar aos objetivos | Seis cartões: compilar, organizar o PDI, traduzir, adaptar com agentes, ver para onde vai a energia, ir direto ao ponto | README, `docs/business/requirements.md` |
| 4 | Um comando atualiza os quatro lugares, e o DynamoDB manda | Fluxo com ícones S3, DynamoDB, CloudFront | ADR 0002 e 0003 |
| 5 | Se algo falha, rodar de novo conserta, e há um comando que confere | Terminal real do `verify_sync` | `portfolio/verify_sync.py` |
| 6 | Site estático mais API somente leitura | Arquitetura com ícones CloudFront, S3, API Gateway, Lambda, DynamoDB | ADR 0001 e 0004 |
| 7 | Um currículo que leva você ao que quer ver | Captura: hero do currículo | site |
| 8 | Atalhos para ir direto ao ponto | Captura: bloco de atalhos | site |
| 9 | 80 cursos, cada um com o seu certificado | Captura: página de cursos | site |
| 10 | Para onde vai a minha energia | Captura: análise de atividade do painel | `data/activity_analysis.json` |
| 11 | Metas com progresso para enxergar o caminho | Captura: próximas metas e progresso | painel |
| 12 | A qualidade é conferida a cada mudança | Testes, cobertura, PEP 8, CI | `CONTRIBUTING.md` |
| 13 | Conheço os limites e tenho o plano | Tabela: limite, efeito, próximo passo | `docs/assessment.md` |
| 14 | O case mostra plataforma de dados; a experiência em escala está no currículo | Duas colunas | `config.py`, CSV |
| 15 | Escolha um ponto para aprofundar | Links e QR code para roberto.levav.it | `config.py` |

## Três histórias para a entrevista (STAR)
| História | Situação e tarefa | Ação | Resultado a citar |
|---|---|---|---|
| Consistência | A prova do currículo vivia em 4 lugares que divergiam | Um comando, id determinístico, CSV sem duplicar, `verify_sync` | 80 cursos conferidos em sincronia (rode ao vivo) |
| Energia e foco | Meu foco passou de cursos para repositórios privados e eu não via isso | Painel que junta GitHub público e privado, faculdade e cursos, com texto conferido número a número | Em 2026, 4.778 contribuições privadas contra 90 em todo 2025 |
| Confiabilidade | Outra pessoa precisa conseguir manter o case | Testes, CI com varreduras de segurança, ADRs, runbooks | Testes e cobertura atuais, com o escopo explicado |

## Pontos a verificar antes de usar
- Os números do slide 12 mudam a cada PR; confirmo ao regenerar.
- O CI ainda não rodou no GitHub (falta o primeiro push).
- As capturas mostram o design novo; o site ao vivo só muda depois de `python3 -m portfolio.publish_site`.
- O slide 13 descreve limites em alto nível. Detalhes de exploração não entram.
