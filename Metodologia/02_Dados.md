# 02 — Baixar e Inspecionar o Dataset

## Objetivo

Ter o dataset no disco, apontado corretamente no `config.yaml`, e entender sua
estrutura antes de treinar qualquer coisa.

## Pré-requisitos

- Passo `01_Ambiente.md` concluído

## O dataset

**BioDCASE 2026 Task 3: Bioacoustics for Tiny Hardware Development Set**
DOI: 10.5281/zenodo.19453065 — https://zenodo.org/records/19453065

| Propriedade | Valor |
|---|---|
| Tamanho do download | ~254 MB |
| Gravações | 2.749 (verificado — ver 2c) |
| Duração por clipe | 3,0 s |
| Duração total | ~2,29 h |
| Taxa de amostragem | 24.000 Hz |
| Canais | mono |
| Formato | WAV, PCM 16 bit |
| Classes | 11 (10 espécies + Background) |
| Treino | 200 amostras por classe |
| Validação | 50 por classe, exceto Great Tit com 49 → 549 no total |
| Teste | 50 por classe — **oculto**, retido pelos organizadores |
| Licença | CC BY-SA 4.0 |
| Arquivo | `BioDCASE2026_TinyML_Development_Dataset.zip` (242,1 MB) |
| MD5 | `6912585e35d39e9549d391336042a56e` |

**Procedência** (útil para a apresentação): gravações feitas em diversos locais
na Alemanha com unidades **eciPi**, da OekoFor, e anotadas por **Ralph Martin**,
com atenção à centralização das vocalizações nos recortes. Isso explica por que
os clipes têm exatamente 3 s com o canto centralizado — não é áudio bruto de
campo, é um dataset curado. Vale mencionar como limitação: em operação real, o
dispositivo não recebe janelas convenientemente centradas na vocalização.

Padrão de nome dos arquivos:

```
BioDCASE2026_TinyML_[SPLIT]_[ID]_[Species].wav
```

onde `SPLIT` é `TRAIN`, `VAL` ou `TEST`.

## Passos

### 1. Baixar e extrair

Baixar do Zenodo e extrair em uma pasta fora do nosso repositório — o dataset é
grande e tem licença própria, não deve ser versionado junto com o nosso código.

Sugestão de organização:

```
BioAcustica/
├── Dados/
│   └── BioDCASE_2026_Task_3_TinyML_Dataset_V1/
├── BioDCASE-Tiny-2026/      <- framework oficial clonado
└── Projeto_BioAcustics/     <- nosso repositório
```

### 2. Apontar o caminho no `config.yaml`

```yaml
datamodule:
  dataset:
    root_path: '../Dados/BioDCASE_2026_Task_3_TinyML_Dataset_V1'
    file_ext: '.wav'
```

O caminho pode ser relativo ao diretório de onde o script é executado.

### 2b. Estrutura real do dataset (verificada após extração)

> O `Readme.md` do Zenodo está **incorreto** em dois pontos. O que vale é o que
> foi verificado no zip extraído, abaixo.

O zip tem `Train/` e `Validation/` **na raiz** — não existe a pasta externa
`Development_Set/` que o Readme do Zenodo mostra:

```
Dados/
├── Train/
│   ├── Background/
│   ├── Common Chaffinch/
│   └── ...
└── Validation/
    ├── Background/
    ├── Common Chaffinch/
    └── ...
```

**Nomenclatura (corrige o Readme do Zenodo):**

| | Convenção |
|---|---|
| Pastas de classe | **espaço** — `Common Chaffinch` |
| Nomes de arquivo | **underscore** — `BioDCASE2026_TinyML_TRAIN_0201_Common_Chaffinch.wav` |

As pastas batem com `submission/test_wav_files/` do framework, que também usa
espaço. Os IDs são sequenciais globalmente, não por classe.

### 2c. Contagens reais (verificadas)

| Classe | Train | Validação |
|---|---|---|
| Background | 200 | 50 |
| Common Chaffinch | 200 | 50 |
| Common Chiffchaff | 200 | 50 |
| Eurasian Blackbird | 200 | 50 |
| Eurasian Blackcap | 200 | 50 |
| Eurasian Blue Tit | 200 | 50 |
| Great Spotted Woodpecker | 200 | 50 |
| **Great Tit** | 200 | **49** |
| Mallard | 200 | 50 |
| Song Thrush | 200 | 50 |
| Tawny Owl | 200 | 50 |
| **Total** | **2.200** | **549** |

**O dataset tem 2.749 arquivos, não 2.750.** Great Tit tem 49 amostras de
validação. Isso confirma o "549 clips" que Guimarães & Falk reportam no relatório
deles — ou seja, eles avaliaram exatamente neste conjunto, e nossos números de
validação são comparáveis aos da tabela de ablação deles.

Propriedades de áudio conferidas em todas as 11 classes: **24.000 Hz, mono,
16 bit, 3,00 s** — consistente com a especificação.

### 3. Conferir a estrutura de pastas esperada

O `config.yaml` espera três nomes de pasta:

```yaml
  train_folder: 'Train'
  validation_folder: 'Validation'
  test_folder: 'Validation'
```

Note que `test_folder` aponta para `'Validation'` — porque o teste real é oculto.
Confirmar que os nomes das pastas no dataset extraído correspondem a esses
valores; se não, ajustar o config (não renomear o dataset).

### 4. Rodar a inspeção dos dados

O framework tem um modo que faz só pré-processamento e extração de features, com
visualização e reprodução de áudio:

```bash
python datamodule.py
```

Isso gera duas pastas de saída:

```
./output/01_intermediate/   <- áudio pré-processado
./output/02_features/       <- features (log-mel) em cache
```

### 5. Documentar o que observamos

Anotar no nosso repositório:

- Contagem real de arquivos por classe e por split (confirmar os 200/50/50)
- Se há classes visualmente mais difíceis já no espectrograma
- Como soa a classe `Background` comparada às espécies
- Faixa de frequência onde cada espécie se concentra

Esse material alimenta direto a `08_Analise_Erros.md` e a apresentação.

## Parâmetros de feature extraction do baseline

Vale registrar desde já, porque são a referência de tudo:

```yaml
feature_extraction:
  window_len: 4096
  window_stride: 512
  window_scaling_bits: 12
  mel_n_channels: 40
  mel_low_hz: 125
  mel_high_hz: 7500
  mel_post_scaling_bits: 6
```

A 24 kHz, janela de 4096 amostras equivale a ~171 ms, com passo de 512 amostras
(~21 ms). São 40 canais mel entre 125 Hz e 7.500 Hz.

Os campos `window_scaling_bits` e `mel_post_scaling_bits` existem porque a
extração de features tem uma versão em ponto fixo no alvo embarcado — a
implementação no host é numericamente equivalente à do microcontrolador.

## Critério de conclusão

- `python datamodule.py` executa até o fim sem erro
- As pastas `01_intermediate` e `02_features` foram criadas e têm conteúdo
- Conseguimos visualizar pelo menos um espectrograma de cada classe

## Riscos e observações

- **Cache.** Features extraídas ficam em cache e são reaproveitadas. Se mudarmos
  qualquer parâmetro de `feature_extraction`, é obrigatório apagar o cache ou
  usar as flags:

  ```yaml
  redo_all: False
  redo_intermediate: False
  redo_cache: False
  ```

  Alternativa mais organizada: mudar o `cache_id` (ex. `cache0` → `cache1`) para
  cada configuração testada, mantendo os caches antigos. Isso vai importar muito
  no passo `06_Melhorias.md`.

- **Não versionar o dataset nem a pasta `output/`** no Git. Adicionar ao
  `.gitignore` do nosso repositório.

- A classe `Background` pode ser tratada como 11ª classe de saída ou com
  limiar sobre 10 classes — os próprios organizadores deixaram essa pergunta
  aberta em `docs/todo.txt`. O baseline usa as 11 classes. Vale citar na
  discussão crítica.
