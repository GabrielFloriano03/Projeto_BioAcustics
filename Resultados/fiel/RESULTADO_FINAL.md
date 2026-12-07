# Tabela S — resultado final (3 execuções, protocolo fiel)

Protocolo: cosine schedule com warmup linear de 5 épocas (pico 1e-3) e
exportação do melhor checkpoint, conforme Guimarães & Falk. Três execuções por
variante, sem seed fixa. Acurácia top-1 em validação (549 clipes).

## Resultados

| | Variante | run1 | run2 | run3 | Média | Desvio | Δ vs controle | Significativo |
|---|---|---|---|---|---|---|---|---|
| S0b | baseline + log-mel | 0,6157 | 0,6047 | 0,6138 | **0,6114** | 0,0059 | — | — |
| S1 | PCEN + arq. baseline | 0,6211 | 0,6120 | 0,6175 | **0,6169** | 0,0046 | +0,55 pp | não (0,8σ) |
| S2 | arq. Lite-Perch + log-mel | 0,6576 | 0,6703 | 0,6630 | **0,6636** | 0,0064 | **+5,22 pp** | **sim (7,7σ)** |
| S3 | PCEN + arq. Lite-Perch | 0,6248 | 0,6393 | 0,6193 | **0,6278** | 0,0103 | +1,64 pp | sim (2,4σ) |
| | PCEN sobre a arquitetura (S3 − S2) | | | | | | **−3,58 pp** | **sim (−5,3σ)** |

Desvio médio entre variantes: 0,68 pp. Limiar de 2 desvios: 1,36 pp. O valor
bate com os 0,65 pp estimados independentemente nas três execuções do baseline.

> **Ressalva (07/12/2026): S1 e S3 mediram um PCEN com defeito.** A conferência
> visual mostrou que a nossa implementação (`modelos/feature_handler_pcen.py`)
> apaga o começo dos clipes: em média 40,5% de cada sonograma, em 110 clipes de
> validação. A causa é o estado inicial do IIR no `librosa.pcen`, pensado para
> entrada na escala de inteiros, e não para áudio em [−1, 1]. Detalhes em
> `ESTADO.md`, seção 6; figura em `Apresentacao/img/filtro_coruja.png`.
>
> **Continua válido:** S0b, S2 e a conclusão 1, que não usam PCEN, além da
> seção de custo do artefato.
> **Não se sustenta:** as conclusões 2 e 3 e a "consequência prática", porque
> descrevem esta versão do PCEN, não o PCEN dos autores. O texto original abaixo
> foi mantido como registro; a versão corrigida está na seção seguinte.

## PCEN corrigido (07/12/2026) — substitui S1 e S3

O filtro agora parte do primeiro quadro (`PCEN_INICIO=primeiro_quadro`, M(0) =
E(0)), o que elimina o começo apagado. Como o relatório também não especifica a
escala da entrada, testamos as duas: **u** = áudio em [−1, 1]; **i** = escala do
arquivo int16 (`PCEN_ESCALA`). Mesmo protocolo fiel, três execuções de cada.
Script: `scripts/rodar_pcen_corrigido.sh`.

| | Variante | run1 | run2 | run3 | Média | Desvio |
|---|---|---|---|---|---|---|
| S1u | PCEN corrigido [−1,1] + arq. baseline | 0,6648 | 0,6503 | 0,6448 | **0,6533** | 0,0103 |
| S1i | PCEN corrigido int16 + arq. baseline | 0,6521 | 0,6393 | 0,6612 | **0,6509** | 0,0110 |
| S3u | PCEN corrigido [−1,1] + arq. Lite-Perch | 0,6776 | 0,6849 | 0,7031 | **0,6885** | 0,0131 |
| S3i | PCEN corrigido int16 + arq. Lite-Perch | 0,6794 | 0,6685 | 0,7067 | **0,6849** | 0,0197 |

A escala não importa: u e i diferem 0,2 a 0,4 pp, dentro do ruído. Juntando as
duas escalas (6 execuções por variante; t de Welch contra o controle):

| Comparação | Δ | t |
|---|---|---|
| PCEN sozinho (S1 − S0b) | **+4,07 pp** | 7,8 |
| PCEN sobre a arquitetura (S3 − S2) | **+2,31 pp** | 3,2 |
| As duas peças (S3 − S0b) | **+7,53 pp** | 10,7 |

**Conclusões corrigidas:**

1. **A arquitetura rende +5,22 pp sem professor** — inalterada.
2. **O PCEN rende +4,07 pp sem professor.** Os autores atribuem +5,2 pp a ele,
   com destilação: o ganho do PCEN também não depende do professor.
3. **As duas peças somam em parte.** Juntas, +7,53 pp, abaixo dos +9,29 pp da
   soma dos efeitos isolados: há sobreposição parcial (ambas separam o canto do
   fundo), mas o PCEN ainda acrescenta +2,31 pp sobre a arquitetura. Este é o
   efeito menos firme: as variantes com PCEN têm desvio de 1,0 a 2,0 pp, contra
   0,6 pp das sem PCEN.
4. **A melhor configuração sem professor é S3: 0,687.**
5. **Consequência prática invertida:** portar o PCEN para ponto fixo no firmware
   (o trabalho futuro declarado pelos autores) vale a pena.

Os efeitos negativos da tabela original (S3 − S2 = −3,58 pp) eram inteiramente
do defeito de inicialização.

## As três conclusões (versão original, com o PCEN defeituoso)

### 1. A arquitetura Lite-Perch rende +5,22 pp sem professor nenhum

É o achado central, e o mais sólido: 7,7 desvios, consistente nos dois
protocolos testados (+3,83 pp antes do scheduler, +5,22 pp depois).

Guimarães & Falk atribuem +3,2 pp ao mesmo componente, mas sempre na presença
de destilação. **O ganho da arquitetura não depende do professor** — na verdade
é maior sem ele.

### 2. O PCEN não ajuda — *invalidada, ver ressalva*

Sozinho rende +0,55 pp, dentro do ruído (0,8σ). Os autores atribuem +5,2 pp a
ele.

Nossa hipótese inicial, baseada na inspeção dos espectrogramas, era que o PCEN
deveria ajudar bastante: os dados têm ruído estacionário forte nos canais mel
baixos, e o PCEN existe exatamente para suprimir isso. **A hipótese não se
sustentou.**

### 3. Sobre a arquitetura, o PCEN atrapalha — *invalidada, ver ressalva*

Releitura provável: o S3 perde porque a nossa versão apaga até ~2 s de cada
clipe, justamente o contexto longo de que o Lite-Perch depende.

−3,58 pp, com 5,3 desvios. Não é ausência de efeito: é efeito negativo.

A interpretação é que **os dois atacam o mesmo problema e se atrapalham**. O
módulo de frequência do Lite-Perch, com dilatações e pooling que preservam o
eixo temporal, já lida com a estrutura que o PCEN normaliza. Aplicar os dois
remove informação útil — e o S3 sobreajusta mais rápido que todas as outras
variantes (pico na época 39 contra 99 do S2).

## A consequência prática é forte — *invalidada, ver ressalva*

O S2 continua sendo a melhor configuração **medida** sem professor, mas a
comparação com o PCEN foi contra uma versão defeituosa. Não dá para concluir
que portar o PCEN para o firmware seja desnecessário.

**A melhor configuração sem professor é o S2: arquitetura Lite-Perch com o
log-mel padrão do framework.**

Isso resolve o problema de implantação que vinha nos limitando desde o começo:

| | PCEN | log-mel |
|---|---|---|
| Implementado no firmware | **não** | **sim** |
| Exige escrever C++ em ponto fixo | sim | não |
| Acurácia com a arq. Lite-Perch | 0,6278 | **0,6636** |

O PCEN era o único componente que impedia a implantação — é por isso que a
submissão de Guimarães & Falk aparece sem RAM e sem tempo na tabela oficial, e
eles próprios registram o porte para ponto fixo como trabalho futuro.

**Nossos dados mostram que esse trabalho futuro é desnecessário: sem o PCEN o
modelo é mais preciso e usa o frontend que já existe no firmware.**

A ressalva permanece: o Lite-Perch tem 114,56 M MACs, 4,9× o baseline, com
tempo estimado de ~1.900 ms no ESP32-S3. A implantabilidade do frontend resolve
um obstáculo, não o custo computacional do modelo.

## Custo do artefato implantado

Tamanhos determinísticos: idênticos nas três execuções de cada variante, porque
não dependem dos valores dos pesos.

| Indicador | Baseline | Lite-Perch | Δ |
|---|---|---|---|
| Parâmetros | 97.163 | 81.451 | −16% |
| `.pth` float32 | 393.237 B | 337.106 B | −14% |
| **`.tflite` int8** | **108,37 KiB** | **146,80 KiB** | **+35%** |
| Razão de quantização | 0,28 (3,6× menor) | 0,41 (2,5× menor) | pior |
| MACs | 23.326.923 | 114.559.499 | **+391%** |

**O Lite-Perch perde do baseline no critério oficial de tamanho.** "Model Size:
TFLite model file size" é um dos quatro indicadores do desafio, e o artefato
implantado do Lite-Perch é 35% maior — apesar de ter 16% menos parâmetros.

A causa é que o `.tflite` não guarda só pesos, guarda o grafo. O Lite-Perch tem
muito mais operações (quatro blocos residuais, GroupNorm, convoluções
separáveis), e cada uma entra no arquivo com seus tensores de quantização. É o
que se lê na razão de quantização: o baseline comprime 3,6×, o Lite-Perch 2,5×.

**E isto valida a réplica outra vez.** A submissão oficial de Guimarães & Falk
é publicada com 157 KB. Exportamos 146,80 KiB — 4,5% de diferença, numa
dimensão independente da contagem de parâmetros, porque o tamanho do `.tflite`
depende do grafo inteiro e não só do número de pesos.

**Leitura final dos indicadores.** Dos que conseguimos medir, o Lite-Perch ganha
em um só:

| Indicador | Quem ganha |
|---|---|
| Acurácia top-1 | **Lite-Perch** (+5,22 pp) |
| Tamanho `.tflite` | baseline (35% menor) |
| MACs | baseline (4,9× menos) |
| Tempo de inferência | não medido (sem a placa) |
| Pico de RAM | não medido (sem a placa) |

Contagem de parâmetros, que não é indicador oficial, é o único em que o
Lite-Perch parece vantajoso — e engana nas duas direções: subestima o tamanho do
arquivo e subestima grosseiramente o custo de computação.

## Quanto do sistema original funciona sem professor

| | Acurácia | Ganho |
|---|---|---|
| Baseline deles (linha 0) | 0,5628 | — |
| Linha 4 deles (destilação + PCEN + hint + arquitetura) | 0,7274 | +16,46 pp |
| | | |
| Nosso controle S0b | 0,6114 | — |
| Nosso melhor sem professor (S2) | 0,6636 | **+5,22 pp** |

Os componentes livres de professor recuperam **cerca de 32%** do ganho da linha
4. Os outros dois terços vêm da destilação e do embedding hint.

Isso **refina a conclusão dos autores**, que escrevem que os ganhos vêm
"primarily from the input representation and the teacher rather than from
capacity". Medimos que, dos dois, o professor domina — e que a representação de
entrada, isolada, não contribui nada.

## Ressalvas

1. Validação, não o test set oculto do desafio. Não comparável à tabela oficial.
2. Melhor época selecionada na própria validação. É otimista, mas é o que o
   trabalho original faz.
3. O sobreajuste segue severo apesar do scheduler: perda de treino de 0,003 no
   S2 contra validação acima de 2,6. Com 2.200 amostras e sem augmentação, 120
   épocas é demais. Não exploramos isso.
4. A parametrização do banco de Gabor é suposição nossa (o relatório não a
   especifica).
