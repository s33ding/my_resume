# Como criar uma boa apresentação

Guia para quando eu pedir slides, roteiro de apresentação ou preparação para
entrevista. Pesquisado com o Perplexity (`~/Github/perplexity/utils/chat.py`) em 06/11/2026.
Fontes citadas pela pesquisa: Microsoft, Google, Toastmasters, C4 model, centros de carreira.

## Regras para o agente

- Nunca inventar dados, números ou projetos. Usar só o que está nas fontes do
  `job-tailored-resume.md` (config.py, accomplishments.csv, base Levav-IT, carta de referência).
- Cliente do setor financeiro é confidencial: não nomear.
- Não incluir CPF, RG, CNPJ, endereço residencial.
- Antes de gerar os slides, entregar primeiro o roteiro por slide e esperar aprovação.

## 1. Antes de abrir o PowerPoint

Responder três perguntas:

- Quem vai assistir? O que já sabe e o que precisa decidir?
- Qual é a mensagem principal, em uma frase?
- O que o público deve pensar, fazer ou aprovar no final?

Narrativa: situação atual → problema ou oportunidade → proposta → evidências → decisão ou próximo passo.

Roteiro: abertura, contexto, tese, desenvolvimento (argumentos, evidências, opções), conclusão (síntese, decisão pedida, próximos passos).

Escrever os títulos dos slides como conclusões ("A ingestão em lote atrasa o relatório"),
não como rótulos ("Problema"). Lidos em sequência, os títulos devem contar a história.

## 2. Design dos slides

- Uma ideia principal por slide; frases curtas; bullets para organizar, não para transcrever a fala.
- Fonte legível à distância: não usar menos de 18 pt (mais em sala grande).
- Uma ou duas famílias tipográficas, estilos iguais no deck todo.
- Hierarquia visual por tamanho, peso e posição.
- Fundo discreto e contraste alto. Não usar só cor para distinguir significado
  (combinar com rótulo, forma ou padrão). Cor de destaque com parcimônia.
- Imagens, ícones e diagramas devem explicar a ideia, não preencher espaço.
- Conferir direitos de imagem; preferir imagens próprias.
- Revisar em tela cheia no dispositivo ou sala em que vai apresentar.

## 3. Dados e gráficos

- Tendência no tempo: linhas.
- Comparação entre categorias: barras ou colunas.
- Valores exatos ou muitas medidas: tabela.
- Relação entre duas variáveis: dispersão.
- Título do gráfico com a conclusão; unidades, período, fonte e eixos identificados.
- Destacar só o dado relevante; o resto em tons neutros; tirar grades e rótulos supérfluos.
- Dizer ao público o que notar. Em gráficos importantes, incluir descrição em texto.

## 4. Arquitetura de dados, DevOps e cloud

Não mostrar a arquitetura inteira de uma vez. Roteiro:

1. Problema e requisitos (usuários, escala, restrições).
2. Visão geral e limites do sistema.
3. Fluxo: como dados ou requisições entram, são processados e chegam ao consumidor.
4. Componentes: serviços, armazenamentos, pipelines, responsabilidades.
5. Operação: segurança, disponibilidade, observabilidade, deploy, recuperação.
6. Decisões e alternativas: por que esta solução, trade-offs, riscos.
7. Próximos passos: fases, responsáveis, métricas.

Diagramas:

- Usar o modelo C4 (contexto, containers, componentes, código) e só os níveis que agregam; contexto e containers bastam em muitos casos.
- Título e escopo, notação explicada, relações rotuladas com direção.
- Agrupar por função, ambiente ou limite de segurança; fluxo de leitura claro.
- Mostrar só serviços e relações relevantes para a história daquela apresentação.
- Ligar cada decisão aos requisitos: segurança, confiabilidade, custo, desempenho, operação.

## 5. Oratória

- Falar para o público, não para a tela.
- Contato visual, postura aberta, ritmo e volume variados; pausas depois de resultados importantes.
- Não ler os slides nem decorar frases; saber a sequência e os pontos a defender.
- Em perguntas: ouvir até o fim, responder ao ponto, avisar quando for hipótese.
- Praticar em voz alta e se gravar para perceber vícios de linguagem e velocidade.

## 6. Preparo e ensaio

1. Definir tempo, formato (presencial ou remoto) e tipo de tela.
2. Escrever o roteiro antes de desenhar.
3. Ensaiar em voz alta com cronômetro, incluindo transições, abertura e encerramento.
4. Pedir feedback específico ("qual foi a mensagem principal?", "onde ficou confuso?").
5. Checagem técnica: vídeo, áudio, fontes, links, animações, compartilhamento de tela.
6. Plano B: cópia em PDF e opção de apresentar sem depender de recurso que pode falhar.

## 7. Uso de IA para criar slides

Copilot no PowerPoint, Gemini no Google Slides e Magic Design no Canva servem para o primeiro rascunho.

1. Informar objetivo, público, duração, tom, mensagem e fontes autorizadas.
2. Pedir primeiro o roteiro por slide, depois o deck.
3. Corrigir a estrutura antes de refinar o visual.
4. Verificar fatos, números, gráficos, direitos de imagem e consistência técnica.
5. Não colocar informação confidencial em ferramenta não aprovada.

Prompt modelo:

> Crie um roteiro de 8 slides para uma apresentação de 10 minutos destinada a [público].
> O objetivo é [decisão ou ação]. A mensagem principal é [tese]. Use apenas estas
> fontes: [fontes]. Para cada slide, proponha um título-conclusão, até três pontos e um
> visual sugerido. Indique informações que precisam ser verificadas, sem inventar dados.

## 8. Apresentação em entrevista de emprego

- Ler as instruções: tema, duração, formato, público, restrições de confidencialidade.
- Pesquisar a empresa e ligar o tema aos requisitos da vaga.
- Mostrar raciocínio, decisões e resultados; deixar clara a minha contribuição individual.
- Usar exemplos concretos; para perguntas comportamentais, usar STAR (Situação, Tarefa, Ação, Resultado).
- Ensaiar dentro do tempo e preparar respostas sobre alternativas, riscos, limitações e aprendizados.
- Encerrar com a síntese do valor entregue e abrir para perguntas.

## 9. Erros comuns

- Slides cheios de texto.
- Títulos vagos ("Dados", "Arquitetura", "Resultados").
- Decoração, animação e cores sem função.
- Gráficos sem unidade, período, fonte ou explicação.
- Diagramas com componentes demais, relações sem rótulo, sem limites e escopo.
- Jargão sem explicação.
- Falar rápido demais ou ler os slides.
- Passar do tempo.
- Confiar cegamente na IA.
- Terminar sem pedido claro (decisão, ação, próximo passo).

## Checklist final

- A mensagem principal cabe em uma frase?
- Os títulos contam a história?
- Cada slide é legível rapidamente?
- Gráficos e diagramas explicam algo?
- O ensaio cabe no tempo?
- A conclusão deixa claro o que acontece depois?
