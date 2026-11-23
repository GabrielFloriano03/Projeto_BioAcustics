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

| Sistema | Parâmetros | MACs | Tamanho do modelo |
|---|---|---|---|
| Baseline | 97.163 | 23.326.923 | 393 KB (float) |
| Hai et al. MobileNetV2-lite | — | **5.380.000** | 78 KB |
| **Lite-Perch** | **81.451** | **114.559.499** | 157 KB |

O Lite-Perch tem **16% menos parâmetros que o baseline, mas 4,9× mais MACs.**
E **21× mais MACs que a solução de ranking #1.**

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
