"""
Roda o pipeline oficial com o frontend PCEN, SEM modificar o framework.

Como funciona: o datamodule instancia FeatureHandler por um nome global do
proprio modulo (datamodule.py:473, dentro do hook
at_caching_add_something_before_file_processing). Basta reassociar esse nome
antes de executar o pipeline, e a substituicao vale para toda a extracao.

Depois usamos runpy para executar o script oficial como __main__, de modo que
nao duplicamos nenhuma logica de pipeline: e exatamente o mesmo codigo que
rodou no baseline, so que com outro frontend.

Uso (dentro do diretorio do framework, na WSL):
  python rodar_com_pcen.py
"""
import runpy
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import datamodule
from feature_handler_pcen import FeatureHandlerPCEN

print('=' * 60)
print('frontend: PCEN  (substituindo o log-mel em ponto fixo)')
print(f'  s     = {FeatureHandlerPCEN.PCEN_S}')
print(f'  alpha = {FeatureHandlerPCEN.PCEN_ALPHA}')
print(f'  delta = {FeatureHandlerPCEN.PCEN_DELTA}')
print(f'  r     = {FeatureHandlerPCEN.PCEN_R}')
print(f'  mel   = {FeatureHandlerPCEN.MEL_LOW_HZ}-{FeatureHandlerPCEN.MEL_HIGH_HZ} Hz')
print('=' * 60)

# a substituicao
datamodule.FeatureHandler = FeatureHandlerPCEN

# executa o pipeline oficial sem alteracoes
runpy.run_path('biodcase2026_tiny_ml_pytorch.py', run_name='__main__')
