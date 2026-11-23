# Apresentação — 30 minutos

Fonte do deck publicado em
https://claude.ai/artifact/FKJpi9xXrQTmG41xBoFYA8

25 lâminas, com notas do apresentador em cada uma (o `<aside>` ao fim de cada
arquivo de slide). O deck exporta para PPTX e PDF pelo menu da própria página.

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
deck.json            índice: ordem, seções, tipografia
deck.css             estilos compartilhados
slides/<id>.html     uma lâmina por arquivo, com notas em <aside>
```
