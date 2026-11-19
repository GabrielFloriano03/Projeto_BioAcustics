"""
Conta parametros e MACs de um modelo do framework BioDCASE-Tiny-2026.

O pipeline nao imprime MACs, embora a metrica conste na tabela oficial
(23.326.923 para o baseline). Como decidimos usar MACs como eixo de custo
computacional no lugar dos milissegundos (sem a placa ESP32-S3, ver
Metodologia/07_Avaliacao.md), precisamos calcula-los por conta propria.

Usa o count_params() / count_operations() do proprio ModelBase, que por baixo
chama torchinfo.

Uso (na WSL):
  python contar_macs.py <dir_framework> [modulo] [classe]
  python contar_macs.py /root/biodcase/BioDCASE-Tiny-2026
  python contar_macs.py /root/biodcase/BioDCASE-Tiny-2026 \
      pipeline_pytorch.model_lite_perch LitePerch
"""
import importlib
import os
import sys
from pathlib import Path

import yaml


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return 1

    framework_dir = Path(sys.argv[1]).resolve()
    module_name = sys.argv[2] if len(sys.argv) > 2 else 'pipeline_pytorch.model_tiny_ml'
    class_name = sys.argv[3] if len(sys.argv) > 3 else 'Baseline'

    os.chdir(framework_dir)
    sys.path.insert(0, str(framework_dir))

    cfg = yaml.safe_load(open('./config.yaml', encoding='utf-8'))
    model_cfg = cfg['pytorch_framework']['model']

    # forca CPU: evita disputar a GPU com um treino em andamento
    model_cfg = dict(model_cfg)
    model_cfg['kwargs'] = dict(model_cfg.get('kwargs', {}))
    model_cfg['kwargs']['device'] = {'use_cpu': True, 'device_name': 'cpu'}
    model_cfg['kwargs']['verbose'] = False

    # shape vindo do datamodule: (canais, mel, frames)
    input_shape = (1, 40, 133)
    num_classes = 11

    klass = getattr(importlib.import_module(module_name), class_name)
    model = klass(model_cfg, input_shape=input_shape, num_classes=num_classes)

    params = model.count_params()
    macs = model.count_operations()

    print(f'modelo         : {module_name}.{class_name}')
    print(f'input_shape    : {input_shape}')
    print(f'num_classes    : {num_classes}')
    print(f'parametros     : {params:,}')
    print(f'MACs           : {macs:,}')
    print(f'tamanho float32: {params * 4:,} bytes  ({params * 4 / 1024:.2f} KiB)')

    if class_name == 'Baseline':
        print()
        print('--- comparacao com o oficial ---')
        print(f'MACs oficiais  : 23,326,923')
        print(f'MACs nossos    : {macs:,}')
        d = (macs - 23_326_923) / 23_326_923 * 100
        print(f'diferenca      : {d:+.2f}%')

    return 0


if __name__ == '__main__':
    raise SystemExit(main())
