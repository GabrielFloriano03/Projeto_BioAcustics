"""
Gera os sonogramas usados na apresentacao para a turma de Biologia.

Sonograma em eixo linear de kHz (o formato familiar a quem trabalha com
bioacustica de campo), a partir de um clipe real da validacao: coruja-do-mato
(Strix aluco), BioDCASE2026_TinyML_VAL_0500_Tawny_Owl.wav.

Saidas em Apresentacao/img/:
  sonograma_coruja.png         com eixos, fundo claro (lamina das pecas)
  sonograma_coruja_escuro.png  sem eixos, para a capa escura
  filtro_coruja.png            sem filtro x com o PCEN (lamina do filtro)

Uso (da raiz do repositorio):
  python scripts/gerar_figuras_biologia.py
"""
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import LinearSegmentedColormap
from scipy.io import wavfile
from scipy.signal import stft

RAIZ = Path(__file__).resolve().parent.parent
WAV = (RAIZ.parent / 'Dados' / 'Validation' / 'Tawny Owl'
       / 'BioDCASE2026_TinyML_VAL_0500_Tawny_Owl.wav')
IMG = RAIZ / 'Apresentacao' / 'img'

# paleta do projeto: tinta -> verde -> ambar
CMAP = LinearSegmentedColormap.from_list(
    'projeto', ['#16251F', '#1E322A', '#2F6F62', '#3E8E7E', '#D98E3C', '#F7E3B5'])

FMAX_KHZ = 4.0


def sonograma():
    sr, x = wavfile.read(WAV)
    x = x.astype(np.float32)
    if x.ndim > 1:
        x = x.mean(axis=1)
    x /= (np.abs(x).max() + 1e-9)
    f, t, z = stft(x, fs=sr, nperseg=2048, noverlap=2048 - 128)
    db = 20 * np.log10(np.abs(z) + 1e-6)
    m = f <= FMAX_KHZ * 1000
    db = db[m]
    f = f[m]
    vmax = np.percentile(db, 99.7)
    vmin = vmax - 60
    return t, f / 1000, np.clip(db, vmin, vmax), vmin, vmax


def main():
    IMG.mkdir(parents=True, exist_ok=True)
    t, f, db, vmin, vmax = sonograma()

    # com eixos, fundo claro
    fig, ax = plt.subplots(figsize=(7.2, 4.0), dpi=200)
    fig.patch.set_facecolor('#F7F5EF')
    ax.pcolormesh(t, f, db, cmap=CMAP, vmin=vmin, vmax=vmax, shading='auto')
    ax.set_xlabel('tempo (s)', fontsize=14, color='#16251F')
    ax.set_ylabel('frequência (kHz)', fontsize=14, color='#16251F')
    ax.tick_params(colors='#4A5A52', labelsize=13)
    for s in ax.spines.values():
        s.set_visible(False)
    ax.set_ylim(0, FMAX_KHZ)
    fig.tight_layout()
    fig.savefig(IMG / 'sonograma_coruja.png', facecolor=fig.get_facecolor())
    plt.close(fig)

    # sem eixos, para a capa
    fig = plt.figure(figsize=(5.5, 7.5), dpi=200)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.pcolormesh(t, f, db, cmap=CMAP, vmin=vmin, vmax=vmax, shading='auto')
    ax.set_ylim(0, FMAX_KHZ)
    ax.axis('off')
    fig.savefig(IMG / 'sonograma_coruja_escuro.png', facecolor='#16251F')
    plt.close(fig)

    print('ok:', IMG / 'sonograma_coruja.png')
    print('ok:', IMG / 'sonograma_coruja_escuro.png')

    filtro_coruja()


def filtro_coruja():
    """
    filtro_coruja.png: o mesmo clipe da coruja visto pelo modelo, sem filtro
    (log-mel) e com o PCEN na versao final (filtro parte do primeiro quadro).
    Requer librosa e o framework (rodar com o .venv do BioDCASE-Tiny-2026).
    """
    import sys
    import librosa
    import soundfile
    sys.path.insert(0, str(RAIZ.parent / 'BioDCASE-Tiny-2026'))
    sys.path.insert(0, str(RAIZ / 'modelos'))
    from feature_handler_pcen import FeatureHandlerPCEN

    def versao(inicio):
        fh = FeatureHandlerPCEN(target_sample_rate=24000, window_len=4096, window_stride=512,
                                mel_n_channels=40, transpose_features_extracted=False,
                                normalize_features=True, to_float=True,
                                add_channel_dimension=False, add_batch_dimension=False,
                                channel_dimension_at_end=False)
        fh.PCEN_INICIO, fh.PCEN_ESCALA = inicio, 'unitaria'
        return fh.extract(x16)

    a, _ = soundfile.read(WAV)
    x16 = (a * np.iinfo(np.int16).max).astype(np.int16)     # caminho do framework
    mel = librosa.feature.melspectrogram(
        y=x16.astype(np.float32) / np.iinfo(np.int16).max, sr=24000, n_fft=4096,
        hop_length=512, center=False, n_mels=40, fmin=50, fmax=12000, power=2.0)
    logm = np.log(mel + 1e-10)
    logm = (logm - logm.min()) / np.ptp(logm)
    paineis = [(logm, 'sem filtro'), (versao('primeiro_quadro'), 'com o filtro')]

    from matplotlib.colors import PowerNorm
    fig, axs = plt.subplots(1, 2, figsize=(7.2, 3.6), dpi=200, sharey=True)
    fig.patch.set_facecolor('#F7F5EF')
    for ax, (img, tit) in zip(axs, paineis):
        ax.imshow(img, origin='lower', aspect='auto', cmap=CMAP, extent=[0, 3, 0, 40],
                  norm=PowerNorm(0.5, 0, 1))
        ax.set_title(tit, fontsize=16, color='#16251F', pad=8)
        ax.set_xlabel('tempo (s)', fontsize=13, color='#16251F')
        ax.set_xticks([0, 1, 2, 3])
        ax.set_yticks([2, 38], ['grave', 'agudo'])
        ax.tick_params(colors='#4A5A52', labelsize=12, length=0)
        for s in ax.spines.values():
            s.set_visible(False)
    fig.tight_layout()
    fig.savefig(IMG / 'filtro_coruja.png', facecolor=fig.get_facecolor())
    plt.close(fig)
    print('ok:', IMG / 'filtro_coruja.png')
