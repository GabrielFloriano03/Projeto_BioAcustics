# Ponto de retomada — 19/11/2026

Estado ao final da sessão. Nada rodando, árvore limpa, tudo commitado.

## Onde paramos

| Passo | Situação |
|---|---|
| 01 Ambiente | **feito** — WSL Ubuntu 24.04 |
| 02 Dados | **feito** — 2.749 WAVs, 11 espectrogramas gerados |
| 03 Baseline | **feito** — reproduzido em 3 execuções, MACs exatos |
| 04 Alvo | **feito** — Lite-Perch (Guimarães & Falk) |
| 05 Replicação | **próximo** |
| 06–09 | não iniciados |

Baseline reproduzido: acurácia 0,5780 ± 0,0092 (oficial 0,5647) · ROC AUC
0,8932 ± 0,0036 (oficial 0,8921) · MACs 23.326.923 (idêntico) · 97.163
parâmetros · `.tflite` int8 de 110.968 B (oficial 111.408 B).

**Régua de ruído medida: desvio de 0,92 pp entre execuções, logo melhorias
abaixo de ~1,8 pp não são distinguíveis de flutuação com uma execução só.**

## Ambiente (já montado, não precisa refazer)

```
distro WSL   Ubuntu-24.04              wsl -d Ubuntu-24.04 -u root
framework    /root/biodcase/BioDCASE-Tiny-2026
venv         <framework>/.venv/bin/python     (Python 3.12.3)
dataset      symlink <framework>/Dados -> /mnt/c/.../BioAcustica/Dados
torch        2.14.1+cu130, CUDA ativo na RTX 3050
config       root_path './Dados', skip_deployment_flag True
```

Conferir o ambiente a qualquer momento:

```bash
wsl -d Ubuntu-24.04 -u root -- bash "/mnt/c/Users/gabri/Desktop/Pucrs/9 - Semestre/BioAcustica/Projeto_BioAcustics/scripts/setup_wsl.sh"
```

## Próxima tarefa: passo 05, tabela S

A contribuição original do trabalho. Na ablação de Guimarães & Falk, a
destilação está presente em **todas** as linhas de 1 a 5 — eles nunca mediram
PCEN nem a arquitetura nova sem professor. É essa lacuna que vamos preencher.

| Etapa | O que | Deles | Nosso |
|---|---|---|---|
| S0 | baseline | 0,5628 | **0,5780 ± 0,0092** |
| S1 | baseline + PCEN, sem professor | não medido | |
| S2 | arquitetura Lite-Perch, sem professor | não medido | |
| S3 | PCEN + arquitetura, sem professor | não medido | |

Ordem recomendada: **S2 primeiro** (só código de modelo, sem mexer em features),
depois S1, depois S3.

### 1. Implementar a arquitetura (S2)

Criar `pipeline_pytorch/model_lite_perch.py` herdando de `ModelBase`,
implementando `define_network_structure()` e `forward()`. Arquitetura completa
em `Metodologia/04_Estudo_Alvo.md`. Resumo:

```
Conv2D 9x9, 32 canais, sem bias, init Gabor (STRF), treinavel
  -> ReLU -> MaxPool(2,1) -> Conv 3x3 (32->64) dilatacao (2,1) -> ReLU
  -> MaxPool(2,1) -> Conv 3x3 (64->64) dilatacao (2,1) -> ReLU
  -> AdaptiveAvgPool2d(1, None)                       -> (B, 64, 133)
  -> 4 blocos residuais:
       x <- x + ReLU(GroupNorm_8(PW(DWConv1d(x, k=7, groups=64, dil=d))))
       d em {1, 2, 4, 8}
  -> temporal statistics pooling -> 128 dim
  -> Dropout(0,05) -> Linear(128,32) -> ReLU -> Linear(32,11)
```

**Critério de acerto: 81,5k parâmetros.** Conferir com:

```bash
wsl -d Ubuntu-24.04 -u root -- /root/biodcase/BioDCASE-Tiny-2026/.venv/bin/python \
  "/mnt/c/.../Projeto_BioAcustics/scripts/contar_macs.py" \
  /root/biodcase/BioDCASE-Tiny-2026 pipeline_pytorch.model_lite_perch LitePerch
```

Apontar o `config.yaml` para a classe nova:

```yaml
pytorch_framework:
  model:
    module: pipeline_pytorch.model_lite_perch
    attr: LitePerch
```

Hiperparâmetros deles (diferem do baseline): Adam, **batch 16**, **120 épocas**,
cosine com warmup linear de 5 épocas, LR de pico 1e-3, **sem augmentação**,
**checkpoint de melhor acurácia** (o framework exporta a última época — ver
ressalva abaixo).

### 2. Implementar o PCEN (S1)

Substitui a compressão logarítmica no `feature_handler.py`:

```
PCEN(t,f) = ( E(t,f) / (eps + M(t,f))^alpha + delta )^r - delta^r
M(t,f)    = (1-s)*M(t-1,f) + s*E(t,f)
```

Parâmetros: s=0,145 · alpha=0,8 · delta=10 · r=0,25. Saída normalizada min-max
por clipe para [0,1]. Mel de **40 bandas, 50-12000 Hz** (o baseline usa
125-7500 Hz), STFT janela 4096 / hop 512.

**Trocar o `cache_id`** no `config.yaml` ao mudar features, senão o cache antigo
é reaproveitado silenciosamente.

### 3. Rodar S3 e consolidar

## Pendências e ressalvas anotadas

- **O pipeline exporta a última época, não a melhor.** Na run 1, a melhor
  acurácia de validação durante o treino foi 0,5956 contra 0,5792 no final —
  cerca de 1,6 ponto perdido. Guimarães & Falk exportam o melhor checkpoint.
  Decidir se corrigimos isso (e, se sim, aplicar igualmente ao baseline, senão
  a comparação fica injusta).
- **O PCEN não é implantável sem escrever C++ embarcado.** Os próprios autores
  reconhecem e deixam como trabalho futuro — por isso a submissão deles aparece
  sem RAM e sem tempo na tabela oficial. Nossa replicação herda a limitação,
  pelo mesmo motivo, e isso é defensável.
- **O pipeline sobrescreve o `.tflite` não quantizado** com o quantizado. Para
  guardar as duas versões, copiar o arquivo entre as etapas.
- A hipótese do Great Spotted Woodpecker foi **refutada** (ver
  `Resultados/baseline/README.md`): não é classe distinta, é atratora de erro.

## Cronograma

Estamos ~3 dias à frente. Próximo marco é o **ponto de decisão de 26/11**: se a
tabela S não estiver pronta, cortar o E1 e ir direto para análise de erro e
slides. Ver `Metodologia/PLANO_2_SEMANAS.md`.
