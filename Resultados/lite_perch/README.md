# Lite-Perch — replicação da arquitetura (tabela S)

## Arquitetura replicada com exatidão

| | Relatório | Nossa implementação |
|---|---|---|
| Parâmetros | 81.451 | **81.451** |
| Shape após módulo de frequência | (B, 64, 133) | **(B, 64, 133)** |

Diferença zero. Sendo a contagem de parâmetros determinística, isso confirma a
replicação da arquitetura.

A contagem exata permitiu inclusive **resolver uma ambiguidade do relatório**: o
texto não diz quais camadas têm bias. Só fecha em 81.451 se a convolução
pontual dos blocos temporais não tiver bias — o que faz sentido, já que ela é
seguida de GroupNorm, que torna o bias redundante.

### Suposição declarada

O relatório descreve o banco de Gabor qualitativamente ("a grid of spectral
scales and temporal rates") sem dar a parametrização. Usamos 4 escalas × 4 taxas
× 2 fases = 32 kernels, com envelope gaussiano de sigma = tamanho/4, média
removida e normalização L2. **Isso é interpretação nossa e deve ser declarado na
apresentação.** Como os kernels são treináveis, a inicialização é um prior e não
uma restrição — o impacto de errar a parametrização é limitado.

---

# O achado: parâmetros não medem custo

| Sistema | Parâmetros | MACs | Tamanho publicado | `.tflite` int8 nosso |
|---|---|---|---|---|
| Baseline | 97.163 | 23.326.923 | 111 KB | 108,37 KiB |
| Hai et al. MobileNetV2-lite | — | **5.380.000** | **78 KB** | — |
| **Lite-Perch** | **81.451** | **114.559.499** | **157 KB** | **146,80 KiB** |

Separar as duas colunas resolve uma ambiguidade que estava aqui antes: os 157 KB
são o valor **oficial da submissão de Guimarães & Falk**, não uma medição nossa.
Em float, para referência, o baseline tem 393.237 B e o Lite-Perch 337.106 B.

**Os 146,80 KiB que exportamos ficam a 4,5% dos 157 KB publicados por eles.**
Isso é uma segunda validação independente da réplica da arquitetura, somada à
contagem exata de 81.451 parâmetros — e numa dimensão diferente, porque o
tamanho do `.tflite` depende do grafo inteiro, não só do número de pesos.

O Lite-Perch tem **16% menos parâmetros que o baseline, mas 4,9× mais MACs** e um
artefato implantado **35% maior** (146,80 contra 108,37 KiB). E **21× mais MACs
que a solução de ranking #1**, que ainda por cima cabe em metade do arquivo.

A causa está na arquitetura: o baseline reduz agressivamente a resolução
(MaxPool de 2 e depois de 4), então suas convoluções profundas rodam sobre mapas
minúsculos. O Lite-Perch **preserva os 133 frames do início ao fim** — é
deliberado, para manter a estrutura temporal até o pooling final — e com isso
cada convolução opera sobre um mapa grande.

## Estimativa de tempo no ESP32-S3

Usando a calibração de ~60 mil MACs/ms derivada dos dois pontos medidos por
Hai et al. (ver `Metodologia/07_Avaliacao.md`):

| Sistema | MACs | Tempo de modelo estimado |
|---|---|---|
| Hai et al. | 5,38 M | 92,72 ms (**medido**) |
| Baseline | 23,33 M | 330,36 ms (**medido**) |
| Lite-Perch | 114,56 M | **~1.900 ms (estimado)** |

Somado ao pré-processamento (~400 ms no baseline), o Lite-Perch passaria de
**2,3 segundos para classificar 3 segundos de áudio** — perto do limite de tempo
real, e cerca de 20× mais lento que a solução de ranking #1.

**Ressalva honesta:** é estimativa, e a razão MACs/ms varia entre arquiteturas.
Mas a ordem de grandeza é robusta: 114,6 M MACs é muito para este chip.

## Por que isso importa para o trabalho

Reforça a tese central, e agora com evidência que **nós** produzimos, não apenas
com os números publicados:

> Contagem de parâmetros e tamanho do modelo são proxies enganosos de custo num
> microcontrolador. O Lite-Perch parece mais barato que o baseline pelos
> parâmetros (81k contra 97k) e é quase cinco vezes mais caro em computação.

Isso também **explica uma lacuna na tabela oficial**: a submissão de Guimarães &
Falk aparece sem RAM e sem tempo de inferência. Atribuíamos isso só ao PCEN não
estar implementado no firmware — e é de fato o motivo declarado por eles. Mas os
MACs sugerem que, mesmo com o PCEN portado, o tempo seria desfavorável.

Hai et al. tinham razão ao escrever, no resumo deles, que não basta escolher um
modelo compacto pela contagem de parâmetros. O Lite-Perch é o contraexemplo.

---

# S2 — arquitetura Lite-Perch sem professor

Primeira célula da tabela S preenchida. É um número que **não existe no
relatório original**: na ablação deles, a destilação está presente em todas as
linhas de 1 a 5.

## O resultado inverte de sinal conforme a política de checkpoint

| Sistema | Última época | Melhor época |
|---|---|---|
| Baseline (média de 3 runs) | 0,5780 ± 0,0092 | 0,5883 ± 0,0065 |
| **S2 Lite-Perch** | **0,5464** | **0,6266** |
| Diferença | **−3,16 pp** | **+3,83 pp** |

Ambas as diferenças estão muito acima do limiar de ruído de 1,8 pp que medimos
(−3,4 e +5,9 desvios respectivamente). Não é flutuação: é consequência direta
de **qual época é exportada**.

## Por que a divergência é tão grande

| | Baseline | S2 Lite-Perch |
|---|---|---|
| Perda de treino final | 0,81 | **0,25** |
| Perda de validação final | 1,39 | **3,22** |
| Melhor época | 86 de 97 | 108 de 120 |
| Queda da melhor para a última | 1,6 pp | **8,0 pp** |

O Lite-Perch sobreajusta muito mais: 120 épocas, sem augmentação, 2.200
amostras, e um modelo com 114,6 M MACs. A perda de validação sobe para 3,2
enquanto a de treino cai para 0,25. Quanto mais sobreajustado, mais ruidosas as
épocas finais — e o framework exporta justamente a última.

**Guimarães & Falk exportam o melhor checkpoint** ("best accuracy checkpoint").
Comparar nossa última época com os números deles não tem sentido.

## Leitura pela melhor época (comparação justa)

Pela política que o trabalho original usa, **a arquitetura Lite-Perch rende
+3,83 pp sozinha, sem nenhum professor.**

Guimarães & Falk reportam **+3,2 pp** para o mesmo componente (linha 3 → 4 da
ablação, 0,6952 → 0,7274). Os pontos de operação são diferentes — o deles é
sobre destilação e PCEN já aplicados, o nosso sobre o baseline puro — mas a
magnitude é próxima.

**Isso responde a pergunta que motivou o trabalho:** o ganho da arquitetura é
largamente independente da destilação. Não é um efeito que só aparece quando há
professor.

## Custo

| | Baseline | S2 Lite-Perch |
|---|---|---|
| Parâmetros | 97.163 | 81.451 |
| MACs | 23,33 M | 114,56 M |
| `.tflite` float | 394.721 B | 371.067 B |
| `.tflite` int8 | 110.968 B | 150.323 B |
| Razão de quantização | 3,6× | 2,5× |

O ganho de 3,8 pp custa **4,9× mais computação**. Pela calibração de MACs, isso
levaria a inferência de ~330 ms para ~1.900 ms no ESP32-S3.

## Pendência metodológica

O framework exporta a última época, e os artefatos (`.tflite`, acurácia
quantizada) correspondem a ela. As acurácias de melhor época acima vêm dos logs
de treino, que registram validação a cada época — são válidas para comparação,
mas **não correspondem ao modelo exportado**.

Para corrigir de fato seria preciso salvar o melhor checkpoint e recarregá-lo
antes da exportação, e então reexecutar também o baseline, para a comparação
seguir justa. Decisão pendente, ver seção de pendências no `RETOMAR.md`.
