#!/usr/bin/env bash
# Treina uma variante da tabela S e arquiva os resultados.
#
# Uso: bash rodar_variante.sh <nome> <modulo> <classe> <batch> <epocas>
# Ex:  bash rodar_variante.sh S2_LitePerch pipeline_pytorch.model_lite_perch LitePerch 16 120
set -euo pipefail

FW="/root/biodcase/BioDCASE-Tiny-2026"
REPO="/mnt/c/Users/gabri/Desktop/Pucrs/9 - Semestre/BioAcustica/Projeto_BioAcustics"

nome="$1"; modulo="$2"; classe="$3"; batch="${4:-16}"; epocas="${5:-120}"

# sincroniza o modelo versionado no nosso repo para dentro do framework
for f in "$REPO"/modelos/*.py; do
  [ -e "$f" ] && cp "$f" "$FW/pipeline_pytorch/"
done

cd "$FW"
cp config.yaml "/tmp/config_backup_$$.yaml"

./.venv/bin/python - "$modulo" "$classe" "$batch" "$epocas" <<'PY'
import sys, re, io
modulo, classe, batch, epocas = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
t = io.open('config.yaml', encoding='utf-8').read()
# bloco pytorch_framework.model
t = re.sub(r'(pytorch_framework:.*?model:\s*\n\s*module: )\S+', r'\g<1>' + modulo, t, flags=re.S)
t = re.sub(r'(pytorch_framework:.*?model:.*?\n\s*attr: )\S+', r'\g<1>' + classe, t, flags=re.S)
# batch size apenas no bloco de treino
t = re.sub(r'(dataloader_train_kwargs:\s*\n\s*batch_size: )\d+', r'\g<1>' + batch, t)
t = re.sub(r'(dataloader_validation_and_test_kwargs:\s*\n\s*batch_size: )\d+', r'\g<1>' + batch, t)
t = re.sub(r'(model_training:\s*\n\s*num_epochs: )\d+', r'\g<1>' + epocas, t)
io.open('config.yaml', 'w', encoding='utf-8').write(t)
print(f'config: {modulo}.{classe}  batch={batch}  epocas={epocas}')
PY

grep -A2 '  model:' config.yaml | head -4
grep -A1 'dataloader_train_kwargs' config.yaml | head -2
grep -A1 '^  model_training' config.yaml | head -2

echo "############ TREINANDO $nome ############"
./.venv/bin/python biodcase2026_tiny_ml_pytorch.py 2>&1 \
  | grep -v "LiteRT-Torch\|ExportedProgram\|MLIR\|^(00:0" \
  | tee "/tmp/${nome}.log"

mkdir -p "$REPO/Resultados/lite_perch/$nome"
cp "/tmp/${nome}.log" "$REPO/Resultados/lite_perch/$nome/log_treino.txt"
cp config.yaml "$REPO/Resultados/lite_perch/$nome/config_usado.yaml"
cp output/04_reports/pytorch/cm_*.png "$REPO/Resultados/lite_perch/$nome/" 2>/dev/null || true
stat -c '%s  %n' output/03_models/pytorch/* > "$REPO/Resultados/lite_perch/$nome/tamanhos.txt" 2>/dev/null || true

echo "############ RESUMO $nome ############"
grep -E "Top-1 accuracy|Area under ROC|model size|Quantization Ratio" "/tmp/${nome}.log" || true
echo "--- melhor acuracia de validacao durante o treino ---"
grep -o 'acc: 0\.[0-9]*' "/tmp/${nome}.log" | sort -t. -k2 -rn | head -1
