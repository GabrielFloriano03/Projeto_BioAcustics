# 00 — Visão Geral do Projeto

## Objetivo

Reproduzir a Tarefa 3 do desafio BioDCASE 2026 (*Bioacoustics for Tiny Hardware*),
partindo do baseline oficial, replicando a solução melhor colocada e, a partir
dela, buscar melhorias.

## A tarefa

Classificar gravações de 3 segundos em **11 classes** (10 espécies de aves
europeias + ruído urbano de fundo) com um modelo que caiba nas restrições de um
microcontrolador ESP32-S3.

Classes do dataset:

| | |
|---|---|
| Background (ruído urbano) | Great Spotted Woodpecker |
| Common Chaffinch | Great Tit |
| Common Chiffchaff | Mallard |
| Eurasian Blackbird | Song Thrush |
| Eurasian Blackcap | Tawny Owl |
| Eurasian Blue Tit | |

## Números oficiais do baseline (a bater)

Avaliado no conjunto de validação, framework PyTorch:

| Métrica | Valor |
|---|---|
| Acurácia top-1 (inference model) | 0,5647 |
| ROC AUC | 0,8921 |
| Tamanho do modelo | 393.109 bytes |
| MACs | 23.326.923 |
| Tamanho do embedding model | 111.408 bytes |
| Tempo de setup (ESP32-S3) | 4,48 ms |
| Tempo de pré-processamento | 401,13 ms |
| Tempo do modelo | 1.484,52 ms |
| **Tempo total** | **1.890,13 ms** |
| **Pico de RAM** | **202.540 bytes** |

## Resultados oficiais do desafio (referência de comparação)

| # | Equipe | Solução | Acurácia | Modelo | RAM | Inferência |
|---|---|---|---|---|---|---|
| 1 | Hai et al. | MobileNetV2-lite S1 | 0,7382 | 78 KB | 96 KB | 664 ms |
| 2 | You (PKU) | TV8414 | 0,7545 | 294 KB | 2.817 KB | 9.652 ms |
| 5 | You (PKU) | TVLow8423 | 0,7636 | 894 KB | 2.874 KB | 28.462 ms |
| 8 | Guimarães & Falk | FreqTimeNet | 0,7709 | 157 KB | — | — |
| 9 | You (PKU) | CleanP14 | 0,7745 | 4.179 KB | — | — |
| 10 | Mannini et al. | WrenNet | 0,6600 | 4.755 KB | 264 KB | 4.461 ms |

Observação relevante para a discussão crítica: as submissões de maior acurácia
levam de 9 a 38 segundos para processar 3 segundos de áudio — mais de dez vezes
mais lento que tempo real, num dispositivo cuja função é decidir em campo com
bateria. A solução de ranking #1 é a única do topo que respeita o orçamento.

## Restrições que descobrimos e que condicionam o escopo

Levantadas na documentação oficial do repositório `BioDCASE-Tiny-2026`:

**1. Sem a placa física, não há métricas de hardware.**
Importante: isto **não** é falta de capacidade da nossa máquina (i7-13650HX,
15,7 GB de RAM, RTX 3050 de 6 GB — folgada para a tarefa). É que tempo de
inferência e pico de RAM são medidos por um profiler que roda dentro do
ESP32-S3 e reporta pela serial. É limitação de medição, não de computação.
O emulador QEMU não funciona — está registrado em `docs/todo.txt` dos próprios
organizadores: `emulator: quemu? -> does not work` (erro de leitura de PSRAM).
Consequência prática:

| Métrica | Mensurável sem a placa? |
|---|---|
| Acurácia top-1 | sim |
| ROC AUC | sim |
| Tamanho do modelo (.tflite) | sim |
| MACs | sim |
| Tempo de inferência | **não** — usar MACs como proxy |
| Pico de RAM | **não** |

Isso **não nos tira do desafio**. Os participantes nunca mediram tempo e RAM:
quem mediu foram os organizadores, rodando as submissões no hardware deles sobre
o test set oculto. O participante entrega um `.zip` com o modelo `.tflite`,
metadados em YAML e o relatório técnico. A placa serve para o participante
conferir antes se o modelo roda — é autoverificação opcional.

O próprio README afirma: *"You can also participate in the challenge if you do
not want to buy a Korvo-2 dev board"*. E na tabela oficial de 2026, duas
submissões (FreqTimeNet e CleanP14) aparecem sem RAM e sem tempo — foram
ranqueadas e apresentadas assim mesmo.

**Decisão do projeto: não compraremos a placa.** Compensações adotadas:

1. Usar **MACs** como eixo de custo computacional (é métrica oficial e mensurável
   localmente).
2. **Compilar** o firmware mesmo sem implantar. No framework, compilar
   (`compile_embedded_src_code.py`, via Docker) e implantar
   (`deploy_embedded_compiled_code.py`, precisa da serial) são comandos
   separados. Compilar valida a maior parte do risco de implantabilidade: operação
   não suportada pelo TFLite Micro ou modelo que não cabe na flash fazem a
   compilação falhar. Foi assim que uma equipe de 2025 descobriu que seu modelo
   convolucional-recorrente não era avaliável.
3. Estimar o tempo a partir dos MACs, com ressalva — ver `07_Avaliacao.md`.

Reforço encontrado nos relatórios: a submissão de Guimarães & Falk (ranking #8,
0,7709 de acurácia) **também não tem RAM nem tempo** na tabela oficial, porque
eles trocaram o frontend por PCEN e não implementaram a versão em ponto fixo no
firmware. Eles registram isso explicitamente como trabalho futuro. Estamos na
mesma posição de uma submissão oficial real, pelo mesmo motivo técnico.

**2. Features customizadas exigem implementação em C++ embarcado.**
Também em `docs/todo.txt`: *"until now only log mel spec features are the ones
that can be used without coding the embedded (just some config settings)"*.
O README reforça que uma feature nova precisa de versão numericamente
equivalente no alvo embarcado, e que isso "é um empreendimento não trivial".
Isso afeta diretamente a ideia de testar fluxo espectral — ver `06_Melhorias.md`.

**3. O conjunto de teste é oculto.**
No `config.yaml`, `test_folder: 'Validation'`. Toda avaliação nossa é sobre
validação (50 amostras por classe). Os números não são diretamente comparáveis
aos oficiais, que foram medidos no test set escondido — isso precisa ser dito
na apresentação.

**4. O framework não usa o microfone real.**
Mesmo com a placa, o firmware roda um profiler sobre dados do dataset, não
captura ao vivo. Está na seção "Limitations" do README.

## Sequência de passos

| Arquivo | Passo |
|---|---|
| `01_Ambiente.md` | Preparar ambiente de execução |
| `02_Dados.md` | Baixar e inspecionar o dataset |
| `03_Baseline.md` | Reproduzir o baseline oficial |
| `04_Estudo_Alvo.md` | **CONCLUÍDO** — alvo definido: Lite-Perch (Guimarães & Falk) |
| `05_Replicacao.md` | Replicar o Lite-Perch por etapas da ablação |
| `06_Melhorias.md` | Experimentos de melhoria |
| `07_Avaliacao.md` | Avaliação e tabela comparativa |
| `08_Analise_Erros.md` | Análise de erro |
| `09_Apresentacao.md` | Montar a apresentação de 30 min |

## Links

- Tarefa: https://biodcase.github.io/challenge2026/task3
- Resultados: https://biodcase.github.io/challenge2026/task3-results
- Framework: https://github.com/birdnet-team/BioDCASE-Tiny-2026
- Dataset: https://doi.org/10.5281/zenodo.19453065
