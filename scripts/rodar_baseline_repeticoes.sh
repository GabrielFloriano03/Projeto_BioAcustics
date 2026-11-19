#!/usr/bin/env bash
# Repete a execucao do baseline e arquiva os artefatos de cada run.
#
# O config.yaml do framework PyTorch nao fixa seed, entao uma execucao so nao
# basta: precisamos de media e desvio. Ver Metodologia/03_Baseline.md.
#
# Uso (na WSL, como root):  bash rodar_baseline_repeticoes.sh <primeira> <ultima>
set -euo pipefail

FW="/root/biodcase/BioDCASE-Tiny-2026"
DEST="/mnt/c/Users/gabri/Desktop/Pucrs/9 - Semestre/BioAcustica/Projeto_BioAcustics/Resultados/baseline"

primeira="${1:-2}"
ultima="${2:-3}"

cd "$FW"

for run in $(seq "$primeira" "$ultima"); do
  echo "############ RUN $run ############"
  ./.venv/bin/python biodcase2026_tiny_ml_pytorch.py 2>&1 \
    | grep -v "LiteRT-Torch\|ExportedProgram\|MLIR\|^(00:0" \
    | tee "/tmp/run${run}.log"

  mkdir -p "$DEST/run${run}"
  cp /tmp/run${run}.log                              "$DEST/run${run}/log_treino.txt"
  cp output/04_reports/pytorch/cm_Baseline.png       "$DEST/run${run}/" 2>/dev/null || true
  stat -c '%s  %n' output/03_models/pytorch/Baseline.pth \
                   output/03_models/pytorch/Baseline.tflite \
    > "$DEST/run${run}/tamanhos.txt"

  echo "--- run $run arquivada ---"
  grep -E "Top-1 accuracy|Area under ROC|model size|Quantization Ratio" "/tmp/run${run}.log" || true
done

echo "############ RESUMO ############"
for run in $(seq "$primeira" "$ultima"); do
  echo "run $run:"
  grep -E "Top-1 accuracy|Area under ROC" "/tmp/run${run}.log" | sed 's/^/  /'
done
