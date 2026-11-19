#!/usr/bin/env bash
# Configura o framework BioDCASE-Tiny-2026 dentro da WSL (Ubuntu 24.04).
#
# O projeto roda em WSL porque o framework nao funciona no Windows: litert-torch
# nao tem wheel para a plataforma, e o tratamento de caminhos em datamodule.py
# usa strings cru como padrao de regex, o que quebra com barras invertidas.
# Ver Metodologia/00_Visao_Geral.md.
#
# Uso (dentro da WSL, como root):
#   bash setup_wsl.sh
set -euo pipefail

FW="/root/biodcase/BioDCASE-Tiny-2026"
DATASET="/mnt/c/Users/gabri/Desktop/Pucrs/9 - Semestre/BioAcustica/Dados"

cd "$FW"

# symlink para o dataset: evita o caminho com espacos e faz a subtracao de raiz
# do framework funcionar (com './Dados' o padrao de regex casa corretamente)
ln -sfn "$DATASET" ./Dados

# backup do config original, uma vez
[ -f config.yaml.orig ] || cp config.yaml config.yaml.orig

# aponta para o dataset
sed -i "s|root_path: '../2026/Data/BioDCASE_2026_Task_3_TinyML_Dataset_V1'|root_path: './Dados'|" config.yaml

# sem placa fisica: nao tentar deploy pela serial
sed -i 's|^skip_deployment_flag: False|skip_deployment_flag: True|' config.yaml

echo "=== config.yaml ==="
grep -n "root_path:" config.yaml | head -3
grep -n "^skip_deployment_flag" config.yaml
grep -n "use_cpu" config.yaml
echo
echo "=== dataset ==="
printf 'wavs encontrados: %s\n' "$(find -L ./Dados -name '*.wav' | wc -l)"
echo
echo "=== ambiente ==="
./.venv/bin/python --version
./.venv/bin/python - <<'PY'
import importlib.util as u
for m in ['torch','librosa','numba','soundfile','matplotlib','yaml','scipy',
          'sklearn','tqdm','jinja2','flatbuffers','docker','torchinfo',
          'litert_torch','ai_edge_litert','ai_edge_quantizer']:
    print(f'  {m:22s} {"ok" if u.find_spec(m) else "AUSENTE"}')
try:
    import torch
    print(f'\ntorch {torch.__version__} | CUDA: {torch.cuda.is_available()}')
    if torch.cuda.is_available():
        print('  device:', torch.cuda.get_device_name(0))
except Exception as e:
    print('torch indisponivel:', e)
PY
