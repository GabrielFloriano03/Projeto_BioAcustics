# Plano reduzido — apresentação em ~2 semanas

Definido em 19/11/2026, para apresentação por volta de **03/12/2026**.

Este arquivo tem precedência sobre o escopo descrito nos passos 05 a 08 enquanto
o prazo for este. Os passos originais seguem válidos como referência.

## Princípio de corte

Os critérios de avaliação são uso do tempo, domínio do conteúdo e conteúdo
completo e didático. **Nenhum é score.** Com prazo curto, a prioridade é ter
poucos resultados que sabemos explicar inteiramente, em vez de muitos resultados
mal compreendidos.

Um trabalho que reproduz o baseline, mede duas variantes e analisa os erros a
fundo apresenta melhor do que um que tenta cinco experimentos e não fecha
nenhum.

## O que fica DENTRO

| # | Tarefa | Por quê |
|---|---|---|
| 1 | Ambiente WSL funcionando | bloqueante para `.tflite` e para os caminhos do framework |
| 2 | Reproduzir o baseline (passo 03) | é a espinha dorsal; sem isso não há comparação |
| 3 | Implementar PCEN e a arquitetura Lite-Perch | a replicação propriamente dita |
| 4 | **Tabela S: PCEN e arquitetura sem professor** | a contribuição original, e não depende do Perch 2.0 |
| 5 | E1 — calibração de limiar por classe | custo quase zero, e a hipótese é forte (56% acc com 0,89 AUC) |
| 6 | Matriz de confusão + 5 espectrogramas de erro | o que torna a apresentação didática |
| 7 | Tabela comparativa + gráfico de Pareto | o slide central |
| 8 | Apresentação ensaiada | critério explícito de avaliação |

## O que fica FORA

| Tarefa | Motivo do corte |
|---|---|
| Destilação com Perch 2.0 (linhas R1–R4) | instalar e rodar o Perch é risco alto para o prazo; não é necessário para a pergunta original |
| Dados externos (86,3k clipes Xeno-canto + 10k TAU) | volume inviável |
| E2 — varredura de parâmetros de feature | só se sobrar tempo; cada variação exige recache |
| E3 — augmentação | evidência contraditória na literatura; discussão em vez de experimento |
| E4 — poda e destilação para compressão | escopo próprio |
| E5 — fluxo espectral (Oguamanam 2025) | exigiria C++ embarcado |
| Compra da placa ESP32-S3 | decidido que não |

Os itens cortados **entram na apresentação como trabalho futuro**, com
justificativa técnica. Isso é conteúdo, não lacuna.

## Cronograma

### Semana 1 (19/11 a 26/11)

| Dia | Tarefa |
|---|---|
| 19–20/11 | WSL: Ubuntu 24.04, Python 3.12, venv, requirements corrigido com `litert-torch` |
| 20/11 | Rodar `datamodule.py`: features em cache + espectrograma por classe |
| 21–22/11 | Reproduzir o baseline; preencher a tabela do passo 03; rodar 3 vezes (sem seed fixa) |
| 23–25/11 | Implementar PCEN no `feature_handler.py` e a arquitetura Lite-Perch; conferir contagem de 81,5k parâmetros |
| 26/11 | Tabela S: S1 (baseline + PCEN), S2 (arquitetura), S3 (PCEN + arquitetura) |

### Semana 2 (27/11 a 03/12)

| Dia | Tarefa |
|---|---|
| 27/11 | E1 — calibração de limiar sobre o melhor modelo |
| 28/11 | Exportar `.tflite`, quantizar, registrar tamanho e MACs; rodar `compile_embedded_src_code.py` |
| 29–30/11 | Matriz de confusão, seleção e plotagem dos erros, verificação das hipóteses biológicas |
| 01/12 | Tabela comparativa final e gráfico de Pareto |
| 02/12 | Montar os slides |
| 03/12 | Ensaiar com cronômetro, duas vezes |

## Ponto de decisão em 26/11

Se a tabela S não estiver pronta em 26/11, cortar também o E1 e ir direto para
análise de erro e apresentação, usando só o baseline reproduzido e a replicação
parcial. **Melhor apresentar menos com domínio total do que mais sem fechar.**

## Mensagem central da apresentação

Já está definida, e não depende de quanto experimento conseguirmos rodar:

> A tarefa é sobre o trade-off entre acurácia e custo computacional. As
> submissões de maior acurácia do desafio levam de 9 a 38 segundos para
> processar 3 segundos de áudio — dez vezes mais lento que tempo real, num
> dispositivo de campo movido a bateria. Elas otimizaram a métrica e abandonaram
> o problema. Nosso trabalho mede quanto do ganho se obtém mantendo a restrição.

Isso se sustenta com os números oficiais publicados, mesmo que nossos próprios
experimentos rendam pouco.
