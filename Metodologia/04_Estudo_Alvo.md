# 04 — Escolha do Alvo da Replicação

**Status: CONCLUÍDO.** Relatórios lidos, triagem feita, alvo definido.

## Decisão

**Alvo principal: Guimarães & Falk (INRS) — *Lite-Perch*.**
Alvo secundário: Hai et al. (Wuhan/Tampere) — MobileNetV2-lite.

Isso **inverte** a recomendação inicial, que era replicar o ranking #1. O motivo é
replicabilidade, explicado abaixo.

## Relatórios baixados

Em `Referencias/`:

| Arquivo | Equipe | Papel no projeto |
|---|---|---|
| `guimaraes_task3.technical_report.pdf` | Guimarães & Falk (INRS) | **alvo principal** |
| `hai_task3.technical_report.pdf` | Hai et al. (Wuhan/Tampere) | alvo secundário, ranking #1 |
| `You_PKU_task3.technical_report.pdf` | You (PKU) | objeto de crítica |
| `Mannini_FBK_task3.technical_report.pdf` | Mannini et al. (FBK) | contexto |
| `Oguamanam_task3_technical_report.pdf` | Oguamanam et al. (2025) | experimento opcional E5 |

## Triagem de replicabilidade

### Hai et al. — MobileNetV2-lite (ranking #1)

| Item | Documentado? |
|---|---|
| Arquitetura camada por camada | **parcial** — só diagrama de blocos |
| Contagem de canais, fator de expansão, nº de blocos | **não** |
| Parâmetros de feature extraction | sim — frontend oficial inalterado |
| Otimizador, LR, épocas, batch | sim — Adam, 1e-3, 100 épocas (early stopping 8), batch 32 |
| Augmentação | vago — "SpecAugment-style... during model development" |
| Quantização | sim — int8 completo com calibração representativa |
| Diferença entre S1 / HardFT / stemB / DSCNN | **não** |

**Problema decisivo:** o ganho de acurácia vem de **destilação a partir de um pool
de 19 modelos professores** (T=2, λ=0,3, pesos hard/soft 0,3/0,7), cuja média
atinge ~79% de acurácia em validação. Os 19 professores são descritos apenas de
forma genérica ("diferentes resoluções de frontend, backbones convolucionais,
modelagem tempo-frequência, pooling, regularização e seeds"). **Nenhum é
especificado.** Replicar exigiria treinar 19 modelos adivinhando quais são.

Três itens ausentes na checklist → pelo critério que definimos, trocar de alvo.

### Guimarães & Falk — Lite-Perch

| Item | Documentado? |
|---|---|
| Arquitetura camada por camada | **sim, completa** |
| Parâmetros do frontend | **sim** — PCEN com s=0,145, α=0,8, δ=10, r=0,25 |
| Otimizador, LR, épocas, batch | **sim** — Adam, batch 16, 120 épocas, cosine com warmup linear de 5 épocas, LR de pico 1e-3 |
| Augmentação | **sim** — declarada como "no augmentation" |
| Parâmetros de destilação | **sim** — λ=0,5, T=3, ε=0,1, β=1 |
| **Tabela de ablação cumulativa** | **sim** — ver abaixo |

Arquitetura, conforme o relatório (81,5k parâmetros):

```
PCEN-mel 40 bandas, 50–12000 Hz, STFT janela 4096 / hop 512  →  40×133
  ↓
Conv2D 9×9, 32 canais, sem bias, inicializada como banco de filtros Gabor (STRF)
  ↓  (kernels de média removida e normalizados em L2, mas treináveis)
Módulo de frequência:
  ReLU → MaxPool(2,1) → Conv 3×3 (32→64) dilatação (2,1) → ReLU
       → MaxPool(2,1) → Conv 3×3 (64→64) dilatação (2,1) → ReLU
       → AdaptiveAvgPool2d(1, None)                      →  (B, 64, 133)
  ↓
Módulo temporal: 4 blocos residuais
  x ← x + ReLU(GroupNorm_8(PW(DepthwiseConv1d(x, kernel 7, groups 64, dilatação d))))
  com d ∈ {1, 2, 4, 8}   →  campo receptivo ≈ 1,9 s
  ↓
Temporal statistics pooling  →  vetor de 128 dim
  ↓
Dropout(0,05) → Linear(128,32) → ReLU → Linear(32,11)
```

## A tabela de ablação (o motivo da escolha)

Resultados em validação (549 clipes). **Cada linha acumula sobre a anterior:**

| # | Sistema | Acurácia | AUC | Params |
|---|---|---|---|---|
| — | Professor: Perch 2.0 (não implantável) | 0,8925 | 0,9925 | — |
| 0 | Baseline CNN (sem destilação) | 0,5628 | 0,8931 | 97k |
| 1 | + destilação de logits | 0,5974 | 0,9099 | 97k |
| 2 | + frontend PCEN | 0,6497 | 0,9296 | 97k |
| 3 | + *embedding hint* | 0,6952 | 0,9402 | 97k |
| 4 | + arquitetura nova | 0,7274 | 0,9459 | 81k |
| 5 | + dados externos (XC + TAU) | 0,7650 | 0,9539 | 81k |

Isso é o que torna o relatório o alvo certo: **temos seis pontos de verificação
intermediários**, não apenas um número final. Podemos replicar linha por linha e
saber exatamente onde divergimos.

Contribuição de cada componente, isoladamente:

| Componente | Ganho |
|---|---|
| Destilação de logits | +3,5 pontos |
| Frontend PCEN | +5,2 pontos |
| Embedding hint | +4,6 pontos |
| Arquitetura nova | +3,2 pontos (e **menos** parâmetros: 97k → 81k) |
| Dados externos | +3,8 pontos |

## O que é viável para nós, e o que não é

| Componente | Viável? | Por quê |
|---|---|---|
| Baseline (linha 0) | sim | é o nosso passo 03 |
| Frontend PCEN | sim | fórmula e parâmetros dados; é só processamento de sinal |
| Arquitetura nova | sim | totalmente especificada |
| Destilação de logits | **provavelmente** | Perch 2.0 é público; cachear embeddings de 2.750 clipes é rápido na RTX 3050 |
| Embedding hint | provavelmente | mesma condição acima |
| Dados externos (86,3k clipes do Xeno-canto + 10k do TAU) | **não** | volume de download e processamento fora do escopo de um semestre |

Alvo realista: **linha 4 (0,7274 de acurácia)**, não a linha 5.

## A lacuna que encontramos no relatório deles

Na tabela de ablação, **a destilação está presente em todas as linhas de 1 a 5.**
Os autores nunca mediram PCEN nem a arquitetura nova *sem* professor.

Isso é uma pergunta aberta e barata de responder:

> Quanto do ganho do Lite-Perch se obtém sem professor nenhum — só com PCEN e
> com a arquitetura?

Se a maior parte vier do frontend e da arquitetura, a conclusão é relevante:
ganho de 10+ pontos sem precisar rodar um modelo de fundação para gerar rótulos.
Se vier do professor, caracterizamos que a destilação é indispensável. Os dois
desfechos são resultado.

Essa é a nossa contribuição original, e ela cabe no escopo. Detalhamento em
`05_Replicacao.md`.

## Por que isso também resolve nossa situação com a placa

Última seção da conclusão do relatório deles:

> "A natural next step is to close the remaining embedded-consistency gap by
> replacing the firmware's integer log-mel front-end with the fixed-point PCEN
> implementation and measuring performance on the target hardware."

Ou seja: **eles também não implementaram o PCEN no alvo embarcado.** É por isso
que a submissão deles aparece na tabela oficial sem RAM e sem tempo de inferência.

Estamos exatamente na mesma posição que uma submissão oficial do desafio, pelo
mesmo motivo técnico, e eles registram isso como trabalho futuro. Isso fortalece
muito nossa justificativa na apresentação.

## Para a crítica: You (PKU) e Mannini et al.

Entram no trabalho como objeto de análise, não de replicação. As submissões do
PKU atingem a maior acurácia (0,7745) com 4,2 MB de modelo, 2,8 MB de RAM e 9 a
38 segundos de inferência. Vale ler os relatórios para saber *o que* fizeram
antes de criticar o trade-off — crítica informada, não preguiçosa.

## Para o experimento opcional E5

`Oguamanam_task3_technical_report.pdf` (2025) — abordagem de fluxo espectral.
Ver `06_Melhorias.md`.

## Leitura de contexto obrigatória

Carmantini et al., *Bioacoustics on Tiny Hardware at the BioDCASE 2025
Challenge*, DCASE 2025 Workshop, pp. 80–84. Artigo dos organizadores sobre a
edição anterior: motivação ecológica bem referenciada (autonomia de ARUs, custo
de bateria, invasividade, *surveillance creep*, resíduo eletrônico) e resumo das
técnicas dos participantes de 2025. É a base do bloco 1 da apresentação.
