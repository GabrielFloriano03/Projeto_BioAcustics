# --
# Lite-Perch: replicacao da arquitetura de Guimaraes & Falk (INRS)
#
# Referencia:
#   H. R. Guimaraes, T. H. Falk. "BioDCASE Task 3: Efficient Bird Sound
#   Recognition with Signal-Processing Priors and Knowledge Distillation".
#   BioDCASE 2026 Challenge Technical Report.
#
# IMPORTANTE: esta e a arquitetura SEM destilacao. No relatorio original, o
# modelo e treinado com um professor Perch 2.0 congelado. A ablacao deles traz
# destilacao em todas as linhas de 1 a 5, e nunca mede a arquitetura sozinha.
# E essa lacuna que o nosso trabalho preenche (tabela S, ver
# Metodologia/05_Replicacao.md).
#
# Contagem de parametros alvo: 81.451 (declarada no resumo do relatorio).

import sys
import math
from pathlib import Path

import torch
import torch.nn as nn

if __name__ == '__main__':
  [sys.path.append(p) for p in [str(Path(__file__).parent.parent)] if p not in sys.path]

from pipeline_pytorch.model_base import ModelBase


def gabor_strf_bank(n_filters, size, n_scales=4, n_rates=4):
  """
  Banco de campos receptivos espectro-temporais (STRF) de Gabor.

  Cada kernel e um envelope gaussiano modulado por uma senoide orientada,
  varrendo uma grade de escalas espectrais e taxas temporais. Responde a
  estrutura conjunta tempo-frequencia: espacamento harmonico, varreduras de
  frequencia, ritmo de ataque e queda.

  NOTA DE REPLICACAO: o relatorio descreve o banco qualitativamente ("a grid of
  spectral scales and temporal rates") mas nao da a parametrizacao exata. A
  grade abaixo (4 escalas x 4 taxas x 2 fases = 32) e nossa interpretacao, e
  deve ser declarada como suposicao na apresentacao. Como os kernels sao
  treinaveis, a inicializacao e um prior, nao uma restricao.
  """
  half = size // 2
  coords = torch.arange(size, dtype=torch.float32) - half
  freq_axis, time_axis = torch.meshgrid(coords, coords, indexing='ij')

  sigma = size / 4.0
  envelope = torch.exp(-(freq_axis ** 2 + time_axis ** 2) / (2 * sigma ** 2))

  # grade de escalas espectrais e taxas temporais, mais duas fases
  scales = torch.linspace(0.08, 0.40, n_scales)
  rates = torch.linspace(0.08, 0.40, n_rates)
  phases = [0.0, math.pi / 2]

  kernels = []
  for scale in scales:
    for rate in rates:
      for phase in phases:
        if len(kernels) >= n_filters:
          break
        carrier = torch.cos(2 * math.pi * (scale * freq_axis + rate * time_axis) + phase)
        kernels.append(envelope * carrier)

  bank = torch.stack(kernels[:n_filters])

  # media removida e normalizacao L2, conforme o relatorio
  bank = bank - bank.mean(dim=(1, 2), keepdim=True)
  bank = bank / (bank.flatten(1).norm(dim=1).view(-1, 1, 1) + 1e-8)

  return bank.unsqueeze(1)          # (n_filters, 1, size, size)


class TemporalBlock(nn.Module):
  """
  Bloco residual com convolucao 1-D separavel e dilatada:

      x <- x + ReLU(GroupNorm(PW(DWConv(x))))

  DWConv: Conv1d depthwise, kernel 7, groups=channels, dilatacao d
  PW    : convolucao pontual 1x1, SEM bias (redundante antes do GroupNorm;
          e o que fecha a contagem de 81.451 parametros)
  GN    : GroupNorm com 8 grupos
  """

  def __init__(self, channels=64, kernel_size=7, dilation=1, groups_norm=8):
    super().__init__()
    padding = (kernel_size - 1) // 2 * dilation      # mantem o comprimento
    self.depthwise = nn.Conv1d(channels, channels, kernel_size,
                               padding=padding, dilation=dilation,
                               groups=channels)
    self.pointwise = nn.Conv1d(channels, channels, 1, bias=False)
    self.norm = nn.GroupNorm(groups_norm, channels)
    self.act = nn.ReLU()

  def forward(self, x):
    return x + self.act(self.norm(self.pointwise(self.depthwise(x))))


class LitePerch(ModelBase):
  """
  Lite-Perch sem destilacao.

  Entrada : (1, 40, 133)  -- 40 bandas mel x 133 frames
  Saida   : 11 classes
  """

  def define_network_structure(self, n_gabor=32, n_channels=64,
                               dilations=(1, 2, 4, 8), dropout=0.05):

    assert len(self.cfg['input_shape']) == 3

    in_ch = self.cfg['input_shape'][0]

    # --- 1. stem: Conv2D 9x9 inicializada com filtros de Gabor ---
    # padding 4 mantem as 40 bandas e os 133 frames
    self.gabor = nn.Conv2d(in_ch, n_gabor, kernel_size=9, padding=4, bias=False)
    with torch.no_grad():
      bank = gabor_strf_bank(n_gabor, 9)
      if in_ch > 1:
        bank = bank.repeat(1, in_ch, 1, 1) / in_ch
      self.gabor.weight.copy_(bank)          # treinavel: e prior, nao trava

    # --- 2. modulo de frequencia ---
    # dilatacao e pooling so na frequencia; os 133 frames sao preservados
    self.freq_module = nn.Sequential(
        nn.ReLU(),
        nn.MaxPool2d((2, 1)),
        nn.Conv2d(n_gabor, n_channels, 3, dilation=(2, 1), padding=(2, 1)),
        nn.ReLU(),
        nn.MaxPool2d((2, 1)),
        nn.Conv2d(n_channels, n_channels, 3, dilation=(2, 1), padding=(2, 1)),
        nn.ReLU(),
        nn.AdaptiveAvgPool2d((1, None)),     # colapsa a frequencia
    )

    # --- 3. modulo temporal: 4 blocos residuais dilatados ---
    # campo receptivo ~1,9 s, cobrindo o ritmo no nivel da vocalizacao
    self.temporal_module = nn.Sequential(
        *[TemporalBlock(n_channels, 7, d) for d in dilations]
    )

    # --- 4. cabeca ---
    # temporal statistics pooling (media + desvio) -> 2 * n_channels
    self.head = nn.Sequential(
        nn.Dropout(dropout),
        nn.Linear(2 * n_channels, 32),
        nn.ReLU(),
        nn.Linear(32, self.cfg['num_classes']),
    )

  def forward(self, x):
    x = self.gabor(x)                        # (B, 32, 40, 133)
    x = self.freq_module(x)                  # (B, 64, 1, 133)
    x = x.squeeze(2)                         # (B, 64, 133)
    x = self.temporal_module(x)              # (B, 64, 133)

    # temporal statistics pooling
    mean = x.mean(dim=2)
    std = x.std(dim=2)
    x = torch.cat([mean, std], dim=1)        # (B, 128)

    return self.head(x)


if __name__ == '__main__':
  import yaml

  cfg = yaml.safe_load(open(Path(__file__).parent.parent / 'config.yaml'))
  model_cfg = dict(cfg['pytorch_framework']['model'])
  model_cfg['kwargs'] = dict(model_cfg.get('kwargs', {}))
  model_cfg['kwargs']['device'] = {'use_cpu': True, 'device_name': 'cpu'}

  model = LitePerch(model_cfg, input_shape=(1, 40, 133), num_classes=11)

  n = sum(p.numel() for p in model.parameters())
  print(f'parametros : {n:,}')
  print(f'alvo       : 81,451')
  print(f'diferenca  : {n - 81451:+,}')

  x = torch.randn(2, 1, 40, 133).to(model.device)
  out = model(x)
  print(f'device     : {model.device}')
  print(f'saida      : {tuple(out.shape)}  (esperado (2, 11))')

  # shapes intermediarios, para conferir contra o relatorio
  with torch.no_grad():
    h = model.gabor(x);            print(f'apos gabor      : {tuple(h.shape)}')
    h = model.freq_module(h);      print(f'apos freq_module: {tuple(h.shape)}')
    h = h.squeeze(2);              print(f'apos squeeze    : {tuple(h.shape)}  (esperado (2, 64, 133))')
    h = model.temporal_module(h);  print(f'apos temporal   : {tuple(h.shape)}')
