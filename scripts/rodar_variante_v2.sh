#!/usr/bin/env bash
# Treina uma variante com o runner unificado (scheduler + melhor checkpoint).
#
# Uso: bash rodar_variante_v2.sh <nome> <modulo> <classe> <batch> <epocas> <cache_id> <flags>
# Ex:  bash rodar_variante_v2.sh S2b ... 16 120 cache0 "--fiel"
#      bash rodar_variante_v2.sh S3b ... 16 120 cache_pcen "--pcen --fiel"
set -euo pipefail

FW="/root/biodcase/BioDCASE-Tiny-2026"
REPO="/mnt/c/Users/gabri/Desktop/Pucrs/9 - Semestre/BioAcustica/Projeto_BioAcustics"

nome="$1"; modulo="$2"; classe="$3"; batch="${4:-16}"; epocas="${5:-120}"; cache="${6:-cache0}"; flags="${7:-}"

for f in "$REPO"/modelos/*.py; do
  [ -e "$f" ] && cp "$f" "$FW/pipeline_pytorch/"
done
cp "$REPO"/modelos/feature_handler_pcen.py "$FW/"
cp "$REPO"/modelos/treino_fiel.py          "$FW/"
cp "$REPO"/modelos/rodar_pipeline.py       "$FW/"

cd "$FW"

./.venv/bin/python - "$modulo" "$classe" "$batch" "$epocas" "$cache" <<'PY'
import sys, re, io
modulo, classe, batch, epocas, cache = sys.argv[1:6]
t = io.open('config.yaml', encoding='utf-8').read()
t = re.sub(r'(pytorch_framework:.*?model:\s*\n\s*module: )\S+', r'\g<1>' + modulo, t, flags=re.S)
t = re.sub(r'(pytorch_framework:.*?model:.*?\n\s*attr: )\S+', r'\g<1>' + classe, t, flags=re.S)
t = re.sub(r'(dataloader_train_kwargs:\s*\n\s*batch_size: )\d+', r'\g<1>' + batch, t)
t = re.sub(r'(dataloader_validation_and_test_kwargs:\s*\n\s*batch_size: )\d+', r'\g<1>' + batch, t)
t = re.sub(r'(model_training:\s*\n\s*num_epochs: )\d+', r'\g<1>' + epocas, t)
t = re.sub(r"(caching:\s*\n\s*root_path: '[^']*'\s*\n\s*cache_id: )'[^']*'", r"\g<1>'" + cache + "'", t)
io.open('config.yaml', 'w', encoding='utf-8').write(t)
print(f'config: {modulo}.{classe} batch={batch} epocas={epocas} cache={cache}')
PY

echo "############ TREINANDO $nome  flags=[$flags] ############"
# shellcheck disable=SC2086
./.venv/bin/python rodar_pipeline.py $flags 2>&1 \
  | grep -v "LiteRT-Torch\|ExportedProgram\|MLIR\|^(00:0" \
  | tee "/tmp/${nome}.log"

mkdir -p "$REPO/Resultados/fiel/$nome"
cp "/tmp/${nome}.log" "$REPO/Resultados/fiel/$nome/log_treino.txt"
cp config.yaml "$REPO/Resultados/fiel/$nome/config_usado.yaml"
cp output/04_reports/pytorch/cm_*.png "$REPO/Resultados/fiel/$nome/" 2>/dev/null || true
stat -c '%s  %n' output/03_models/pytorch/* > "$REPO/Resultados/fiel/$nome/tamanhos.txt" 2>/dev/null || true

echo "############ RESUMO $nome ############"
grep -E "Restaurando melhor|Top-1 accuracy|Area under ROC|model size|Quantization Ratio" "/tmp/${nome}.log" || true
