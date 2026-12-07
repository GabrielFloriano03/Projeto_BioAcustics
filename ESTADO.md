# Estado do projeto — 01/12/2026 (PCEN atualizado em 07/12/2026)

Resumo para retomar o trabalho ou continuar a conversa em outro contexto.
Substitui o `RETOMAR.md`, que é de 19/11 e está desatualizado.

---

## 1. O que é o trabalho

Disciplina **196WP-02 — Introdução à Bioacústica Computacional** (PUCRS),
professores Dalvan Griebler e Duncan Ruiz. O enunciado permite "estudo prático",
e menciona que se pode fazer um desafio de bioacústica.

Escolhemos a **Tarefa 3 do BioDCASE 2026 — *Bioacoustics for Tiny Hardware***:
classificar canto de aves em 11 classes dentro das restrições de um
microcontrolador ESP32-S3.

**Entrega:** apresentação de 30 minutos. Os critérios são uso do tempo, domínio
do conteúdo e conteúdo completo e didático — **nenhum é score**.

O desafio encerrou em junho de 2026. Isso é vantagem: temos baseline, métrica
definida, ranking final e os relatórios técnicos das dez submissões para
comparar.

---

## 2. O que fizemos, em uma frase

Reproduzimos o baseline oficial, reimplementamos a arquitetura de uma das
submissões a partir do relatório técnico dela, e medimos seus componentes
**isolados** — algo que os autores nunca fizeram, porque na ablação deles a
destilação está presente em todas as linhas.

**Não fizemos nenhuma melhoria.** Nenhuma técnica fora do trabalho original foi
introduzida.

---

## 3. Confusão comum: não replicamos o vencedor

| Submissão | Quem | O que fizemos |
|---|---|---|
| Ranking **#1** | Hai et al. (Wuhan/Tampere) | **descartada** — o ganho vem de destilação com 19 professores que o relatório não especifica |
| Ranking **#8** | **Guimarães & Falk** (INRS, Québec) | **esta é a que replicamos** |

Guimarães & Falk **não publicaram código**. Só existe um relatório técnico de
três páginas. Reimplementamos a arquitetura e o frontend do zero, a partir do
texto.

---

## 4. Resultados

### 4.1 Baseline oficial — reproduzido

| Métrica | Oficial | Nosso (3 execuções) |
|---|---|---|
| Acurácia top-1 | 0,5647 | 0,5780 ± 0,0092 |
| ROC AUC | 0,8921 | 0,8932 ± 0,0036 |
| Tamanho `.pth` | 393.109 B | 393.237 B |
| `.tflite` int8 | 111.408 B | 110.968 B |
| **MACs** | **23.326.923** | **23.326.923 (exato)** |

### 4.2 Arquitetura Lite-Perch — reimplementada

**81.451 parâmetros, idêntico ao declarado.** A contagem exata resolveu uma
ambiguidade do relatório: só fecha se a convolução pontual dos blocos temporais
não tiver bias.

### 4.3 A tabela S — o resultado central

Três execuções por variante. Acurácia top-1 em validação (549 clipes).

| | Variante | Acurácia | Δ vs controle | Significativo |
|---|---|---|---|---|
| S0b | baseline + log-mel *(controle)* | 0,6114 ± 0,0059 | — | — |
| S1 | PCEN + arq. baseline | 0,6169 ± 0,0046 | +0,55 pp | **não** (0,8σ) |
| **S2** | **arq. Lite-Perch + log-mel** | **0,6636 ± 0,0064** | **+5,22 pp** | **sim** (7,7σ) |
| S3 | PCEN + arq. Lite-Perch | 0,6278 ± 0,0103 | +1,64 pp | sim (2,4σ) |
| | PCEN sobre a arquitetura (S3−S2) | | **−3,58 pp** | **sim** (−5,3σ) |

Limiar de significância medido: **1,36 pp** (2 desvios).

**As três conclusões:**

1. **A arquitetura rende +5,22 pp sem professor nenhum.** Os autores atribuem
   +3,2 pp a ela, sempre com destilação.
2. ~~O PCEN sozinho não ajuda (+0,55 pp).~~ Era o defeito: corrigido, rende
   **+4,07 pp** (ver a atualização abaixo e a seção 6).
3. ~~Sobre a arquitetura, o PCEN atrapalha (−3,58 pp).~~ Era o defeito:
   corrigido, acrescenta **+2,31 pp** sobre a arquitetura.

> **Atualização 07/12/2026:** a conferência do PCEN (seção 6) mostrou que a
> nossa implementação apaga em média 40% de cada sonograma. S1 e S3 mediram essa
> versão defeituosa, então as conclusões 2 e 3 e a "consequência prática" abaixo
> não se sustentam. A conclusão 1 (S2 vs S0b) não usa PCEN e continua válida.
>
> **Com o PCEN corrigido** (6 execuções por variante, duas escalas de entrada,
> que não diferem entre si; detalhes em `Resultados/fiel/RESULTADO_FINAL.md`):
>
> | Variante | Acurácia | Δ |
> |---|---|---|
> | PCEN + arq. baseline | 0,6521 | **+4,07 pp** vs controle (t = 7,8) |
> | PCEN + arq. Lite-Perch | **0,6867** | **+7,53 pp** vs controle; +2,31 pp vs S2 (t = 3,2) |
>
> Conclusões que valem agora: (1) a arquitetura rende +5,22 pp sem professor;
> (2) o PCEN rende +4,07 pp sem professor; (3) as duas somam em parte (+7,53 pp,
> abaixo dos +9,29 pp da soma) e a melhor configuração sem professor é a com as
> duas, 0,687. Portar o PCEN para o firmware vale a pena.

~~**Consequência prática:** o PCEN era o único componente que impedia a
implantação — exige reimplementação em ponto fixo no firmware, e é por isso que
a submissão deles aparece sem RAM e sem tempo na tabela oficial. Nossos dados
dizem que portá-lo é desnecessário.~~ O fato sobre a implantação continua
verdadeiro; o que caiu é a conclusão de que portá-lo seria desnecessário.

### 4.4 Achado lateral

Contagem de parâmetros é proxy enganoso de custo num microcontrolador — e aqui
engana nas duas direções ao mesmo tempo.

| Indicador | Baseline | Lite-Perch | |
|---|---|---|---|
| Parâmetros | 97.163 | 81.451 | −16% |
| `.tflite` int8 | 108,37 KiB | 146,80 KiB | **+35%** |
| MACs | 23.326.923 | 114.559.499 | **+391%** |

O Lite-Perch tem 16% menos parâmetros, mas o artefato implantado é **35% maior**
e custa **4,9× mais operações** (21× mais que o ranking #1). Como "TFLite model
file size" é um dos quatro indicadores oficiais, **o Lite-Perch perde do baseline
nesse critério** — dos indicadores que medimos, ele só ganha em acurácia.

---

## 5. Duas correções de método que mudaram conclusões

**O scheduler.** O framework treina com taxa de aprendizado constante e exporta
a última época; o relatório especifica cosine schedule com warmup de 5 épocas e
melhor checkpoint. Sem isso, a diferença entre melhor e última época no Lite-Perch
era de 8,02 pp — suficiente para **inverter o sinal** da conclusão sobre a
arquitetura. Com o scheduler, caiu para 0,91 pp.

Efeito colateral: **o PCEN parecia render +2,19 pp com taxa constante, e caiu
para +0,55 pp com o protocolo correto.** Parte do ganho atribuído a ele era
compensação pela falta de decaimento.

**O controle S0b.** As variantes usam os hiperparâmetros do Lite-Perch
(batch 16, 120 épocas), diferentes do baseline (batch 32, 100). Rodamos um
controle para separar os efeitos: deu **exatamente zero**. A suspeita estava
errada, mas verificá-la custou um treino.

---

## 6. O PCEN: conferido em 07/12/2026, com defeito — corrigido

| Componente | Validado contra |
|---|---|
| Baseline | MACs exatos, tamanhos, acurácia a 1,45σ |
| Arquitetura Lite-Perch | contagem de 81.451 parâmetros exata |
| **PCEN** | **conferência visual: suprime o fundo, mas apaga o começo dos clipes** |

Nunca reproduzimos nenhum número de acurácia deles — é impossível, porque toda
linha de 1 a 5 da tabela deles inclui o professor, que cortamos do escopo.

**O que a conferência mostrou.** Mesmo clipe com log-mel e com o PCEN exatamente
como o treino viu (`FeatureHandlerPCEN.extract` sobre o int16 do framework):
figura em `Apresentacao/img/filtro_coruja.png`, gerada por
`scripts/gerar_figuras_biologia.py`.

- O componente funciona no essencial: o ruído estacionário dos canais mel
  baixos some, e o canto se destaca.
- **Defeito: o começo do clipe sai apagado**, sobretudo nas bandas agudas e
  silenciosas. Em 110 clipes de validação (1 a cada 5), em média **40,5%** das
  células do sonograma (mediana 42,1%, máximo 59,6%) são dominadas pelo
  estado inicial do filtro.

**Causa.** `librosa.pcen` inicializa o IIR com `lfilter_zi`, ou seja, como se a
entrada anterior fosse constante igual a **1,0**, sem escalar pelo primeiro
quadro. Nossas energias mel são pequenas (áudio em [−1, 1], mediana da ordem de
1e-4 a 1e-6), então M(t,f) parte muito acima de E(t,f) e decai a 0,855 por
quadro: até ~90 quadros (~2 s) para "acordar". A documentação do librosa supõe
entrada na escala de inteiros (multiplicada por 2^31), onde esse estado inicial
é desprezível.

**Efeito secundário da escala.** Com a nossa escala, E/M^α fica entre ~0,06 e
~2 (p99), muito abaixo de δ = 10. Nesse regime a compressão de potência r = 0,25
quase não age: o PCEN vira aproximadamente linear em E/M^α, e sons fracos (o pio
da coruja) quase somem.

**O que o relatório não diz** (e por isso não sabemos qual era a versão deles):
o estado inicial de M e a escala da entrada. Fórmula e os quatro parâmetros
batem. Indício de que a deles não tinha o defeito: mediram +5,2 pp com o PCEN.

**Correção, feita em 07/12/2026.** `feature_handler_pcen.py` ganhou duas
variáveis de ambiente: `PCEN_INICIO=primeiro_quadro` inicializa M pelo primeiro
quadro (`zi = lfilter_zi(...) * E[:, :1]`), e `PCEN_ESCALA=unitaria|int16`
escolhe a escala da entrada. O padrão reproduz os treinos de 23/11. Com o
começo corrigido, o primeiro segundo do sonograma fica tão claro quanto o resto
(razão 1,00, contra 0,18 antes). S1 e S3 foram refeitos nas duas escalas
(`scripts/rodar_pcen_corrigido.sh`, 12 treinos): o PCEN corrigido rende
+4,07 pp sozinho e +2,31 pp sobre a arquitetura; a escala não faz diferença.
Dos dois detalhes não especificados, o decisivo é o estado inicial.

**Como a apresentação trata isso.** Só a versão final: a lâmina 17 de `Apresentacao_Biologia.pptx` mostra o filtro corrigido (+4 sozinho, 68,7 junto da arquitetura), sem o histórico do defeito, por decisão de 07/12. Lâminas 15, 16, 20, 21 e 22 usam os números corrigidos.

---

## 7. Escopo cortado (por decisão, registrada no plano)

- Destilação a partir do Perch 2.0 e *embedding hint* — respondem por cerca de
  dois terços do ganho deles
- 86,3 mil clipes externos do Xeno-canto + 10 mil do TAU
- Calibração de limiar por classe, augmentação, compressão
- **Não compramos a placa ESP32-S3** — logo tempo de inferência e pico de RAM
  não foram medidos (o emulador QEMU não funciona, conforme os organizadores)

Dos seis indicadores oficiais, medimos quatro. Vale saber: os participantes
também não mediram tempo e RAM — quem mediu foram os organizadores — e duas
submissões oficiais constam sem esses números.

---

## 8. Onde está cada coisa

```
BioAcustica/
├── Projeto_BioAcustics/      ← NOSSO projeto (github.com/GabrielFloriano03/...)
├── BioDCASE-Tiny-2026/       ← framework OFICIAL dos organizadores (birdnet-team)
└── Dados/                    ← dataset do Zenodo, 2.749 WAVs
```

Dentro do nosso repositório:

| Pasta | Conteúdo |
|---|---|
| `Apresentacao/` | **`Apresentacao_Biologia.pptx`** — 22 lâminas com notas; roteiro em `ROTEIRO_Biologia.md` |
| `Metodologia/` | os 10 passos + `PLANO_2_SEMANAS.md` (escopo reduzido) |
| `Resultados/baseline/` | reprodução do baseline, 3 execuções |
| `Resultados/fiel/` | **`RESULTADO_FINAL.md` — a tabela S** |
| `Resultados/lite_perch/` | tabela S na versão anterior, sem scheduler |
| `modelos/` | nosso código: `model_lite_perch.py`, `feature_handler_pcen.py`, `rodar_pipeline.py` |
| `scripts/` | setup, execução das variantes, contagem de MACs, geração do PPTX |
| `Referencias/` | PDFs dos relatórios técnicos (não versionados, ver README da pasta) |

**Não modificamos o framework dos organizadores em nenhum arquivo.** O
`modelos/rodar_pipeline.py` reassocia nomes em tempo de execução e chama o
pipeline oficial via `runpy`.

---

## 9. Ambiente

O projeto **roda em WSL, não em Windows**. Três motivos, todos verificados:

1. `requirements_pytorch.txt` oficial lista `sklearn` (pacote-stub depreciado),
   que aborta o pip inteiro — usar `requirements_pytorch_corrigido.txt`
2. `litert-torch` não tem wheel para Windows (só Linux e macOS ARM), logo não há
   exportação `.tflite`
3. O tratamento de caminhos do framework usa strings cru como padrão de regex,
   que quebra com barras invertidas

```
distro     Ubuntu-24.04      wsl -d Ubuntu-24.04 -u root
framework  /root/biodcase/BioDCASE-Tiny-2026
venv       <framework>/.venv/bin/python   (Python 3.12.3)
torch      2.14.1+cu130, CUDA ativo na RTX 3050
```

Conferir o ambiente:

```bash
wsl -d Ubuntu-24.04 -u root -- bash "/mnt/c/Users/gabri/Desktop/Pucrs/9 - Semestre/BioAcustica/Projeto_BioAcustics/scripts/setup_wsl.sh"
```

---

## 10. O que falta

- [x] **Validar o PCEN** visualmente (seção 6) — feito em 07/12: achou defeito
- [x] Corrigir o estado inicial do PCEN e refazer S1 e S3 — feito em 07/12,
      nas duas escalas (12 treinos)
- [ ] Ensaiar a apresentação com cronômetro; o bloco 4 tem 7 lâminas em 7 min
- [ ] Preencher o nome da dupla na lâmina de capa, se for em dupla
- [ ] `git push` — há 16 commits locais não enviados
