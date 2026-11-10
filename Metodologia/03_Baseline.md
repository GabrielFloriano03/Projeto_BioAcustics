# 03 — Reproduzir o Baseline Oficial

## Objetivo

Rodar o pipeline oficial de ponta a ponta e confirmar que chegamos aos números
publicados pelos organizadores. **Este é o passo mais importante do projeto.**

Se os nossos números não fecharem com os oficiais, descobrir por quê antes de
avançar. Em banca, "reproduzimos exatamente o baseline e sabemos explicar cada
número" vale mais que "fizemos algo melhor mas não sabemos comparar".

## Pré-requisitos

- `01_Ambiente.md` e `02_Dados.md` concluídos

## Números a reproduzir

Reportados pelos organizadores no conjunto de validação, framework PyTorch:

| Métrica | Oficial | Nosso | Diferença |
|---|---|---|---|
| Acurácia top-1 (inference) | 0,5647 | | |
| ROC AUC (inference) | 0,8921 | | |
| Tamanho (inference) | 393.109 B | | |
| MACs (inference) | 23.326.923 | | |
| Acurácia top-1 (embedding) | 0,5628 | | |
| ROC AUC (embedding) | 0,8923 | | |
| Tamanho (embedding) | 111.408 B | | |
| MACs (embedding) | 23.315.232 | | |
| Tempo setup | 4,48 ms | só com placa | |
| Tempo pré-processamento | 401,13 ms | só com placa | |
| Tempo modelo | 1.484,52 ms | só com placa | |
| Tempo total | 1.890,13 ms | só com placa | |
| Pico de RAM | 202.540 B | só com placa | |

Preencher a coluna "Nosso" conforme rodarmos. As cinco últimas linhas só são
obtidas com a placa física — ver `00_Visao_Geral.md`.

## Passos

### 1. Rodar o pipeline completo

```bash
python biodcase2026_tiny_ml_pytorch.py
```

Isso executa, em sequência: pré-processamento → extração de features → treino →
quantização → geração do código embarcado → (deploy, se habilitado).

Configuração do baseline, já presente no `config.yaml`:

```yaml
pytorch_framework:
  model:
    module: pipeline_pytorch.model_tiny_ml
    attr: Baseline
    kwargs:
      criterion: {'module': 'torch.nn', 'attr': 'CrossEntropyLoss'}
      optimizer: {'module': 'torch.optim', 'attr': 'Adam',
                  'kwargs': {'lr': 0.001, 'betas': [0.9, 0.999]}}
  model_training:
    num_epochs: 100
  dataloader_train_kwargs:
    batch_size: 32
    shuffle: true
```

### 2. Avaliar os modelos treinados

```bash
python model_evaluation.py
```

Avalia tudo que está salvo em `./output/03_models/` quanto a desempenho de
classificação.

### 3. Localizar os relatórios

| Caminho | Conteúdo |
|---|---|
| `./output/03_models/pytorch` | modelos `.pth` e `.tflite` |
| `./output/04_reports/pytorch/monitor_report.yaml` | métricas de recurso (requer deploy) |
| `./output/05_generated_embedded_code/src/` | código C++ gerado para o ESP32 |

### 4. Entender a arquitetura do baseline

Ler `pipeline_pytorch/model_tiny_ml.py`, classe `Baseline`. Precisamos saber
descrever na apresentação:

- A sequência de camadas
- Onde está a separação entre *embedding model* e *inference model*
- Por que o inference model (393 KB) é 3,5× maior que o embedding model (111 KB)
  apesar de terem praticamente os mesmos MACs

Essa última pergunta é boa para a apresentação: a diferença de tamanho com MACs
quase idênticos indica que o peso está concentrado em camadas densas finais, que
custam memória mas pouca computação.

### 5. Registrar tudo no nosso repositório

Salvar em `Resultados/baseline/`:

- Tabela acima preenchida
- Log do treino
- Curva de perda e acurácia por época
- Comando e `config.yaml` exatos usados

## Critério de conclusão

- O pipeline roda do início ao fim sem erro
- Acurácia e ROC AUC estão próximos dos oficiais (ver tolerância abaixo)
- O arquivo `.tflite` foi gerado e seu tamanho em bytes está documentado
- Sabemos descrever a arquitetura do baseline em voz alta

## Riscos e observações

- **Tolerância esperada.** O `config.yaml` do PyTorch não fixa seed (só o
  framework TensorFlow tem `seed: 42`). Então acurácia idêntica é improvável;
  variação de 1 a 3 pontos percentuais é normal. O que deve fechar **exatamente**
  é o tamanho do modelo e os MACs, que não dependem de aleatoriedade.
- **Se a diferença for grande** (mais de ~5 pontos), investigar nesta ordem:
  número de épocas efetivamente rodadas, se o cache de features foi gerado com os
  parâmetros corretos, e se o split de validação está correto.
- **Rodar mais de uma vez.** Como não há seed fixa, treinar 3 vezes e reportar
  média e desvio é mais honesto que reportar uma execução só. Isso também é
  argumento de qualidade na apresentação.
- **Acurácia de 56% em 11 classes** é baixa, mas o ROC AUC de 0,89 é alto. Isso
  significa que o modelo ordena bem as classes mas erra o argmax — sinal de
  problema de calibração de limiar, não de representação. Guardar essa observação
  para `06_Melhorias.md`: ela aponta uma melhoria barata.
