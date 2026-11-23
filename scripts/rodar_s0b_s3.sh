#!/usr/bin/env bash
# Controle com hiperparametros casados (S0b) e a variante combinada (S3).
set -euo pipefail
S="/mnt/c/Users/gabri/Desktop/Pucrs/9 - Semestre/BioAcustica/Projeto_BioAcustics/scripts"

# S0b: arquitetura baseline + log-mel, mas com os hiperparametros do Lite-Perch.
# E o controle que faltava: sem ele, S1 e S2 confundem o efeito estudado com a
# mudanca de batch (32->16) e de epocas (100->120).
bash "$S/rodar_variante.sh" "S0b_baseline_hp_liteperch" \
     "pipeline_pytorch.model_tiny_ml" "Baseline" 16 120 "cache0"

# S3: PCEN + arquitetura Lite-Perch, sem professor
bash "$S/rodar_variante_pcen.sh" "S3_PCEN_LitePerch" \
     "pipeline_pytorch.model_lite_perch" "LitePerch" 16 120 "cache_pcen"
