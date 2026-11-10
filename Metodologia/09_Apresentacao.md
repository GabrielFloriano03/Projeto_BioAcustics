# 09 — Montar a Apresentação

## Objetivo

Entregar uma apresentação de 30 minutos que atenda aos três critérios de
avaliação da disciplina.

## Os critérios (do enunciado)

1. **Uso adequado do tempo, 30 min**
2. **Domínio do que está sendo falado**
3. **Conteúdo completo e didático**

Nenhum critério é score. Isso define as prioridades: explicar bem o que fizemos
vale mais que ter o melhor número.

## Orçamento de tempo

| Bloco | Tempo | Conteúdo |
|---|---|---|
| 1. O problema | 5 min | Por que monitorar aves por áudio; por que em microcontrolador |
| 2. Fundamentos | 5 min | Áudio, espectrograma mel, métricas da tarefa |
| 3. O desafio e o baseline | 4 min | BioDCASE, Tarefa 3, dataset, números do baseline |
| 4. Metodologia | 7 min | Reprodução, replicação, experimentos |
| 5. Resultados | 5 min | Tabela, gráfico de Pareto, análise de erro |
| 6. Discussão crítica | 4 min | Trade-off, crítica ao desenho do desafio, limitações |

Total: 30 min. Ensaiar com cronômetro — o bloco 4 é o que estoura.

## Bloco 1 — O problema (5 min)

Abrir pelo problema ecológico, não pela técnica. O artigo de Carmantini et al.
(2025) dá a argumentação pronta e bem referenciada:

- Gravadores autônomos (ARUs) custam US$ 100–700 e duram 200–500 h de bateria
- Eles não são realmente autônomos: exigem viagens ao campo para trocar bateria
  e cartão
- Consequências: amostragem temporal pobre, custo de manutenção alto, pressão
  antropogênica sobre o local, risco de captação involuntária de vozes humanas
  ("surveillance creep"), e resíduo eletrônico

A ideia: se o dispositivo decidir **no local** se vale gravar, economiza energia
e armazenamento. Como os eventos de interesse são raros e gravar continuamente é
caro em energia, a economia pode compensar o custo de processar na borda.

Terminar o bloco com a pergunta que organiza o resto: *o que é preciso para um
classificador de canto de ave caber num chip de 512 KB de RAM?*

## Bloco 2 — Fundamentos (5 min)

- Do sinal de áudio ao espectrograma: janelamento, FFT, escala mel
- Os parâmetros concretos do baseline: janela de 4096 amostras (~171 ms a
  24 kHz), passo de 512 (~21 ms), 40 canais mel entre 125 Hz e 7.500 Hz
- Por que 11 classes e por que `Background` é uma delas
- As métricas: acurácia top-1, ROC AUC, tamanho, MACs, tempo, pico de RAM
- O que é um microcontrolador e por que a restrição existe (tabela comparando
  com um notebook ajuda muito aqui)

Usar espectrogramas reais do dataset, de classes contrastantes — por exemplo o
*drumming* do Great Spotted Woodpecker contra o canto tonal do Blackbird. A
diferença visual é imediata e ensina mais que definição formal.

## Bloco 3 — O desafio e o baseline (4 min)

- O que é o BioDCASE, as seis tarefas de 2026, por que escolhemos a 3
- O dataset: 2.750 clipes, 3 s, 24 kHz, 11 classes, 200/50/50 por classe
- O pipeline oficial em cinco etapas
- Os números do baseline, com destaque para o par estranho: **56% de acurácia mas
  0,89 de ROC AUC**. Perguntar à plateia o que isso significa antes de responder
  — é um bom momento didático.

## Bloco 4 — Metodologia (7 min)

- Reprodução do baseline e o que fechou ou não
- Escolha do alvo de replicação e por quê
- A replicação em si e as diferenças encontradas
- Os experimentos de melhoria, um por um, com a lógica de uma variável por vez
- O que **não** deu para fazer e por quê (features customizadas exigiriam C++
  embarcado; sem placa não há métrica de tempo nem RAM; emulador não funciona)

Este bloco é onde o critério "domínio" é julgado. Qualquer número no slide tem
que ter resposta para "de onde veio isso?".

## Bloco 5 — Resultados (5 min)

- A tabela comparativa final
- **O gráfico de Pareto** (acurácia × tamanho, escala log) — o slide central do
  trabalho
- Dois ou três espectrogramas de erro, explicados
- A matriz de confusão, com as confusões biologicamente esperadas apontadas

## Bloco 6 — Discussão crítica (4 min)

Aqui está a parte que diferencia o trabalho. Pontos a desenvolver:

**1. O ranking oficial premia soluções que violam a premissa da tarefa.**
As submissões de maior acurácia levam de 9 a 38 segundos para processar 3
segundos de áudio. Num dispositivo de campo movido a bateria, cujo propósito é
decidir em tempo real se vale gravar, isso é inviável — é mais de dez vezes mais
lento que tempo real. Elas otimizaram a métrica e abandonaram o problema.
A solução ranking #1 (Hai et al.) é a única do topo que respeita o orçamento.

**2. Nem todo ganho de acurácia custa o mesmo.** Augmentação de dados e
calibração de limiar melhoram o resultado sem custar nada no dispositivo.
Aumentar a rede melhora e custa. Um desafio sobre eficiência deveria distinguir
essas duas coisas de forma mais explícita.

**3. Há tensão entre as métricas e o objetivo ecológico.** A métrica é acurácia
num conjunto balanceado de 50 amostras por classe. Em campo, as classes são
extremamente desbalanceadas e o que importa é não perder detecções raras. Esses
objetivos não são a mesma coisa.

**4. O próprio framework reconhece suas limitações.** Os organizadores registram
que o firmware não usa o microfone real, apenas perfila o modelo sobre dados do
dataset. Então a tarefa mede *o custo* de rodar na borda, não ainda o
*funcionamento* na borda.

**5. Nossas limitações.** Avaliamos em validação e não no teste oculto; não
medimos tempo nem RAM; validação pequena; sem seed fixa.

Fechar com a opinião da dupla: a tarefa vale a pena? O caminho da bioacústica
embarcada é promissor ou está otimizando a coisa errada?

## Preparação

- [ ] Ensaiar com cronômetro, ao menos duas vezes
- [ ] Decidir quem apresenta cada bloco e ensaiar a transição
- [ ] Ter os espectrogramas em alta resolução
- [ ] Preparar respostas para as perguntas previsíveis:
  - "Vocês bateram o vencedor?" (resposta honesta: medimos em conjuntos
    diferentes, ver `07_Avaliacao.md`)
  - "Por que não testaram na placa?"
  - "Por que a acurácia do baseline é tão baixa?"
  - "O que é MAC?"
  - "Por que 11 classes e não 10 com limiar?"
- [ ] Levar backup dos slides em PDF

## Critério de conclusão

- Apresentação ensaiada dentro de 30 min
- Todo número nos slides tem origem rastreável aos nossos resultados
- Ambos da dupla sabem responder sobre qualquer bloco, não só o seu
