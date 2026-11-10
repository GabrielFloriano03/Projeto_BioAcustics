# 01 — Preparar o Ambiente

## Objetivo

Ter o framework oficial `BioDCASE-Tiny-2026` rodando localmente, ao ponto de
conseguir executar o pipeline sem erro de dependência.

## Decisão inicial: WSL ou Windows nativo?

O README oficial recomenda **WSL** (Windows Subsystem for Linux). Os motivos:
o toolchain embarcado usa Docker com ESP-IDF, e os comandos de dispositivo serial
no `config.yaml` assumem caminhos Linux (`/dev/ttyUSB0`).

Como não vamos usar a placa física no início (ver `00_Visao_Geral.md`), é possível
rodar a parte de treino e avaliação em **Windows nativo**, desativando o deploy.
Recomendação: começar em Windows nativo com deploy desativado; migrar para WSL
só se/quando a placa entrar no projeto.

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
baseline foram reportados:

```bash
pip install -r requirements_pytorch.txt
```

Pacotes principais: `torch`, `litert-torch`, `ai-edge-quantizer-nightly`,
`librosa`, `numba`, `soundfile`, `PyQt6`, `docker`, `jinja2`.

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

- **`litert-torch` e `ai-edge-quantizer-nightly` são os pontos frágeis.** São os
  pacotes que amarram a versão do Python ao intervalo 3.11–3.13. Se a instalação
  falhar, testar outra versão de Python dentro desse intervalo antes de qualquer
  outra coisa.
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
