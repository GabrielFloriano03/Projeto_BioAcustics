# Tabela S com protocolo fiel — execução 1

Reexecução das quatro variantes com cosine schedule (warmup linear de 5 épocas,
pico 1e-3) e exportação do melhor checkpoint, conforme o relatório de Guimarães
& Falk. Nada no framework foi modificado — ver `modelos/rodar_pipeline.py`.

**Repetições 2 e 3 em andamento.** Os números abaixo são de execução única e
ainda não sustentam conclusão isolada.

## O scheduler resolveu a instabilidade

Diferença entre a melhor época e a última:

| Variante | Sem scheduler | Com scheduler |
|---|---|---|
| S0b | +1,45 pp | +0,91 pp |
| S1 | +1,82 pp | +1,27 pp |
| **S2** | **+8,02 pp** | **+0,91 pp** |
| S3 | +4,91 pp | +3,10 pp |

A hipótese se confirmou: aqueles 8 pp de diferença no S2, que faziam a conclusão
inverter conforme a política de checkpoint, eram em larga medida **ausência de
decaimento da taxa de aprendizado**. Com o cosseno, melhor e última época
praticamente coincidem.

Isso também significa que **as duas correções eram o mesmo problema visto de
dois ângulos**, e não duas pendências independentes como eu vinha tratando.

## O scheduler melhorou quase tudo

| Variante | Sem | Com | Δ |
|---|---|---|---|
| S0b | 0,5883 | 0,6157 | +2,74 pp |
| S1 | 0,6102 | 0,6211 | +1,09 pp |
| S2 | 0,6266 | 0,6576 | +3,10 pp |
| S3 | 0,6302 | 0,6248 | −0,54 pp |

## Tabela S fiel

| | Variante | Melhor época | Δ vs controle |
|---|---|---|---|
| S0b | baseline + log-mel | 0,6157 (ep 75) | — |
| S1 | PCEN + arq. baseline | 0,6211 (ep 96) | **+0,54 pp** |
| S2 | arq. Lite-Perch + log-mel | **0,6576** (ep 99) | **+4,19 pp** |
| S3 | PCEN + arq. Lite-Perch | 0,6248 (ep 39) | +0,91 pp |
| | PCEN sobre a arquitetura (S3 − S2) | | **−3,28 pp** |

## O que mudou em relação ao protocolo anterior

**Robusto nos dois protocolos:**

1. **A arquitetura Lite-Perch rende ~+4 pp sem professor** (+3,83 antes, +4,19
   agora). É o achado mais sólido do trabalho.
2. **O PCEN não acrescenta nada sobre a arquitetura** (+0,36 antes, −3,28 agora).

**Mudou:**

3. **O PCEN sozinho deixou de render.** Era +2,19 pp sem scheduler, virou
   +0,54 pp com ele. A leitura é que parte do ganho atribuído ao PCEN era, na
   verdade, o PCEN compensando a falta de decaimento da taxa — e some quando o
   treino é feito direito.

Essa é a razão pela qual a fidelidade de protocolo importa: **sem o scheduler,
teríamos concluído que o PCEN ajuda.**

## Pontos de atenção

- **S3 atinge o pico na época 39** e não melhora nas 80 seguintes. PCEN
  combinado com a arquitetura Lite-Perch sobreajusta muito rápido.
- **O sobreajuste continua severo** apesar do scheduler: perda de treino de
  0,0028 no S2 e 0,0046 no S3, contra validação acima de 2,6. O scheduler
  estabilizou o fim do treino, não impediu a memorização.
- **A quantização custou caro no S3**: 0,6248 → 0,5938, três pontos. Nas outras
  variantes o custo é de ~1 ponto ou nulo.
- **Execução única.** O desvio de 0,65 pp que usamos vem das execuções do
  baseline no protocolo antigo. Repetições em andamento.
