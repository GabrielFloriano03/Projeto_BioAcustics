#!/usr/bin/env bash
# Reexecuta a tabela S inteira com o protocolo fiel ao relatorio:
# cosine schedule com warmup de 5 epocas + exportacao do melhor checkpoint.
set -euo pipefail
S="/mnt/c/Users/gabri/Desktop/Pucrs/9 - Semestre/BioAcustica/Projeto_BioAcustics/scripts"
V="$S/rodar_variante_v2.sh"

bash "$V" "S0b_fiel" "pipeline_pytorch.model_tiny_ml"    "Baseline"  16 120 "cache0"     "--fiel"
bash "$V" "S1_fiel"  "pipeline_pytorch.model_tiny_ml"    "Baseline"  16 120 "cache_pcen" "--pcen --fiel"
bash "$V" "S2_fiel"  "pipeline_pytorch.model_lite_perch" "LitePerch" 16 120 "cache0"     "--fiel"
bash "$V" "S3_fiel"  "pipeline_pytorch.model_lite_perch" "LitePerch" 16 120 "cache_pcen" "--pcen --fiel"

echo "######## TABELA S FIEL - RESUMO ########"
for n in S0b_fiel S1_fiel S2_fiel S3_fiel; do
  echo "--- $n ---"
  grep -E "Restaurando melhor|Top-1 accuracy|Area under ROC" "/tmp/${n}.log" | head -5
done
