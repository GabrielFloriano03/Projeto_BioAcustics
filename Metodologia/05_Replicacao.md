# 05 — Replicar o Lite-Perch

## Objetivo

Replicar o sistema de Guimarães & Falk seguindo a tabela de ablação deles, e
acrescentar a coluna que eles não mediram: **o desempenho sem professor.**

## Pré-requisitos

- `03_Baseline.md` concluído (a linha 0 da ablação é o nosso baseline)
- `04_Estudo_Alvo.md` lido

## Estratégia: replicar por etapas, não de uma vez

A ablação deles é cumulativa. Vamos replicar na mesma ordem, validando cada
etapa contra o número publicado antes de seguir. Se a etapa N divergir, o
problema está na etapa N — não em cinco coisas ao mesmo tempo.

| Etapa | O que adicionar | Alvo deles | Nosso |
|---|---|---|---|
| R0 | baseline (passo 03) | 0,5628 / 0,8931 | |
| R1 | destilação de logits | 0,5974 / 0,9099 | |
| R2 | + frontend PCEN | 0,6497 / 0,9296 | |
| R3 | + embedding hint | 0,6952 / 0,9402 | |
| R4 | + arquitetura Lite-Perch | 0,7274 / 0,9459 | |
| R5 | + dados externos | 0,7650 / 0,9539 | fora de escopo |

## A coluna que eles não publicaram

Em paralelo, rodar as mesmas mudanças **sem destilação**:

| Etapa | O que | Deles | Nosso |
|---|---|---|---|
| S0 | baseline | 0,5628 | |
| S1 | baseline + PCEN, sem professor | **não medido** | |
| S2 | arquitetura Lite-Perch, sem professor | **não medido** | |
| S3 | PCEN + arquitetura, sem professor | **não medido** | |

Essa é a contribuição original do trabalho. As três células "não medido" são a
lacuna no relatório deles — em todas as linhas 1 a 5 da ablação, a destilação
está presente.

**Começar por S1 e S3.** São baratas (não precisam do Perch), respondem a
pergunta original, e se renderem bem o projeto já tem resultado próprio mesmo
que a parte de destilação não saia.

## Passos

### 1. Implementar o frontend PCEN

Substitui a compressão logarítmica do log-mel. Fórmula do relatório:

```
PCEN(t,f) = ( E(t,f) / (ε + M(t,f))^α + δ )^r − δ^r

M(t,f) = (1−s)·M(t−1,f) + s·E(t,f)      (filtro IIR de primeira ordem)
```

Parâmetros: **s = 0,145 · α = 0,8 · δ = 10 · r = 0,25**.
Saída normalizada min–max por clipe para [0,1].

Mel: **40 bandas, 50–12000 Hz**, STFT com janela 4096 e hop 512 a 24 kHz,
resultando em 40×133.

Atenção a duas diferenças em relação ao baseline oficial:

| | Baseline | Lite-Perch |
|---|---|---|
| Faixa mel | 125–7500 Hz | **50–12000 Hz** |
| Compressão | log | **PCEN** |

A faixa mel é configurável via `config.yaml`. O PCEN exige código novo no
`feature_handler.py` — **só no host**, ver a ressalva no fim deste arquivo.

### 2. Implementar a arquitetura

Criar `pipeline_pytorch/model_lite_perch.py`, herdando de `ModelBase`.
Arquitetura completa em `04_Estudo_Alvo.md`. Pontos de atenção:

- A Conv2D 9×9 inicial é **inicializada com filtros de Gabor** (envelope
  gaussiano modulado por senoide orientada, varrendo escalas espectrais e taxas
  temporais), com kernels de média removida e normalizados em L2, mas
  **treináveis**. Não é uma conv comum com init aleatória.
- As dilatações do módulo de frequência são **só na frequência**: `(2,1)`.
- O módulo temporal preserva os 133 frames até o pooling final.
- Dilatações temporais `{1,2,4,8}` dão campo receptivo de ~1,9 s.
- Alvo de contagem: **81,5k parâmetros**. Use isso como critério de acerto.

### 3. Treinar com os hiperparâmetros deles

| Item | Valor |
|---|---|
| Otimizador | Adam |
| Batch size | 16 |
| Épocas | 120 |
| Schedule | cosine com warmup linear de 5 épocas |
| LR de pico | 1e-3 |
| Augmentação | nenhuma |
| Checkpoint | melhor acurácia (não a última época) |

Note que diferem do baseline (batch 32, 100 épocas, sem schedule).

### 4. Se for fazer a destilação

Professor: **Perch 2.0** (backbone EfficientNet-B3), congelado. Procedimento:

1. Reamostrar os clipes de 24 para **32 kHz** (taxa do Perch)
2. Calcular e **cachear offline** o embedding de 1536 dim e os logits de uma
   cabeça linear de 11 classes treinada nos nossos rótulos
3. Treinar o estudante com três objetivos:

```
L = λ·T²·KL( σ(z_t/T) ‖ σ(z_s/T) )          ← destilação de logits
  + (1−λ)·CE_ε( z_s, y )                     ← cross-entropy com label smoothing
  + β·[ ‖g(h) − ẽ‖²  +  (1 − cos(g(h), ẽ)) ] ← embedding hint
```

Parâmetros: **λ = 0,5 · T = 3 · ε = 0,1 · β = 1**.
`h` = features de 128 dim do estudante antes da cabeça; `g` = `Linear(128,1536)`
usado **só no treino** e descartado na inferência; `ẽ` = embedding do professor.

Cachear os embeddings de 2.750 clipes é rápido na RTX 3050. O custo real é
instalar e rodar o Perch 2.0 — tratar como etapa de risco e fazer depois de S1 e S3.

### 5. Quantizar e verificar implantabilidade

```bash
python compile_embedded_src_code.py
```

Alvo: ~153 KiB em int8 estático, retendo 0,740 / 0,952 segundo o relatório (a
versão float era 0,765 / 0,954 — ou seja, a quantização custou ~2,5 pontos).

### 6. Testar o pacote

```bash
python submission/submission_test.py
```

Roda inferência sobre os WAVs de `submission/test_wav_files/`, um por classe.

## Critério de conclusão

- Tabela R preenchida até R4 (ou até onde chegarmos, com motivo registrado)
- Tabela S preenchida — **esta é a prioritária**
- Contagem de parâmetros perto de 81,5k
- Modelo compila para o alvo embarcado
- Sabemos explicar cada divergência em relação aos números publicados

## Riscos e observações

- **O PCEN não é implantável sem escrever C++ embarcado.** Os próprios autores
  reconhecem: *"A natural next step is to close the remaining embedded-consistency
  gap by replacing the firmware's integer log-mel front-end with the fixed-point
  PCEN implementation"*. É por isso que a submissão deles consta sem RAM e sem
  tempo na tabela oficial. Nossa replicação herda a mesma limitação, pelo mesmo
  motivo — e isso é defensável, porque é a situação de uma submissão oficial real.

- **Contagem de parâmetros é o melhor critério de acerto da arquitetura.** 81,5k é
  determinístico. Se nosso número divergir muito, a arquitetura está errada,
  independentemente da acurácia obtida.

- **O baseline deles (97k params) não é idêntico ao do repositório.** A linha 0 da
  ablação reporta 0,5628 / 0,8931 com 97k parâmetros; o README oficial reporta
  0,5628 / 0,8923 para o *embedding model* de 111,4 KB. Os números de acurácia
  batem, os de AUC divergem na terceira casa. Vale confirmar ao reproduzir qual
  variante do baseline é a referência.

- **Validação tem 549 clipes** (o relatório deles informa). Isso confirma 11
  classes × 50 menos uma amostra. Diferenças de 1 a 2 pontos não são
  significativas nesse tamanho.

- **Não comparar nossos números com a tabela oficial de resultados.** O relatório
  deles reporta 0,765 em validação; a tabela oficial do desafio dá 0,7709 para a
  FreqTimeNet no test set oculto. Conjuntos diferentes.

- **Eles declaram que augmentação pesada não ajudou**, junto com cabeças
  recorrentes e módulos temporais mais profundos. Isso contradiz o achado de
  Londono em 2025 (+3,5 pontos com pitch shift e ruído). Ver `06_Melhorias.md`.
