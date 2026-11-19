"""
Inspeciona o dataset do BioDCASE 2026 Task 3 (passo 02 da metodologia).

Roda o DatamoduleTinyMl do framework oficial, que faz pre-processamento e
extracao de features, e salva um espectrograma por classe em PNG.

Diferenca em relacao a rodar `python datamodule.py` direto: aquele script usa
show_plot_flag=True, que chama plt.show() (bloqueante, abre janela) e
sounddevice.play(). Aqui usamos o backend Agg e salvamos em arquivo.

Uso (de qualquer lugar):
  python scripts/inspecionar_dados.py <dir_framework> [<dir_saida>]
"""
import os
import sys
from pathlib import Path

import matplotlib
matplotlib.use('Agg')          # antes de importar plots: sem janela, sem PyQt

import numpy as np
import yaml


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return 1

    framework_dir = Path(sys.argv[1]).resolve()
    out_dir = Path(sys.argv[2]).resolve() if len(sys.argv) > 2 else Path.cwd() / 'Resultados' / 'inspecao_dados'
    out_dir.mkdir(parents=True, exist_ok=True)

    # o framework resolve caminhos relativos ao cwd
    os.chdir(framework_dir)
    sys.path.insert(0, str(framework_dir))

    from datamodule import DatamoduleTinyMl
    from plots import plot_waveform_and_features

    cfg = yaml.safe_load(open('./config.yaml', encoding='utf-8'))

    print('=' * 60)
    print('pre-processamento e extracao de features')
    print('=' * 60)

    # o __init__ roda create_intermediate_dataset() e caching() sobre todo o
    # root_path, independentemente do split carregado
    dm = DatamoduleTinyMl(cfg['datamodule'], load_set_on_init='validation')
    dm.info()

    target_to_label = dm.get_target_to_label_dict()
    targets = dm.get_targets()

    print()
    print('=' * 60)
    print('conjunto de validacao')
    print('=' * 60)
    print(f'amostras            : {len(dm)}')
    print(f'classes             : {len(target_to_label)}')
    x0, _, _ = dm[0]
    print(f'shape das features  : {tuple(x0.shape)}')
    print(f'dtype               : {x0.dtype}')
    print(f'spec_fs             : {dm.get_cache_info_spec_fs()}')
    print(f'min / max / media   : {x0.min():.4f} / {x0.max():.4f} / {x0.mean():.4f}')

    print()
    print(f"{'target':>7}  {'classe':<26}{'n':>5}")
    print('-' * 40)
    for t in sorted(target_to_label):
        print(f'{t:>7}  {target_to_label[t]:<26}{int((targets == t).sum()):>5}')

    # um espectrograma por classe
    print()
    print('=' * 60)
    print('salvando um espectrograma por classe')
    print('=' * 60)

    for t in sorted(target_to_label):
        idx = np.flatnonzero(targets == t)
        if not len(idx):
            print(f'  {target_to_label[t]}: sem amostras, pulando')
            continue

        x, y, sid = dm[int(idx[0])]
        waveform, fs = dm.get_raw_waveform_and_fs_by_single_sid(sid)
        file_name = dm.get_file_name_id_by_single_sid(sid)
        label = target_to_label[int(y)]

        safe = label.replace(' ', '_')
        plot_path = out_dir / f'{t:02d}_{safe}.png'

        plot_waveform_and_features(
            waveform,
            x[0],
            plot_path=str(plot_path),
            show_plot_flag=False,
            title=f'{label}  |  {file_name}',
            fs=fs,
            spec_fs=dm.get_cache_info_spec_fs(),
        )
        print(f'  {label:<26} -> {plot_path.name}')

    print()
    print(f'figuras salvas em: {out_dir}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
