#!/usr/bin/env bash
# Repeticoes da tabela S fiel. Sem seed fixa, execucao unica nao sustenta
# conclusao -- e as conclusoes mudaram entre os protocolos.
set -euo pipefail
S="/mnt/c/Users/gabri/Desktop/Pucrs/9 - Semestre/BioAcustica/Projeto_BioAcustics/scripts"
V="$S/rodar_variante_v2.sh"

for r in 2 3; do
  bash "$V" "S0b_fiel_r${r}" "pipeline_pytorch.model_tiny_ml"    "Baseline"  16 120 "cache0"     "--fiel"
  bash "$V" "S1_fiel_r${r}"  "pipeline_pytorch.model_tiny_ml"    "Baseline"  16 120 "cache_pcen" "--pcen --fiel"
  bash "$V" "S2_fiel_r${r}"  "pipeline_pytorch.model_lite_perch" "LitePerch" 16 120 "cache0"     "--fiel"
  bash "$V" "S3_fiel_r${r}"  "pipeline_pytorch.model_lite_perch" "LitePerch" 16 120 "cache_pcen" "--pcen --fiel"
done

echo "######## REPETICOES - RESUMO ########"
for r in 2 3; do
  for n in S0b S1 S2 S3; do
    printf '%-14s ' "${n}_r${r}"
    grep -E "Restaurando melhor" "/tmp/${n}_fiel_r${r}.log" | head -1
  done
done
