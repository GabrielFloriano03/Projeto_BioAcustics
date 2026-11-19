# 01 — Preparar o Ambiente

## Objetivo

Ter o framework oficial `BioDCASE-Tiny-2026` rodando localmente, ao ponto de
conseguir executar o pipeline sem erro de dependência.

## Decisão: WSL é obrigatório para parte do pipeline

> Esta seção foi corrigida após tentativa real de instalação. A avaliação
> inicial — de que WSL só importava para a porta serial — estava **errada**.

O README oficial recomenda WSL. O motivo real é mais forte que o da porta serial:

**O pacote `litert-torch`, que converte o modelo PyTorch para `.tflite`, não é
instalável no Windows.** Sua dependência `litert-converter` publica wheels
apenas para **Linux (manylinux x86_64) e macOS ARM64** — nenhuma para Windows,
em nenhuma versão de Python. O mesmo vale para `ai-edge-tensorflow` e
`ai-edge-quantizer-nightly`, que não têm distribuição para a plataforma.

Não é limitação do Python 3.13: existe wheel `cp313` para Linux. É limitação de
sistema operacional, do ferramental ai-edge/LiteRT do Google.

Consequência prática, para dividir o trabalho:

| Etapa | Windows nativo | WSL / Linux |
|---|---|---|
| Pré-processamento e extração de features | sim | sim |
| Inspeção e visualização dos dados | sim | sim |
| Treinar os modelos (PyTorch) | sim | sim |
| Avaliar acurácia e ROC AUC | sim | sim |
| **Quantização e exportação para `.tflite`** | **não** | sim |
| **Tamanho do modelo em bytes** | **não** | sim |
| Geração e compilação do código embarcado | não | sim |

Como o tamanho do `.tflite` é uma das métricas oficiais que decidimos medir — e é
o critério principal de acerto da replicação (ver `05_Replicacao.md`) —
**precisamos de WSL em algum momento.**

**Plano adotado:** começar em Windows nativo, que já cobre dados, treino e
avaliação, e montar o ambiente WSL antes da etapa de exportação. As duas
instalações podem apontar para o mesmo dataset.

## Pré-requisitos

- Python entre **3.11 e 3.13** (o repositório não suporta versões maiores, por
  limitação do `litert-torch`)
- Git
- Docker — **só necessário para a etapa embarcada**, pode ficar para depois

## Passos

### 1. Clonar o framework oficial

Clonar em pasta separada do nosso repositório, para não misturar o código deles
com o nosso:

```bash
git clone https://github.com/birdnet-team/BioDCASE-Tiny-2026.git
```

### 2. Criar e ativar o ambiente virtual

```bash
python -m venv .venv
```

No Windows (PowerShell):

```bash
.venv\Scripts\Activate.ps1
```

No WSL/Linux:

```bash
source .venv/bin/activate
```

### 3. Instalar as dependências

Vamos usar o **framework PyTorch**, porque é nele que os números oficiais do
baseline foram reportados.

**Não use o `requirements_pytorch.txt` oficial: ele está quebrado.** Use o nosso:

```bash
pip install -r ../Projeto_BioAcustics/requirements_pytorch_corrigido.txt
```

Duas correções, documentadas no cabeçalho do arquivo:

1. **`sklearn` → `scikit-learn`.** O requirements oficial lista `sklearn`, que é
   o pacote-stub depreciado do PyPI. Ele falha ao construir e **aborta toda a
   resolução do pip, sem instalar nada** — e o pip ainda retorna exit code 0, o
   que faz o erro passar despercebido.
2. **`+ sounddevice`.** O `datamodule.py` importa `sounddevice` em
   `play_sound_by_single_sid()`, mas o pacote não consta no requirements oficial.

No Windows, instale **sem** `litert-torch` e `ai-edge-quantizer-nightly`, que não
têm distribuição para a plataforma (ver seção acima):

```bash
pip install docker flatbuffers jinja2 librosa matplotlib numpy numba pyyaml             PyQt6 scipy scikit-learn soundfile sounddevice torch torchinfo             tqdm torchsummary
```

### 4. Ajustar o `config.yaml` para rodar sem placa

Duas alterações necessárias no início:

```yaml
skip_deployment_flag: True
```

A segunda configuração do repositório — `use_cpu: False` com
`device_name: 'cuda:0'` — **pode ficar como está na nossa máquina**, que tem GPU
NVIDIA. Só seria necessário trocar para `use_cpu: True` em máquina sem CUDA.

## Critério de conclusão

- `pip install` terminou sem erro
- `python -c "import torch; print(torch.__version__)"` responde
- `python -c "import litert_torch"` não dá erro de import

## Riscos e observações

- **`litert-torch` e `ai-edge-quantizer-nightly` não instalam no Windows.**
  Confirmado: não é versão de Python, é sistema operacional. Ver a primeira seção.
- **`PyQt6`** só é usado para a visualização interativa do `datamodule.py`. Se
  der problema de instalação, não bloqueia o treino.
- **Capacidade de hardware não é gargalo.** Ver a seção abaixo.
- Registrar a versão exata do Python e o `pip freeze` num arquivo do nosso
  repositório, para o trabalho ser reproduzível.

## Hardware disponível (verificado)

| | |
|---|---|
| CPU | Intel i7-13650HX, 14 núcleos / 20 threads |
| RAM | 15,7 GB |
| GPU | NVIDIA RTX 3050 Laptop, 6 GB VRAM |
| Python | 3.13.14 (dentro da faixa 3.11–3.13) |
| Disco livre | 40,2 GB |

Isso é mais que suficiente para a parte de machine learning do projeto. Para
dimensionar: cada clipe de 3 s a 24 kHz vira uma matriz de aproximadamente
133 × 40 (frames × canais mel), e as 2.200 amostras de treino somadas ocupam
cerca de 47 MB em float32 — tudo cabe na RAM. O modelo do baseline tem 393 KB.
As 100 épocas devem levar minutos, não horas.

**A limitação do projeto não é computacional, é de medição.** As métricas de
tempo de inferência e pico de RAM são produzidas por um profiler que roda dentro
do ESP32-S3 e devolve os valores pela porta serial — é cronometragem em hardware
real, não simulação. Sem a placa, essas duas métricas não existem, e o emulador
QEMU não resolve (ver `00_Visao_Geral.md`).

Resumindo o que a máquina entrega:

| Etapa | Local? |
|---|---|
| Treinar os modelos | sim |
| Classificar os áudios | sim |
| Acurácia top-1 e ROC AUC | sim |
| Tamanho do modelo (`.tflite`) | sim |
| MACs | sim |
| Gerar o código C++ embarcado | sim |
| Compilar o firmware (Docker) | sim |
| Medir tempo de inferência no chip | **não** |
| Medir pico de RAM no chip | **não** |

Das seis métricas oficiais do desafio, medimos quatro.

**Ponto de atenção: espaço em disco.** 40 GB livres bastam, mas o passo
`06_Melhorias.md` prevê manter vários `cache_id` de features em paralelo. Vale
acompanhar o tamanho de `./output/` e limpar caches que não forem mais usados.
