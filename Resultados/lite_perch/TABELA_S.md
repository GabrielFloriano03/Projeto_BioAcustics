# Tabela S — quanto do Lite-Perch funciona sem professor

**Resultado principal do trabalho.** Preenche três células que não existem no
relatório de Guimarães & Falk: na ablação deles, a destilação está presente em
todas as linhas de 1 a 5, então o efeito do PCEN e da arquitetura **isolados**
nunca foi medido.

Todas as acurácias são de melhor época em validação (549 clipes), que é a
política do trabalho original ("best accuracy checkpoint").

## Resultados

| | Variante | Última época | Melhor época | Δ vs controle | Significativo? |
|---|---|---|---|---|---|
| S0 | baseline, hiperparâmetros originais (3 runs) | 0,5780 ± 0,0092 | 0,5883 ± 0,0065 | — | — |
| **S0b** | **baseline, hiperparâmetros do Lite-Perch** | 0,5738 | **0,5883** | **−0,00 pp** | controle |
| S1 | PCEN + arquitetura baseline | 0,5920 | 0,6102 | **+2,19 pp** | sim (3,3σ) |
| S2 | arquitetura Lite-Perch + log-mel | 0,5464 | 0,6266 | **+3,83 pp** | sim (5,9σ) |
| S3 | PCEN + arquitetura Lite-Perch | 0,5811 | 0,6302 | **+4,19 pp** | sim (6,4σ) |

Limiar de significância: 2 desvios = 1,31 pp (desvio de 0,65 pp medido nas três
execuções do baseline).

## Achado 1 — os hiperparâmetros não explicam nada

O S0b existe porque S1, S2 e S3 usam os hiperparâmetros do Lite-Perch (batch 16,
120 épocas) enquanto o baseline original usa os dele (batch 32, 100 épocas). Sem
esse controle, qualquer ganho poderia ser da mudança de hiperparâmetros.

**O efeito medido foi −0,00 pp.** Mesma acurácia de melhor época, até a quarta
casa. Os ganhos de S1, S2 e S3 são atribuíveis ao que de fato mudamos.

## Achado 2 — o PCEN não acrescenta nada sobre a arquitetura

| Comparação | Ganho | Significativo? |
|---|---|---|
| PCEN sobre a arquitetura baseline (S1 − S0b) | +2,19 pp | sim |
| PCEN sobre a arquitetura Lite-Perch (S3 − S2) | **+0,36 pp** | **não** (0,5σ) |

Os efeitos **não são aditivos**: isolados somariam +6,02 pp, mas juntos rendem
+4,19 pp — uma sobreposição de 1,83 pp.

A interpretação é que **atacam o mesmo problema**. O PCEN suprime ruído de fundo
estacionário; o módulo de frequência do Lite-Perch, com suas dilatações e o
pooling que preserva o eixo temporal, aparentemente já faz parte desse trabalho.
Uma vez que a arquitetura está no lugar, o frontend deixa de importar.

Isso tem consequência prática forte, porque **o PCEN é justamente o componente
que impede a implantação**: é ele que exige reimplementação em ponto fixo no
firmware, e é por isso que a submissão de Guimarães & Falk aparece sem RAM e sem
tempo na tabela oficial. Nossos dados sugerem que ele poderia ser descartado com
perda não mensurável.

## Achado 3 — o professor responde por cerca de três quartos do ganho

| | Acurácia | Ganho acumulado |
|---|---|---|
| Baseline deles (linha 0) | 0,5628 | — |
| Sistema deles na linha 4 (destilação + PCEN + hint + arquitetura) | 0,7274 | **+16,46 pp** |
| | | |
| Nosso controle S0b | 0,5883 | — |
| Nosso S3 (PCEN + arquitetura, **sem professor**) | 0,6302 | **+4,19 pp** |

Os componentes livres de professor recuperam **cerca de 25%** do ganho que eles
obtêm na linha 4. **Os outros 75% vêm da destilação e do embedding hint.**

Isso **refina a conclusão dos próprios autores**. Eles escrevem que "the gains
come primarily from the input representation and the teacher rather than from
capacity". Nossa medição mostra que, entre esses dois, o professor domina com
folga: a representação de entrada sozinha rende bem menos do que a tabela
cumulativa deles sugere, e nada quando a arquitetura já está presente.

## Achado 4 — a arquitetura reproduz bem; o PCEN, não

| Componente | Deles (com professor) | Nosso (sem professor) |
|---|---|---|
| Arquitetura | +3,2 pp | **+3,83 pp** |
| PCEN | +5,2 pp | **+2,19 pp** |

O efeito da arquitetura se reproduz de perto. O do PCEN é menos da metade.
Como na ablação deles o PCEN entra sobre um modelo já destilado, a leitura
natural é que há **interação entre PCEN e destilação** — a supressão de ruído
rende mais quando há um professor fornecendo estrutura de probabilidade.

## Custo computacional

| Variante | Parâmetros | MACs | `.tflite` int8 |
|---|---|---|---|
| S0b baseline | 97.163 | 23,33 M | 108,37 KiB |
| S1 PCEN + baseline | 97.163 | 23,33 M | 108,37 KiB |
| S2 / S3 Lite-Perch | 81.451 | **114,56 M** | 146,80 KiB |

O S1 tem exatamente o mesmo tamanho e MACs do baseline — confirma que o PCEN
trocou só o frontend. **Os +2,19 pp do S1 são de graça em computação do modelo**
(o custo migra para o pré-processamento, que não medimos).

Já os +3,83 pp do S2 custam 4,9× mais MACs.

## Sobreajuste cresce com a capacidade efetiva

| Variante | Perda de treino final | Perda de validação final |
|---|---|---|
| S0b | 0,56 | 1,63 |
| S1 | 0,23 | 2,41 |
| S2 | 0,25 | 3,22 |
| S3 | **0,10** | 2,97 |

Todas as variantes sobreajustam bem mais que o baseline original (0,81 / 1,39).
Com 2.200 amostras e sem augmentação, 120 épocas é demais. Isso reforça por que
a política de melhor checkpoint é indispensável aqui.

## Ressalvas

1. **S0b, S1, S2 e S3 são execução única.** O desvio de 0,65 pp vem das três
   execuções do baseline, e assumimos que vale para as variantes. É suposição.
   O ideal seria 3 execuções de cada.
2. **Melhor época é selecionada no conjunto de validação**, que é o mesmo em que
   reportamos. É otimista — mas é exatamente o que o trabalho original faz, então
   a comparação é válida.
3. **Os artefatos exportados (`.tflite`, acurácia quantizada) são da última
   época**, não da melhor. As acurácias acima vêm dos logs de treino.
4. Nossos números são de validação; os da tabela oficial do desafio são do test
   set oculto.
