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

## Pendência

**MACs não foram medidos.** O pipeline não os imprime, apesar de constarem na
tabela oficial (23.326.923). Precisamos calcular por conta própria, com
`torchinfo` ou contagem manual, porque MACs é o nosso eixo de custo computacional
no lugar dos milissegundos (ver `07_Avaliacao.md`).

## Arquivos

| Arquivo | Conteúdo |
|---|---|
| `log_treino_run1.txt` | log completo das 100 épocas |
| `cm_Baseline.png` | matriz de confusão gerada pelo framework |
| `config_usado.yaml` | config exato desta execução |
| `label_dict.yaml` | mapeamento classe → índice |

## Próximo

Rodar mais 2 vezes para reportar média e desvio (sem seed fixa, uma execução só
não basta).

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
