# --
# Frontend PCEN, replicando Guimaraes & Falk (INRS)
#
#   PCEN(t,f) = ( E(t,f) / (eps + M(t,f))^alpha + delta )^r - delta^r
#   M(t,f)    = (1-s) * M(t-1,f) + s * E(t,f)        (IIR de primeira ordem)
#
# Parametros do relatorio: s=0,145  alpha=0,8  delta=10  r=0,25
# Mel: 40 bandas, 50-12000 Hz, STFT janela 4096 / hop 512, a 24 kHz.
#
# POR QUE NAO DA PARA REUSAR O process_window DO FRAMEWORK
# O process_window devolve mel ja comprimido em log e em ponto fixo. O PCEN
# precisa das energias mel LINEARES, porque a normalizacao por M(t,f) acontece
# antes da compressao. Entao calculamos o mel por fora, com librosa, em float.
#
# CONSEQUENCIA, E ELA E A MESMA DOS AUTORES ORIGINAIS
# Isso quebra a equivalencia numerica com o alvo embarcado. Guimaraes & Falk
# tem exatamente a mesma limitacao e a declaram na conclusao do relatorio:
# "A natural next step is to close the remaining embedded-consistency gap by
# replacing the firmware's integer log-mel front-end with the fixed-point PCEN
# implementation". E por isso que a submissao deles aparece na tabela oficial
# sem RAM e sem tempo de inferencia. Ver Metodologia/05_Replicacao.md.

import librosa
import numpy as np

from feature_handler import FeatureHandler


class FeatureHandlerPCEN(FeatureHandler):
  """
  Substitui a compressao logaritmica do log-mel por PCEN.
  """

  # parametros do relatorio
  PCEN_S = 0.145
  PCEN_ALPHA = 0.8
  PCEN_DELTA = 10.0
  PCEN_R = 0.25
  PCEN_EPS = 1e-6

  # faixa mel do Lite-Perch (o baseline usa 125-7500 Hz)
  MEL_LOW_HZ = 50
  MEL_HIGH_HZ = 12000

  def define(self):
    # nao chamamos super().define(): nao usamos o caminho em ponto fixo
    self.feature_constants = None
    self.do_windows_fn = None

  def extract(self, x):
    """
    waveform -> PCEN-mel  (1, 40, 133)
    """
    if not isinstance(x, np.ndarray):
      x = np.array(x)

    # para float em [-1, 1]
    if np.issubdtype(x.dtype, np.integer):
      x = x.astype(np.float32) / np.iinfo(np.int16).max
    else:
      x = x.astype(np.float32)
      peak = np.max(np.abs(x))
      if peak > 0:
        x = x / peak

    sr = int(self.cfg['target_sample_rate'])
    n_fft = int(self.cfg['window_len'])
    hop = int(self.cfg['window_stride'])

    # center=False reproduz os 133 frames do framework:
    #   (72000 - 4096) // 512 + 1 = 133
    mel = librosa.feature.melspectrogram(
        y=x, sr=sr, n_fft=n_fft, hop_length=hop, center=False,
        n_mels=int(self.cfg['mel_n_channels']),
        fmin=self.MEL_LOW_HZ, fmax=self.MEL_HIGH_HZ,
        power=2.0,
    )

    # PCEN sobre as energias lineares.
    # b = s (coeficiente do IIR), gain = alpha, bias = delta, power = r
    x_t = librosa.pcen(
        mel, sr=sr, hop_length=hop,
        b=self.PCEN_S, gain=self.PCEN_ALPHA,
        bias=self.PCEN_DELTA, power=self.PCEN_R,
        eps=self.PCEN_EPS,
    ).astype(np.float32)

    # o mel do librosa ja sai como (n_mels, n_frames); nao transpor

    if self.cfg['add_channel_dimension']:
      x_t = x_t[np.newaxis, :] if not self.cfg['channel_dimension_at_end'] else x_t[:, :, np.newaxis]
    if self.cfg['add_batch_dimension']:
      x_t = x_t[np.newaxis, :]

    # min-max por clipe para [0, 1], conforme o relatorio
    if self.cfg['normalize_features']:
      ptp = np.ptp(x_t)
      x_t = (x_t - np.min(x_t)) / ptp if ptp > 0 else np.zeros_like(x_t)

    return x_t


if __name__ == '__main__':
  import sys
  from pathlib import Path
  sys.path.insert(0, str(Path(__file__).parent.parent))

  fh = FeatureHandlerPCEN(target_sample_rate=24000, window_len=4096,
                          window_stride=512, mel_n_channels=40,
                          transpose_features_extracted=False,
                          normalize_features=True, to_float=True,
                          add_channel_dimension=True,
                          add_batch_dimension=False,
                          channel_dimension_at_end=False)

  wav = (np.random.randn(72000) * 0.1).astype(np.float32)
  out = fh.extract(wav)
  print(f'shape : {out.shape}   (esperado (1, 40, 133))')
  print(f'dtype : {out.dtype}')
  print(f'faixa : [{out.min():.4f}, {out.max():.4f}]   (esperado [0, 1])')
