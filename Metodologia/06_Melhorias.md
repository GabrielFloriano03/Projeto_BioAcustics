# 06 — Experimentos de Melhoria

## Objetivo

Testar modificações sobre a solução replicada, uma variável por vez, buscando
melhor acurácia ou melhor eficiência.

## Pré-requisitos

- `05_Replicacao.md` concluído

## Regra metodológica

**Uma variável por experimento.** Cada experimento altera exatamente uma coisa
em relação a uma referência fixa, e tudo é registrado: config usado, `cache_id`,
resultado. Sem isso, não conseguimos atribuir ganho a causa nenhuma — e é
exatamente isso que a apresentação precisa demonstrar.

Escolher **três ou quatro** experimentos, não dez. Profundidade vale mais que
quantidade.

## Experimentos candidatos

### E1 — Calibração de limiar por classe

**Hipótese.** O baseline tem acurácia de 56% mas ROC AUC de 0,89. Essa combinação
indica que o modelo *ordena* bem as classes mas erra o `argmax`. Se for isso,
ajustar limiares por classe melhora a acurácia sem tocar na arquitetura — ou
seja, **ganho com custo computacional zero no dispositivo**.

**Como.** Sobre as saídas já calculadas do modelo treinado, otimizar limiares por
classe no conjunto de validação.

**Por que começar por aqui.** É o experimento mais barato do projeto, não exige
retreinar nada, e se a hipótese estiver certa é o resultado mais elegante do
trabalho: mostra que parte do problema não era o modelo.

### E2 — Parâmetros de feature extraction

**O frontend passou a ser o gargalo.** No relatório de Hai et al., o modelo deles
leva **92,72 ms** de inferência, mas o total na tabela oficial é 664,36 ms — ou
seja, cerca de 570 ms são frontend e setup. Depois de encolher o modelo, **o
pré-processamento custa 6× mais que a rede.** É aqui que está o ganho restante,
e nenhuma equipe atacou isso.

**Hipótese.** O baseline usa 40 canais mel entre 125 Hz e 7.500 Hz, janela de
4096 amostras (~171 ms a 24 kHz) e passo de 512. Isso é genérico. Canto de ave
europeu concentra energia aproximadamente entre 2 e 8 kHz — a equipe de Martin,
em 2025, restringiu a faixa a 3–8 kHz com base em literatura ornitológica.
Guimarães & Falk foram no sentido oposto, ampliando para 50–12000 Hz.

**Como.** Variar, em experimentos separados:

```yaml
feature_extraction:
  mel_n_channels: 40      # testar 20, 32, 64
  mel_low_hz: 125         # testar 1000, 2000
  mel_high_hz: 7500       # manter ou reduzir
  window_len: 4096        # testar 2048, 1024
  window_stride: 512
```

**Por que vale.** Reduzir canais mel e encurtar a janela diminui diretamente o
custo de pré-processamento, que no baseline é de 401 ms — mais de 20% do tempo
total. É melhoria de eficiência que não depende da arquitetura.

**Atenção.** Trocar o `cache_id` a cada variação (ver `02_Dados.md`).

### E3 — Augmentação de dados

**Hipótese.** O dataset tem apenas 200 amostras de treino por classe, então
augmentação deveria ajudar. **Mas a evidência na literatura é contraditória**, o
que torna isto uma pergunta real e não um ganho garantido:

| Fonte | Achado |
|---|---|
| Londono (2025) | +3,5 pontos com pitch shift ±2 semitons e ruído branco (97,98% vs 94,49%) |
| Hai et al. (2026) | usou SpecAugment "durante o desenvolvimento" — sem quantificar |
| Guimarães & Falk (2026) | treinou **sem augmentação** e declara que "heavy augmentation... did not lead to final performance improvements" |

Vale notar que a tarefa de 2025 era detecção binária de uma espécie, e a de 2026
é classificação de 11 classes — pode ser que augmentação ajude num regime e não
no outro. Testar e reportar qual dos dois achados se confirma aqui já é
contribuição.

**Como.** Implementar no datamodule ou no dataloader: pitch shift, adição de
ruído, mascaramento em tempo e frequência (SpecAugment), mixup.

**Por que vale.** É uma melhoria que **não custa nada no dispositivo** — acontece
só no treino. Para esta tarefa, isso é a categoria ideal de ganho.

### E4 — Compressão do modelo

**Hipótese.** O baseline tem 393 KB, dos quais o embedding model é só 111 KB —
isto é, a maior parte do tamanho está nas camadas finais, que custam memória mas
pouca computação. Há margem clara para compressão.

**Como.** Em 2025 a equipe de Naveen combinou destilação de conhecimento, poda
por magnitude e treino com consciência de quantização. Testar essas técnicas
isoladamente, não em bloco.

**Por que vale.** Ataca diretamente a métrica de tamanho, que é uma das
avaliadas e que conseguimos medir sem a placa.

## Sobre a ideia de fluxo espectral

A proposta original mencionava portar a abordagem de fluxo espectral de
Oguamanam et al. (2025) — 1.848 bytes de modelo, 780 bytes de RAM — para as 11
classes de 2026.

**Essa ideia enfrenta um obstáculo concreto que descobrimos no repositório:**

O README dos organizadores afirma que escrever features próprias exige
implementar uma versão numericamente equivalente no alvo embarcado, e que isso
"é um empreendimento não trivial"; eles recomendam explicitamente ficar nas
features já implementadas. O `docs/todo.txt` confirma: *"until now only log mel
spec features are the ones that can be used without coding the embedded"*.

Ou seja: fluxo espectral exigiria escrever C++ para o ESP32 e provar
equivalência numérica com a implementação em Python. Fora do escopo de um
semestre a dois.

**Caminho viável:** testar a hipótese **apenas no host**, sem deploy. Treinar um
classificador sobre features de fluxo espectral calculadas em Python, medir
acurácia e tamanho do modelo, e reportar o resultado como **estudo exploratório**,
dizendo claramente que a versão embarcada não foi implementada e, portanto, os
tempos de 2025 não são comparáveis.

Isso ainda responde à pergunta científica interessante — *features de baixo custo
sobrevivem ao salto de 1 classe binária para 11 classes?* — sem prometer o que
não dá para entregar. E os dois desfechos rendem discussão:

- Se a acurácia se mantiver razoável, mostramos que o campo pode ter deixado
  passar uma solução ultraleve, e justificamos trabalho futuro na implementação
  embarcada.
- Se cair muito, caracterizamos *por que* features manuais não escalam com o
  número de classes — achado igualmente válido e didaticamente melhor.

Tratar como **experimento opcional (E5)**, a ser feito só se E1–E4 estiverem
concluídos e houver tempo.

## Planilha de registro

Manter em `Resultados/experimentos.md`:

| ID | O que mudou | Acurácia | ROC AUC | Tamanho | MACs | cache_id | Obs |
|---|---|---|---|---|---|---|---|
| REF | replicação do passo 05 | | | | | | referência |
| E1 | limiar por classe | | | | | | |
| E2a | mel_n_channels: 20 | | | | | | |
| E2b | mel_low_hz: 2000 | | | | | | |
| E3 | augmentação | | | | | | |
| E4 | quantização/poda | | | | | | |

## Critério de conclusão

- Pelo menos três experimentos executados e registrados
- Cada um comparável à referência por mudar só uma variável
- Sabemos dizer quais ganhos custam recurso no dispositivo e quais são de graça

## Riscos e observações

- **O conjunto de validação tem 50 amostras por classe.** Isso é pouco: uma
  diferença de 1 ou 2 pontos de acurácia pode ser ruído. Antes de declarar
  melhoria, rodar o experimento mais de uma vez e comparar com a variação entre
  execuções da própria referência. Sem isso, corremos o risco de apresentar ruído
  como resultado.
- **Risco de sobreajuste à validação.** Como não temos o test set oculto, cada
  decisão tomada olhando a validação nos aproxima de otimizar para ela. Limitar o
  número de experimentos é também proteção metodológica, não só de tempo.
- **Separar as duas naturezas de ganho.** Melhorias que custam recurso no
  dispositivo (arquitetura maior) e melhorias que não custam nada (augmentação,
  limiar, features mais baratas) não são equivalentes nesta tarefa. Essa
  distinção é o eixo da discussão crítica.
