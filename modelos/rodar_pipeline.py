"""
Runner unico do pipeline, com as substituicoes aplicadas por reassociacao de
nome. O framework nao e modificado em nenhum arquivo.

Substituicoes:
  --pcen   troca o frontend log-mel em ponto fixo pelo PCEN
  --fiel   usa o treino fiel ao protocolo do relatorio: cosine schedule com
           warmup de 5 epocas e exportacao do melhor checkpoint

Uso (no diretorio do framework, na WSL):
  python rodar_pipeline.py [--pcen] [--fiel]
"""
import runpy
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

usar_pcen = '--pcen' in sys.argv
usar_fiel = '--fiel' in sys.argv

print('=' * 60)
print('CONFIGURACAO DO RUN')
print('=' * 60)

if usar_pcen:
  import datamodule
  from feature_handler_pcen import FeatureHandlerPCEN
  datamodule.FeatureHandler = FeatureHandlerPCEN
  print('frontend : PCEN  s={} alpha={} delta={} r={}  mel {}-{} Hz'.format(
      FeatureHandlerPCEN.PCEN_S, FeatureHandlerPCEN.PCEN_ALPHA,
      FeatureHandlerPCEN.PCEN_DELTA, FeatureHandlerPCEN.PCEN_R,
      FeatureHandlerPCEN.MEL_LOW_HZ, FeatureHandlerPCEN.MEL_HIGH_HZ))
  print('           inicio={}  escala={}'.format(
      FeatureHandlerPCEN.PCEN_INICIO, FeatureHandlerPCEN.PCEN_ESCALA))
else:
  print('frontend : log-mel em ponto fixo (padrao do framework)')

if usar_fiel:
  import pipeline_pytorch.model_training as mt
  import treino_fiel
  mt.run_model_training = treino_fiel.run_model_training
  print('treino   : cosine com warmup de {} epocas + melhor checkpoint'.format(
      treino_fiel.WARMUP_EPOCHS))
else:
  print('treino   : padrao do framework (lr constante, ultima epoca)')

print('=' * 60)

runpy.run_path('biodcase2026_tiny_ml_pytorch.py', run_name='__main__')
