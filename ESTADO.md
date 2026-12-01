# Estado do projeto — 01/12/2026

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
2. **O PCEN sozinho não ajuda** (+0,55 pp, dentro do ruído), contra os +5,2 pp
   que eles reportam.
3. **Sobre a arquitetura, o PCEN atrapalha** (−3,58 pp). Os dois atacam o mesmo
   problema.

**Consequência prática:** o PCEN era o único componente que impedia a
implantação — exige reimplementação em ponto fixo no firmware, e é por isso que
a submissão deles aparece sem RAM e sem tempo na tabela oficial. Nossos dados
dizem que portá-lo é desnecessário: sem ele o modelo é mais preciso e usa o
log-mel que já existe no firmware.

### 4.4 Achado lateral

O Lite-Perch tem **16% menos parâmetros que o baseline e 4,9× mais MACs**
(114,56 M contra 23,33 M), e 21× mais que o ranking #1. Contagem de parâmetros
é proxy enganoso de custo num microcontrolador.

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

## 6. A vulnerabilidade conhecida

**O frontend PCEN não foi validado contra nada.**

| Componente | Validado contra |
|---|---|
| Baseline | MACs exatos, tamanhos, acurácia a 1,45σ |
| Arquitetura Lite-Perch | contagem de 81.451 parâmetros exata |
| **PCEN** | **nada** |

Nunca reproduzimos nenhum número de acurácia deles — é impossível, porque toda
linha de 1 a 5 da tabela deles inclui o professor, que cortamos do escopo.

Então o achado de maior impacto ("o PCEN atrapalha") **repousa sobre uma
implementação sem referência de conferência**. Se o PCEN estiver sutilmente
errado, o achado cai.

**Verificação pendente, ~15 min:** gerar o mesmo clipe de áudio com log-mel e
com PCEN lado a lado. Se a implementação estiver certa, os canais mel baixos —
hoje saturados por ruído estacionário — devem aparecer visivelmente suprimidos.
Não valida a magnitude, valida que o componente funciona.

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
| `Apresentacao/` | **`Apresentacao_BioDCASE_Tarefa3.pptx`** — 25 lâminas com notas |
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

- [ ] **Validar o PCEN** visualmente (seção 6) — a pendência mais importante
- [ ] Ensaiar a apresentação com cronômetro; o bloco 4 tem 7 lâminas em 7 min
- [ ] Preencher o nome da dupla na lâmina de capa, se for em dupla
- [ ] `git push` — há 16 commits locais não enviados
