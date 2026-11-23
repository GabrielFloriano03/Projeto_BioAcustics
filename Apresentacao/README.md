# Apresentação — 30 minutos

**Arquivo para apresentar: `Apresentacao_BioDCASE_Tarefa3.pptx`** — 25 lâminas,
16:9, com notas do apresentador em todas. Verificado abrindo no PowerPoint 16
sem reparo.

Gerado por `scripts/gerar_pptx.py`. O conteúdo visual é definido no próprio
script; as notas são lidas dos `<aside>` em `slides/*.html`, para não existirem
duas fontes do mesmo texto. Para regerar:

```
python scripts/gerar_pptx.py
```

A pasta `slides/` e `deck.json` / `deck.css` são a fonte do mesmo deck publicado
como artifact em https://claude.ai/artifact/FKJpi9xXrQTmG41xBoFYA8

## Orçamento de tempo

| Bloco | Lâminas | Tempo |
|---|---|---|
| 1 · O problema | cover – edge | 5 min |
| 2 · Fundamentos | mcu – metricas | 5 min |
| 3 · Desafio e baseline | desafio – reproducao | 4 min |
| 4 · Metodologia | oficiais – protocolo | 7 min |
| 5 · Resultados | tabela-s – erros | 5 min |
| 6 · Discussão crítica | licoes – fim | 4 min |

## Momentos marcados

- **`baseline`** — parar e perguntar à turma o que significa acurácia de 56%
  com ROC AUC de 0,89. É o melhor momento didático da apresentação.
- **`critica-tempo`** — a crítica central, que se sustenta só com os números
  oficiais publicados.
- **`pcen`** — assumir que uma hipótese nossa foi derrubada. Retomar a lâmina
  `ruido`, onde a previmos em voz alta.

## Estrutura dos arquivos

```
Apresentacao_BioDCASE_Tarefa3.pptx   o arquivo para apresentar
img/                                 imagens usadas nas lâminas
deck.json                            índice: ordem, seções, tipografia
deck.css                             estilos compartilhados
slides/<id>.html                     fonte do artifact; as notas vêm daqui
```
