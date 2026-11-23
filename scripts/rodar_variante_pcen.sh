#!/usr/bin/env bash
# Treina uma variante com frontend PCEN e arquiva os resultados.
#
# Uso: bash rodar_variante_pcen.sh <nome> <modulo> <classe> <batch> <epocas> <cache_id>
set -euo pipefail

FW="/root/biodcase/BioDCASE-Tiny-2026"
REPO="/mnt/c/Users/gabri/Desktop/Pucrs/9 - Semestre/BioAcustica/Projeto_BioAcustics"

nome="$1"; modulo="$2"; classe="$3"; batch="${4:-16}"; epocas="${5:-120}"; cache="${6:-cache_pcen}"

for f in "$REPO"/modelos/*.py; do
  [ -e "$f" ] && cp "$f" "$FW/pipeline_pytorch/"
done
# o handler e o runner ficam na raiz do framework (import de topo)
cp "$REPO/modelos/feature_handler_pcen.py" "$FW/"
cp "$REPO/modelos/rodar_com_pcen.py" "$FW/"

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
# cache proprio: features PCEN nao podem reusar o cache do log-mel
t = re.sub(r"(caching:\s*\n\s*root_path: '[^']*'\s*\n\s*cache_id: )'[^']*'", r"\g<1>'" + cache + "'", t)
io.open('config.yaml', 'w', encoding='utf-8').write(t)
print(f'config: {modulo}.{classe} batch={batch} epocas={epocas} cache={cache}')
PY

grep -A2 '  model:' config.yaml | head -4
grep -A2 '  caching:' config.yaml | head -3

echo "############ TREINANDO $nome (PCEN) ############"
./.venv/bin/python rodar_com_pcen.py 2>&1 \
  | grep -v "LiteRT-Torch\|ExportedProgram\|MLIR\|^(00:0" \
  | tee "/tmp/${nome}.log"

mkdir -p "$REPO/Resultados/lite_perch/$nome"
cp "/tmp/${nome}.log" "$REPO/Resultados/lite_perch/$nome/log_treino.txt"
cp config.yaml "$REPO/Resultados/lite_perch/$nome/config_usado.yaml"
cp output/04_reports/pytorch/cm_*.png "$REPO/Resultados/lite_perch/$nome/" 2>/dev/null || true
stat -c '%s  %n' output/03_models/pytorch/* > "$REPO/Resultados/lite_perch/$nome/tamanhos.txt" 2>/dev/null || true

echo "############ RESUMO $nome ############"
grep -E "Top-1 accuracy|Area under ROC|model size|Quantization Ratio" "/tmp/${nome}.log" || true
echo "--- melhor acuracia de validacao ---"
grep -o 'acc: 0\.[0-9]*' "/tmp/${nome}.log" | sort -t. -k2 -rn | head -1
