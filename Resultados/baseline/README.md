# Resultados — Reprodução do baseline (passo 03)

Execução 1 de 3. Ambiente: WSL Ubuntu 24.04, Python 3.12.3, torch 2.14.1+cu130,
GPU RTX 3050. Framework `BioDCASE-Tiny-2026` sem modificações, `config.yaml`
original exceto `root_path` e `skip_deployment_flag`.

## Comparação com os números oficiais

| Métrica | Oficial | Nosso (run 1) | Diferença |
|---|---|---|---|
| Acurácia top-1 (float) | 0,5647 | **0,5792** | +1,45 pp |
| ROC AUC (float) | 0,8921 | **0,8943** | +0,0022 |
| Tamanho do modelo PyTorch (`.pth`) | 393.109 B | **393.237 B** | +128 B (+0,03%) |
| Acurácia top-1 (quantizado int8) | 0,5628 | **0,5756** | +1,28 pp |
| ROC AUC (quantizado) | 0,8923 | **0,8941** | +0,0018 |
| Tamanho quantizado (`.tflite`) | 111.408 B | **110.968 B** | −440 B (−0,4%) |
| **MACs** | **23.326.923** | **23.326.923** | **exato** |
| Parâmetros | — | 97.163 | — |
| Tempo de inferência no ESP32-S3 | 1.890,13 ms | n/d | sem placa |
| Pico de RAM no ESP32-S3 | 202.540 B | n/d | sem placa |

**O baseline está reproduzido.** As diferenças de acurácia (1,3 a 1,5 ponto
percentual) estão dentro do esperado: o `config.yaml` do framework PyTorch não
fixa seed, então variação entre execuções é normal. Os tamanhos de modelo, que
são determinísticos, batem com margem inferior a 0,5%.

## O que a tabela oficial do README significa

A nomenclatura do README dos organizadores confundia; a execução esclareceu:

| Termo no README | O que é de fato |
|---|---|
| "Inference Model", 393.109 B | o modelo PyTorch `.pth` |
| "Embedding Model", 111.408 B | o `.tflite` após quantização int8 |

O `.tflite` antes da quantização tinha 394.721 B (385,47 KiB) nesta execução,
mas **o pipeline o sobrescreve** com a versão quantizada — o próprio código
avisa (`model will be overwritten!`) e tem um `TODO` para corrigir isso. Para
guardar as duas versões é preciso copiar o arquivo entre as etapas.

## Efeito da quantização

| | Antes | Depois | Variação |
|---|---|---|---|
| Tamanho | 394.721 B | 110.968 B | **3,6× menor** |
| Acurácia | 0,5792 | 0,5756 | −0,36 pp |
| ROC AUC | 0,8943 | 0,8941 | −0,0002 |

Reduzir 3,6× o modelo custou 0,36 ponto de acurácia. É um argumento forte para
a apresentação: nesta tarefa, quantização int8 é praticamente gratuita.

## Observação: o baseline sobreajusta

| Época | Train loss | Val loss | Val acc |
|---|---|---|---|
| 40 | 1,2951 | 1,3969 | 0,5428 |
| 92 | 0,8769 | 1,3311 | 0,5938 |
| 99 | 0,8334 | 1,3870 | 0,5537 |

A perda de treino continua caindo (1,30 → 0,83) enquanto a de validação estaciona
em torno de 1,33–1,39 a partir da época ~90. Melhor acurácia de validação vista
durante o treino: **0,5956**, contra 0,5792 no teste final — ou seja, o pipeline
exporta a última época, não a melhor.

Dois pontos que isso levanta:

1. **Guimarães & Falk exportam o melhor checkpoint**, não o último ("best
   accuracy checkpoint"). Só isso já valeria cerca de 1,6 ponto aqui.
2. Com 200 amostras por classe e sobreajuste visível, regularização e augmentação
   têm espaço — embora Guimarães & Falk relatem que augmentação pesada não
   ajudou no caso deles.

## MACs: confirmação exata

O pipeline não imprime MACs, mas o `ModelBase` tem `count_operations()`, que usa
`torchinfo`. Calculados com `scripts/contar_macs.py`:

```
parametros     : 97,163
MACs           : 23,326,923
tamanho float32: 388,652 bytes
```

**23.326.923 MACs — idêntico ao número oficial, dígito por dígito.** Sendo uma
métrica determinística, essa igualdade é a confirmação mais forte de que
replicamos a arquitetura exata, mais convincente que a acurácia.

Os 97.163 parâmetros também batem com os "97k" que Guimarães & Falk reportam na
linha 0 da ablação deles — ou seja, partimos do mesmo baseline que eles.

### Arquitetura do baseline

```
Conv2d(1→32, k3) → ReLU → MaxPool2
Conv2d(32→64, k3) → ReLU → MaxPool4
Conv2d(64→128, k3) → ReLU
AdaptiveAvgPool2d(1,1)
Flatten → Dropout(0,05) → Linear(128→32) → ReLU → Linear(32→11)
```

Distribuição dos parâmetros: a terceira convolução sozinha tem 73.856 (76% do
total) e a segunda 18.496 (19%). O classificador inteiro tem 4.491 (4,6%).
Ou seja, **o peso está nas convoluções, não na cabeça densa** — o que contraria
a suposição que havíamos feito em `03_Baseline.md` ao comparar os tamanhos de
393 KB e 111 KB. Aquela diferença era float32 contra int8 quantizado, não
camadas distintas.

## Arquivos

| Arquivo | Conteúdo |
|---|---|
| `log_treino_run1.txt` | log completo das 100 épocas |
| `cm_Baseline.png` | matriz de confusão gerada pelo framework |
| `config_usado.yaml` | config exato desta execução |
| `label_dict.yaml` | mapeamento classe → índice |

---

# Três execuções: média, desvio e o limiar de ruído

| Run | Acc float | AUC float | Acc int8 | AUC int8 |
|---|---|---|---|---|
| 1 | 0,5792 | 0,8943 | 0,5756 | 0,8941 |
| 2 | 0,5865 | 0,8962 | 0,5756 | 0,8960 |
| 3 | 0,5683 | 0,8892 | 0,5592 | 0,8887 |

| Métrica | Média | Desvio | Mín | Máx | Oficial | Distância |
|---|---|---|---|---|---|---|
| Acurácia float | 0,5780 | 0,0092 | 0,5683 | 0,5865 | 0,5647 | −1,45 desvios |
| ROC AUC float | 0,8932 | 0,0036 | 0,8892 | 0,8962 | 0,8921 | −0,31 desvios |
| Acurácia int8 | 0,5701 | 0,0095 | 0,5592 | 0,5756 | 0,5628 | −0,77 desvios |
| ROC AUC int8 | 0,8929 | 0,0038 | 0,8887 | 0,8960 | 0,8923 | −0,17 desvios |

Os quatro valores oficiais caem dentro de 1,5 desvio da nossa média, três deles
dentro de 0,8. **A reprodução está confirmada estatisticamente**, não apenas por
proximidade de um número.

Tamanhos idênticos nas três execuções — 393.237 B e 110.968 B — como esperado de
métricas determinísticas.

## O limiar de ruído (resultado metodológico)

| | |
|---|---|
| Desvio da acurácia entre execuções | **0,92 pp** |
| Amplitude observada em 3 execuções | 1,82 pp |
| Diferença mínima para 2 desvios | **1,83 pp** |

**Consequência direta para o resto do projeto: uma melhoria abaixo de ~1,8 ponto
percentual não é distinguível de ruído com uma única execução.** Essa é a régua
contra a qual todos os nossos experimentos devem ser lidos, e ela precisa
aparecer na apresentação — é o que separa resultado de flutuação.

Nota tranquilizadora: os ganhos que Guimarães & Falk reportam por componente
(+3,5 destilação, +5,2 PCEN, +4,6 embedding hint, +3,2 arquitetura, +3,8 dados
externos) estão todos acima desse limiar. Se os efeitos existirem no nosso
setup, conseguiremos medi-los.

## Próximo

Implementar o frontend PCEN e a arquitetura Lite-Perch (`05_Replicacao.md`),
priorizando a tabela S — PCEN e arquitetura sem professor.

---

# Matriz de confusão — leitura (run 1)

## Acurácia por classe

| Classe | Acertos | % |
|---|---|---|
| Background | 47/50 | 94% |
| Tawny Owl | 39/50 | 78% |
| Mallard | 34/50 | 68% |
| Eurasian Blackcap | 30/50 | 60% |
| Great Spotted Woodpecker | 27/50 | 54% |
| Eurasian Blue Tit | 26/50 | 52% |
| Common Chaffinch | 25/50 | 50% |
| Great Tit | 24/49 | 49% |
| Common Chiffchaff | 24/50 | 48% |
| Eurasian Blackbird | 22/50 | 44% |
| Song Thrush | 20/50 | 40% |

## Hipóteses do passo 08: o que os dados disseram

| Hipótese | Veredito | Evidência |
|---|---|---|
| Blue Tit e Great Tit se confundem (ambos Paridae) | **confirmada** | Great Tit → Blue Tit = 12, a maior confusão isolada da matriz |
| Tawny Owl é distinta por vocalizar em frequência baixa | **confirmada** | 78%, segunda melhor classe |
| Blackbird e Song Thrush se confundem (ambos *Turdus*) | **fraca** | só 4 e 1 casos; existe, mas não é das principais |
| Mallard se confunde com Background (vocalização de banda larga) | **fraca** | Mallard → Background = 4 |
| Great Spotted Woodpecker é acusticamente muito diferente (*drumming*) | **refutada** | ver abaixo |

## O achado principal: duas classes funcionam como atratoras de erro

**Great Spotted Woodpecker** recebe erros de quase todas as outras classes —
9 do Chiffchaff, 7 do Blue Tit, 7 do Blackcap, 6 do Song Thrush, entre outros.
Ela não é uma classe distinta que o modelo isola; é para onde ele manda o que
não reconhece.

Isso **contradiz a hipótese** que havíamos levantado, de que o *drumming*
percussivo a tornaria facilmente separável. A inspeção do espectrograma já tinha
dado o primeiro sinal: a amostra que visualizamos era uma vocalização tonal, não
percussão. A matriz confirma.

**Eurasian Blue Tit** é a segunda atratora: 12 do Great Tit, 8 do Blackbird,
6 do Chaffinch, 5 do Chiffchaff, 4 do Blackcap.

## Interpretação

O modelo distingue bem **ave de não-ave**: Background acerta 94%. O que ele não
resolve é **qual espécie**. Combinado com o ROC AUC de 0,894 contra acurácia de
0,579, o quadro é de um modelo que ordena razoavelmente as classes mas erra o
`argmax`, despejando a incerteza em duas classes atratoras.

Isso sustenta duas linhas do plano:

1. **E1 (calibração de limiar por classe)** ganha força: se o erro se concentra
   em atratores, limiares por classe devem recuperar parte dele sem custo
   computacional no dispositivo.
2. **PCEN** ataca a causa provável. As classes atratoras são as de espectrograma
   mais ruidoso, e o PCEN existe para suprimir fundo estacionário.
