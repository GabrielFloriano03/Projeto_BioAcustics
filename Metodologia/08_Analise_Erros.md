# 08 — Análise de Erro

## Objetivo

Entender *onde* e *por que* o modelo erra, não apenas quanto ele erra. Esta é a
parte que transforma a apresentação de um despejo de números em algo didático.

## Pré-requisitos

- `07_Avaliacao.md` concluído (ou ao menos o melhor modelo treinado)

## Por que este passo importa

Os critérios de avaliação do trabalho são: uso do tempo, **domínio do que está
sendo falado**, e **conteúdo completo e didático**. Nenhum deles é "score alto".

Uma tabela de acurácia demonstra que rodamos código. Um espectrograma de um erro,
com explicação de por que aquelas duas espécies se confundem, demonstra que
entendemos o problema. É esse segundo tipo de conteúdo que sustenta 30 minutos.

## Passos

### 1. Matriz de confusão

Gerar a matriz 11×11 sobre a validação, normalizada por linha.

Perguntas a responder:

- Quais pares de classes se confundem mais?
- A classe `Background` absorve erros das outras, ou é confundida com elas?
- Existe classe que o modelo praticamente nunca acerta?
- A confusão é simétrica (A↔B) ou direcional (A→B mas não B→A)?

### 2. Levantar as hipóteses biológicas

Para os pares mais confundidos, investigar se há explicação na biologia e não só
no modelo. As 11 classes são:

| Classe | Nome científico |
|---|---|
| Common Chaffinch | *Fringilla coelebs* |
| Common Chiffchaff | *Phylloscopus collybita* |
| Eurasian Blackbird | *Turdus merula* |
| Eurasian Blackcap | *Sylvia atricapilla* |
| Eurasian Blue Tit | *Cyanistes caeruleus* |
| Great Spotted Woodpecker | *Dendrocopos major* |
| Great Tit | *Parus major* |
| Mallard | *Anas platyrhynchos* |
| Song Thrush | *Turdus philomelos* |
| Tawny Owl | *Strix aluco* |
| Background | ruído urbano |

Observações que valem checar nos dados:

- **Blue Tit e Great Tit** são do mesmo grupo (Paridae) e têm vocalizações
  estruturalmente parecidas. Se se confundem, é esperado.
- **Blackbird e Song Thrush** são ambos *Turdus*, com canto melodioso em
  frequências semelhantes.
- **Tawny Owl** vocaliza em frequência bem mais baixa que os passeriformes — se
  o modelo erra nela, provavelmente é problema da faixa mel escolhida (o baseline
  começa em 125 Hz, o que deveria cobrir), não de similaridade.
- **Great Spotted Woodpecker** produz *drumming* (percussão), não canto tonal.
  É acusticamente muito diferente — se confunde com algo, vale investigar.
- **Mallard** (pato) tem vocalização de banda larga, mais próxima de ruído.
  Candidato natural a confundir com `Background`.

Confirmar cada hipótese nos dados antes de afirmar na apresentação.

> **Atualização (19/11/2026):** a matriz de confusão do baseline reproduzido já
> testou essas hipóteses. Duas se confirmaram (Paridae, Tawny Owl), duas ficaram
> fracas (Turdus, Mallard) e **a do Great Spotted Woodpecker foi refutada** — ela
> não é uma classe distinta, é atratora de erro. Resultados e leitura completa em
> `Resultados/baseline/README.md`.

### 3. Selecionar e visualizar erros concretos

Escolher de 5 a 10 casos errados e, para cada um, montar uma figura com:

- O espectrograma do clipe
- A classe verdadeira e a predita
- Os scores das classes principais

Separar em categorias:

- Erro por similaridade entre espécies
- Erro por SNR baixo (o canto está lá, mas fraco)
- Erro por ruído sobreposto
- Erro em que o rótulo parece questionável

Essa última categoria merece atenção: os organizadores deixaram em `docs/todo.txt`
o item aberto *"check if samples in test and validation are okay"*. Se
encontrarmos amostras de rótulo duvidoso, é um achado legítimo a reportar.

### 4. Analisar o efeito da calibração

Se o experimento E1 de `06_Melhorias.md` foi feito, comparar as matrizes de
confusão antes e depois do ajuste de limiar. A hipótese era que o modelo ordena
bem mas erra o `argmax` — a matriz mostra se isso se confirmou e em quais classes.

### 5. Analisar onde o custo computacional está

Complementar a análise de erro com a de recurso. No baseline:

- Pré-processamento: 401 ms (21% do total)
- Modelo: 1.485 ms (79% do total)
- Setup: 4,5 ms

E o modelo de inferência (393 KB) é 3,5× maior que o de embedding (111 KB), com
MACs praticamente idênticos (23,33 M vs 23,32 M). Isso indica que o tamanho está
concentrado em camadas que custam memória mas quase nenhuma computação —
provavelmente camadas densas finais.

Conclusão a verificar: **o gargalo de tempo e o gargalo de tamanho estão em
lugares diferentes da rede.** Se isso se confirmar, é um achado útil, porque
significa que otimizar para tamanho e otimizar para velocidade exigem mexer em
partes distintas do modelo.

## Entregáveis

Salvar em `Resultados/analise_erros/`:

- Matriz de confusão (figura + números)
- Pranchas de espectrogramas dos erros selecionados
- Texto com as hipóteses e o que os dados confirmaram ou não

## Critério de conclusão

- Matriz de confusão gerada e interpretada
- Pelo menos 5 erros visualizados e explicados
- Hipóteses biológicas verificadas nos dados, não só supostas
- Sabemos responder "qual a maior fraqueza do nosso modelo e por quê"

## Riscos e observações

- **Com 50 amostras por classe na validação, a matriz de confusão é ruidosa.** Uma
  célula com 2 erros de 50 não sustenta afirmação forte. Reportar contagens
  absolutas junto com as proporções, para a banca ver o tamanho da amostra.
- **Não inventar explicação biológica.** Se não houver razão clara para uma
  confusão, dizer que não sabemos é melhor que forçar narrativa. "Não
  identificamos a causa" é resposta aceitável; explicação inventada que a banca
  derruba não é.
- Ouvir os áudios dos erros, não só olhar os espectrogramas. Em bioacústica, o
  ouvido pega coisas que o gráfico esconde — e isso dá material para a
  apresentação que nenhuma métrica dá.
