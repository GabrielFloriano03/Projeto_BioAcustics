# 07 — Avaliação e Comparação Final

## Objetivo

Consolidar todos os resultados numa comparação única, usando as métricas oficiais
do desafio, e posicionar nosso trabalho em relação às submissões publicadas.

## Pré-requisitos

- `06_Melhorias.md` concluído

## Métricas oficiais

Definidas pelos organizadores, divididas em dois eixos:

**Desempenho de classificação**

| Métrica | Definição | Medimos? |
|---|---|---|
| Acurácia top-1 | acerto da classe de maior score | sim |
| ROC AUC | área sob a curva ROC | sim |

**Eficiência de recursos**

| Métrica | Definição | Medimos? |
|---|---|---|
| Tamanho do modelo | tamanho do arquivo `.tflite` | sim |
| MACs | multiplicações-acumulações | sim |
| Tempo de pré-processamento | extração de features no ESP32-S3 | estimativa |
| Tempo do modelo | inferência no ESP32-S3 | estimativa |
| Tempo total | soma | estimativa |
| Pico de RAM | RAM máxima durante inferência | não |

O ranking oficial considera **todas** as métricas, não uma só. Isso é parte do
desenho da tarefa e deve aparecer na nossa análise.

## MACs como eixo de custo, no lugar dos milissegundos

Sem a placa, usamos **MACs** (multiplicações-acumulações) como eixo de custo
computacional. É métrica oficial do desafio, é determinística e é o proxy padrão
de custo de inferência.

Temos agora **dois pontos de calibração reais**, extraídos do relatório de Hai
et al., que mediu baseline e sistema proposto no mesmo hardware:

| Sistema | MACs | Tempo do modelo | MACs/ms |
|---|---|---|---|
| Baseline (embedding model) | 23,32 M | 330,36 ms | ~70,6 mil |
| Hai et al. MobileNetV2-lite | 5,38 M | 92,72 ms | ~58,0 mil |

Os dois valores ficam a ~20% um do outro, o que torna a estimativa por MACs
defensável para ordem de grandeza. Usar **~60 mil MACs/ms** como fator.

Atenção a uma inconsistência nas fontes: o README do repositório reporta
**1.484,52 ms** para o tempo de modelo do baseline, enquanto Hai et al. reportam
**330,36 ms** para o baseline. A diferença provavelmente é *inference model* vs
*embedding model* (393 KB vs 111 KB). Vale verificar ao reproduzir e registrar
qual referência estamos usando.

**Essa estimativa precisa vir rotulada como estimativa**, e com a ressalva
explicada: a razão MACs/ms não é constante entre arquiteturas. Convoluções
*depthwise separable* — que o MobileNet usa — têm eficiência por MAC pior que
camadas densas, porque são limitadas por acesso à memória e não por aritmética.
É exatamente o que os dois pontos acima mostram: o modelo com mais depthwise tem
MACs/ms pior (58 mil vs 70,6 mil). Logo a estimativa vale para ordem de
grandeza, não para comparação fina.

O relatório de Hai et al. traz ainda o detalhamento por operador no chip, útil
para a apresentação: Conv2D 46,76 ms · DepthwiseConv2D 29,07 ms · Add residual
4,75 ms · global mean pooling 5,86 ms · global max pooling 5,43 ms · camadas
densas 0,65 ms · Softmax 0,15 ms. Confirma que o custo está nas convoluções.

Discutir *por que* ela não é exata é conteúdo legítimo da apresentação, e
demonstra entendimento melhor do que apresentar um número medido sem análise.

## Verificação de implantabilidade sem a placa

Rodar a compilação do firmware mesmo sem implantar:

```bash
python compile_embedded_src_code.py
```

Usa Docker e não precisa da porta serial. Se a compilação passar, sabemos que o
modelo converteu para TFLite Micro com operações suportadas e que o binário se
monta. Isso cobre a maior parte do risco que a placa serviria para checar.

Registrar o resultado dessa compilação na tabela final, como coluna "compila?" —
é evidência objetiva de implantabilidade que vale mais que célula vazia.

## Tabela final

| Sistema | Acurácia | ROC AUC | Tamanho | MACs | Compila? | Tempo est. | RAM |
|---|---|---|---|---|---|---|---|
| Baseline oficial | 0,5647 | 0,8921 | 393.109 B | 23.326.923 | sim | 1.890 ms (medido) | 202.540 B |
| Baseline (nossa reprodução) | | | | | | | n/d |
| Hai et al. S1 (oficial) | 0,7382 | 0,9578 | 78.392 B | — | sim | 664 ms (medido) | 95.900 B |
| Nossa replicação | | | | | | | n/d |
| Nossa melhor variante | | | | | | | n/d |

Convenções da tabela:

- **`n/d`** onde a métrica exige a placa. Nunca deixar em branco — célula vazia
  parece esquecimento, `n/d` com nota de rodapé parece método.
- **"medido" vs "est."** sempre explícito na coluna de tempo. Não misturar número
  medido no chip com número estimado por MACs sem rotular qual é qual.
- **"Compila?"** é nossa evidência de implantabilidade sem a placa.

## Passos

### 1. Consolidar os números

Reunir tudo de `Resultados/` numa tabela única. Para cada sistema nosso, reportar
média e desvio entre execuções, não uma execução só.

### 2. Gerar o gráfico de trade-off

Um gráfico de dispersão: **acurácia no eixo Y, tamanho do modelo no eixo X**
(escala logarítmica, por causa da variação de 1.848 B a 4,7 MB entre as
soluções). Plotar:

- O baseline
- As dez submissões oficiais de 2026
- Nossos sistemas

Traçar a fronteira de Pareto. Este é provavelmente o gráfico mais importante da
apresentação: ele mostra, de um olhar, que as soluções de maior acurácia estão
longe à direita, e que existe uma região de bom compromisso que o ranking
oficial por si só não deixa evidente.

Opcionalmente, um segundo gráfico com **acurácia × tempo de inferência**, marcando
uma linha vertical em 3.000 ms — o limite de tempo real para clipes de 3 s. Fica
visualmente claro quais submissões oficiais ficam do lado inviável.

### 3. Escrever a análise comparativa

Responder explicitamente:

- Reproduzimos o baseline? Com que margem?
- Reproduzimos a solução alvo? O que explicou a diferença?
- Qual experimento de melhoria rendeu mais, e a que custo de recurso?
- Onde nosso melhor sistema cai em relação à fronteira de Pareto oficial?

### 4. Declarar as limitações

Numa seção própria, sem rodeio:

- Avaliamos em **validação**, não no test set oculto. Nossos números não são
  diretamente comparáveis aos oficiais.
- Métricas de tempo e RAM não foram medidas no hardware (optamos por não comprar
  a placa; o emulador QEMU não funciona, conforme os próprios organizadores). O
  tempo aparece como estimativa derivada de MACs, calibrada pelo baseline, com as
  ressalvas da seção correspondente. A implantabilidade foi verificada por
  compilação do firmware.
- Vale registrar que isso não nos coloca fora do desafio: os participantes
  tampouco mediram essas métricas — quem mediu foram os organizadores, no test
  set oculto. Duas submissões oficiais de 2026 também constam sem RAM e sem
  tempo.
- Validação tem 50 amostras por classe — diferenças pequenas não são
  significativas.
- O `config.yaml` do PyTorch não fixa seed, logo há variação entre execuções.

Declarar limitação é critério de qualidade, não confissão de fraqueza. Uma banca
desconfia mais de um trabalho sem limitações declaradas.

## Critério de conclusão

- Tabela final completa, com `n/d` justificado onde aplicável
- Gráfico de trade-off gerado
- Análise comparativa escrita
- Seção de limitações escrita

## Riscos e observações

- **Não comparar acurácias de validação com acurácias de teste como se fossem a
  mesma coisa.** Se alguém na banca perguntar "vocês bateram o vencedor?", a
  resposta honesta começa reconhecendo que as medidas são sobre conjuntos
  diferentes.
- **Resistir à tentação de reportar só a melhor execução.** Com validação pequena
  e sem seed, a melhor de cinco execuções é quase sempre otimista.
- O gráfico de Pareto é o que carrega o argumento central do trabalho. Vale
  investir tempo nele, incluindo legibilidade: rótulos nas submissões, escala log
  anotada, cores distinguíveis.
