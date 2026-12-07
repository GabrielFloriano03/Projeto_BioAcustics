#!/usr/bin/env bash
# Refaz S1 e S3 com o PCEN corrigido (conferencia de 07/12/2026), nas duas
# escalas de entrada, ja que o relatorio nao especifica nenhuma delas.
#   u = audio em [-1, 1]        (PCEN_ESCALA=unitaria)
#   i = escala do arquivo int16 (PCEN_ESCALA=int16)
# Nas duas, o filtro parte do primeiro quadro (PCEN_INICIO=primeiro_quadro),
# o que elimina o "comeco apagado" dos treinos S1/S3 de 23/11.
# Tres execucoes de cada, mesmo protocolo fiel da tabela S.
set -euo pipefail
S="/mnt/c/Users/gabri/Desktop/Pucrs/9 - Semestre/BioAcustica/Projeto_BioAcustics/scripts"
V="$S/rodar_variante_v2.sh"
export PCEN_INICIO=primeiro_quadro

for r in 1 2 3; do
  suf=""; [ "$r" -gt 1 ] && suf="_r${r}"
  for e in u i; do
    if [ "$e" = u ]; then export PCEN_ESCALA=unitaria; else export PCEN_ESCALA=int16; fi
    bash "$V" "S1${e}_fiel${suf}" "pipeline_pytorch.model_tiny_ml"    "Baseline"  16 120 "cache_pcen_pq_${e}" "--pcen --fiel"
    bash "$V" "S3${e}_fiel${suf}" "pipeline_pytorch.model_lite_perch" "LitePerch" 16 120 "cache_pcen_pq_${e}" "--pcen --fiel"
  done
done

echo "######## PCEN CORRIGIDO - RESUMO ########"
for e in u i; do
  for n in S1 S3; do
    for suf in "" _r2 _r3; do
      printf '%-16s ' "${n}${e}_fiel${suf}"
      grep -E "Restaurando melhor" "/tmp/${n}${e}_fiel${suf}.log" | head -1
    done
  done
done
