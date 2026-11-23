"""
Gera Apresentacao/Apresentacao_BioDCASE_Tarefa3.pptx — 25 laminas, 16:9.

O conteudo visual e definido aqui, porque o layout de PowerPoint nao e o mesmo
do HTML e uma conversao automatica ficaria ruim. As NOTAS DO APRESENTADOR sao
lidas dos <aside> em Apresentacao/slides/*.html, para nao existirem duas fontes
do mesmo texto.

Uso (da raiz do repositorio):
  python scripts/gerar_pptx.py
"""
import re
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Emu, Inches, Pt

RAIZ = Path(__file__).resolve().parent.parent
APRES = RAIZ / 'Apresentacao'
SAIDA = APRES / 'Apresentacao_BioDCASE_Tarefa3.pptx'

L, A = Inches(13.333), Inches(7.5)
MARGEM = Inches(0.78)
LARG = L - 2 * MARGEM

INK = RGBColor(0x16, 0x25, 0x1F)
PAPER = RGBColor(0xF7, 0xF5, 0xEF)
TEAL = RGBColor(0x2F, 0x6F, 0x62)
TEAL_CLARO = RGBColor(0x3E, 0x8E, 0x7E)
RUST = RGBColor(0xA8, 0x50, 0x2A)
AMBER = RGBColor(0xD9, 0x8E, 0x3C)
MUTED = RGBColor(0x4A, 0x5A, 0x52)
ON_DARK = RGBColor(0xBF, 0xD8, 0xD0)
BANDA = RGBColor(0xED, 0xEA, 0xE0)
CARTAO_ESC = RGBColor(0x1E, 0x32, 0x2A)
HIT = RGBColor(0xDC, 0xEA, 0xE4)
MISS = RGBColor(0xF2, 0xE0, 0xD5)
LINHA = RGBColor(0xD6, 0xD2, 0xC6)

TEXTO = 'Calibri'
MONO = 'Consolas'


# ----------------------------------------------------------------- utilidades

def E(v):
    """
    Coage para EMU inteiro.

    Em python-pptx, Length e subclasse de int, mas dividir devolve float:
    (LARG - Inches(0.3)) / 2 -> float. Caixas de texto toleram, mas uma tabela
    grava o valor cru no XML, e cx="5236745.5" nao e inteiro valido — o
    PowerPoint recusa o arquivo inteiro, sem dizer onde. Todo ajudante que
    cria forma passa posicao e tamanho por aqui.
    """
    return Emu(int(round(v)))


def notas_do_html():
    """Le os <aside> de cada slide HTML; a ordem vem do deck.json."""
    import json
    ordem = json.loads((APRES / 'deck.json').read_text(encoding='utf-8'))['order']
    out = {}
    for sid in ordem:
        p = APRES / 'slides' / f'{sid}.html'
        if not p.exists():
            out[sid] = ''
            continue
        m = re.search(r'<aside>(.*?)</aside>', p.read_text(encoding='utf-8'), re.S)
        out[sid] = re.sub(r'\n{3,}', '\n\n', m.group(1).strip()) if m else ''
    return ordem, out


def nova(prs, fundo):
    s = prs.slides.add_slide(prs.slide_layouts[6])          # em branco
    r = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, L, A)
    r.fill.solid()
    r.fill.fore_color.rgb = fundo
    r.line.fill.background()
    r.shadow.inherit = False
    return s


def caixa(s, x, y, w, h):
    tb = s.shapes.add_textbox(E(x), E(y), E(w), E(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    return tf


def par(tf, texto, tam, cor, *, negrito=False, fonte=TEXTO, espaco=0,
        primeiro=False, italico=False, entrelinha=1.15):
    p = tf.paragraphs[0] if primeiro else tf.add_paragraph()
    p.line_spacing = entrelinha
    p.space_after = Pt(espaco)
    # negrito inline com **
    for i, pedaco in enumerate(re.split(r'\*\*(.+?)\*\*', texto)):
        if not pedaco:
            continue
        run = p.add_run()
        run.text = pedaco
        run.font.size = Pt(tam)
        run.font.color.rgb = cor
        run.font.name = fonte
        run.font.bold = negrito or (i % 2 == 1)
        run.font.italic = italico
    return p


def eyebrow(s, texto, escuro=False):
    tf = caixa(s, MARGEM, Inches(0.52), LARG, Inches(0.3))
    p = par(tf, texto, 11, ON_DARK if escuro else TEAL, negrito=True, primeiro=True)
    p.runs[0].font.name = TEXTO
    for r in p.runs:
        r.font.bold = True


def titulo(s, texto, escuro=False, tam=32, y=0.92):
    tf = caixa(s, MARGEM, Inches(y), LARG, Inches(1.0))
    par(tf, texto, tam, PAPER if escuro else INK, negrito=True, primeiro=True,
        entrelinha=1.05)


def rodape(s, texto, escuro=False):
    tf = caixa(s, MARGEM, A - Inches(0.62), LARG, Inches(0.3))
    par(tf, texto, 10.5, ON_DARK if escuro else MUTED, primeiro=True)


def cartao(s, x, y, w, h, fundo, borda=None):
    c = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, E(x), E(y), E(w), E(h))
    c.adjustments[0] = 0.06
    c.fill.solid()
    c.fill.fore_color.rgb = fundo
    if borda:
        c.line.color.rgb = borda
        c.line.width = Pt(1.2)
    else:
        c.line.fill.background()
    c.shadow.inherit = False
    return c


def tabela(s, dados, x, y, w, larguras, *, tam=14, escuro=False,
           cabecalho=True, pinta=None):
    """dados: lista de linhas (lista de celulas). pinta: {indice_linha: RGBColor}"""
    nl, nc = len(dados), len(dados[0])
    alt = Inches(0.44)
    x, y, w = E(x), E(y), E(w)
    g = s.shapes.add_table(nl, nc, x, y, w, E(alt * nl)).table
    g.first_row = cabecalho
    g.horz_banding = False
    for j, frac in enumerate(larguras):
        g.columns[j].width = E(w * frac)

    for i, linha in enumerate(dados):
        g.rows[i].height = E(alt)
        for j, cel in enumerate(linha):
            c = g.cell(i, j)
            c.margin_left = c.margin_right = Inches(0.08)
            c.margin_top = c.margin_bottom = Inches(0.02)
            c.vertical_anchor = MSO_ANCHOR.MIDDLE
            c.fill.solid()
            if i == 0 and cabecalho:
                c.fill.fore_color.rgb = INK if not escuro else CARTAO_ESC
            elif pinta and i in pinta:
                c.fill.fore_color.rgb = pinta[i]
            else:
                c.fill.fore_color.rgb = PAPER if not escuro else INK

            tf = c.text_frame
            tf.word_wrap = True
            p = tf.paragraphs[0]
            p.line_spacing = 1.0
            texto = str(cel)
            mono = texto.startswith('~') and texto.endswith('~')
            if mono:
                texto = texto[1:-1]
            for k, pedaco in enumerate(re.split(r'\*\*(.+?)\*\*', texto)):
                if not pedaco:
                    continue
                r = p.add_run()
                r.text = pedaco
                r.font.size = Pt(tam)
                r.font.name = MONO if mono else TEXTO
                r.font.bold = (i == 0 and cabecalho) or k % 2 == 1
                if i == 0 and cabecalho:
                    r.font.color.rgb = PAPER
                elif pinta and i in pinta:
                    r.font.color.rgb = INK
                else:
                    r.font.color.rgb = PAPER if escuro else INK
            if j > 0:
                p.alignment = PP_ALIGN.LEFT
    return g


def stat(s, x, y, w, numero, rotulo, *, escuro=False, cor=None, h=1.55):
    fundo = CARTAO_ESC if escuro else BANDA
    cartao(s, x, y, w, Inches(h), fundo, None if escuro else LINHA)
    tf = caixa(s, x + Inches(0.18), y + Inches(0.2), w - Inches(0.36), Inches(0.72))
    p = par(tf, numero, 34, cor or (ON_DARK if escuro else TEAL), negrito=True,
            fonte=MONO, primeiro=True, entrelinha=1.0)
    p.alignment = PP_ALIGN.CENTER
    tf2 = caixa(s, x + Inches(0.18), y + Inches(0.95), w - Inches(0.36), Inches(0.5))
    p2 = par(tf2, rotulo, 11.5, ON_DARK if escuro else MUTED, primeiro=True)
    p2.alignment = PP_ALIGN.CENTER


# --------------------------------------------------------------------- slides

def construir():
    ordem, notas = notas_do_html()
    prs = Presentation()
    prs.slide_width, prs.slide_height = L, A

    col = E((LARG - Inches(0.3)) / 2)       # duas colunas
    col3 = E((LARG - Inches(0.5)) / 3)      # tres colunas

    # 1 cover -----------------------------------------------------------------
    s = nova(prs, INK)
    eyebrow(s, '196WP-02 · INTRODUÇÃO À BIOACÚSTICA COMPUTACIONAL', True)
    tf = caixa(s, MARGEM, Inches(1.5), LARG, Inches(2.2))
    par(tf, 'Bioacústica em', 48, PAPER, negrito=True, primeiro=True, entrelinha=1.04)
    par(tf, 'hardware minúsculo', 48, PAPER, negrito=True, entrelinha=1.04)
    ln = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, E(MARGEM), E(Inches(3.95)), E(Inches(1.1)), E(Pt(3)))
    ln.fill.solid(); ln.fill.fore_color.rgb = ON_DARK
    ln.line.fill.background(); ln.shadow.inherit = False
    tf = caixa(s, MARGEM, Inches(4.35), Inches(8.6), Inches(1.3))
    par(tf, 'Reprodução da Tarefa 3 do desafio BioDCASE 2026: reconhecer canto '
            'de aves dentro das restrições de um microcontrolador.',
        18, ON_DARK, primeiro=True, entrelinha=1.3)
    rodape(s, 'Gabriel Floriano · PUCRS · dezembro de 2026', True)

    # 2 problema --------------------------------------------------------------
    s = nova(prs, PAPER)
    eyebrow(s, 'O PROBLEMA')
    titulo(s, 'Gravadores “autônomos” não são autônomos')
    for i, (n, r) in enumerate([('US$ 100', 'a US$ 700 por unidade'),
                                ('200 h', 'a 500 h de bateria'),
                                ('∞', 'viagens ao campo')]):
        stat(s, MARGEM + i * (col3 + Inches(0.25)), Inches(2.25), col3, n, r)
    tf = caixa(s, MARGEM, Inches(4.25), LARG, Inches(1.1))
    par(tf, 'Cada troca de bateria e de cartão exige ir até o local. '
            'O equipamento é remoto, mas depende de gente.',
        18, MUTED, primeiro=True, entrelinha=1.3)
    rodape(s, 'Carmantini et al., DCASE 2025 Workshop, pp. 80–84')

    # 3 edge ------------------------------------------------------------------
    s = nova(prs, INK)
    eyebrow(s, 'A IDEIA', True)
    titulo(s, 'Decidir no próprio dispositivo', True)
    tf = caixa(s, MARGEM, Inches(2.2), col, Inches(3.4))
    par(tf, 'Os eventos de interesse são **raros**. Gravar tudo gasta energia e '
            'cartão com silêncio.', 15, PAPER, primeiro=True, espaco=12, entrelinha=1.35)
    par(tf, 'Se o chip analisar o áudio em tempo real e gravar **só o que importa**, '
            'a economia de armazenamento pode cobrir o custo de processar na borda.',
        15, PAPER, espaco=12, entrelinha=1.35)
    par(tf, 'Ganhos: mais tempo em campo, menos manutenção, menos resíduo eletrônico '
            'e menos captação involuntária de vozes humanas.',
        12.5, ON_DARK, entrelinha=1.3)
    x2 = MARGEM + col + Inches(0.3)
    cartao(s, x2, Inches(2.2), col, Inches(2.5), TEAL)
    tf = caixa(s, x2 + Inches(0.28), Inches(2.46), col - Inches(0.56), Inches(2.0))
    par(tf, 'A pergunta que organiza o resto', 16, PAPER, negrito=True,
        primeiro=True, espaco=10)
    par(tf, 'O que é preciso para um classificador de canto de ave caber num chip '
            'com algumas centenas de kilobytes de RAM — e responder mais rápido '
            'que o tempo real?', 15, PAPER, entrelinha=1.35)

    # 4 mcu -------------------------------------------------------------------
    s = nova(prs, PAPER)
    eyebrow(s, 'FUNDAMENTOS')
    titulo(s, 'O que é um microcontrolador')
    tf = caixa(s, MARGEM, Inches(1.95), LARG, Inches(0.6))
    par(tf, 'Um computador inteiro num único chip. Não é um notebook mais fraco — '
            'é outra categoria de máquina.', 16, MUTED, primeiro=True)
    tabela(s, [['', 'Notebook', 'ESP32-S3'],
               ['RAM', '8–32 **GB**', '~512 **KB** internos'],
               ['Clock', '3–5 GHz, muitos núcleos', '240 MHz, 2 núcleos'],
               ['Sistema operacional', 'Windows, Linux', 'nenhum, ou RTOS mínimo'],
               ['GPU', 'sim', 'não existe'],
               ['Consumo', '30–100 W', 'miliwatts'],
               ['Preço', 'milhares de reais', 'dezenas de reais']],
           MARGEM, Inches(2.75), LARG, [0.34, 0.33, 0.33], tam=14.5)
    rodape(s, 'A diferença de RAM é de quatro a cinco ordens de magnitude')

    # 5 audio -----------------------------------------------------------------
    s = nova(prs, PAPER)
    eyebrow(s, 'FUNDAMENTOS')
    titulo(s, 'Do sinal ao espectrograma mel')
    tf = caixa(s, MARGEM, Inches(2.1), col + Inches(0.5), Inches(3.0))
    par(tf, 'A onda sonora é cortada em janelas que se sobrepõem. Cada janela passa '
            'por uma FFT, e as frequências são agrupadas em bandas **mel** — uma '
            'escala que comprime as agudas, imitando a audição.',
        15, INK, primeiro=True, espaco=14, entrelinha=1.35)
    par(tf, 'O resultado é uma imagem: tempo na horizontal, frequência na vertical, '
            'energia na cor. É sobre ela que a rede trabalha.',
        15, INK, entrelinha=1.35)
    xt = MARGEM + col + Inches(0.8)
    tabela(s, [['Configuração da tarefa', ''],
               ['Taxa de amostragem', '~24 000 Hz~'],
               ['Janela', '~4096 (~171 ms)~'],
               ['Passo', '~512 (~21 ms)~'],
               ['Bandas mel', '~40~'],
               ['Faixa', '~125–7500 Hz~'],
               ['Entrada da rede', '~40 × 133~']],
           xt, Inches(2.1), LARG - col - Inches(0.8), [0.58, 0.42], tam=14)
    rodape(s, 'Clipe de 3 s a 24 kHz → (72000 − 4096) ÷ 512 + 1 = 133 quadros')

    # 6 ruido -----------------------------------------------------------------
    s = nova(prs, PAPER)
    eyebrow(s, 'FUNDAMENTOS · OS DADOS REAIS')
    titulo(s, 'Não é áudio limpo')
    s.shapes.add_picture(str(APRES / 'img' / 'tawny_owl.png'),
                         E(MARGEM), E(Inches(2.0)), width=E(Inches(7.5)))
    xt = MARGEM + Inches(7.75)
    tf = caixa(s, xt, Inches(2.0), L - xt - MARGEM, Inches(4.2))
    par(tf, '**Tawny Owl**, 3 segundos.', 15, INK, primeiro=True, espaco=12)
    par(tf, 'Os canais mel 0 a 3 estão saturados durante o clipe inteiro: é rumor '
            'de fundo, não a ave.', 14, INK, espaco=12, entrelinha=1.35)
    par(tf, 'A vocalização é a faixa estreita por volta do canal 11, entre 1,3 s '
            'e 2,1 s.', 14, INK, espaco=14, entrelinha=1.35)
    par(tf, 'Gravações urbanas reais na Alemanha, com unidades eciPi, anotadas '
            'por Ralph Martin.', 12, MUTED, entrelinha=1.3)

    # 7 metricas --------------------------------------------------------------
    s = nova(prs, PAPER)
    eyebrow(s, 'FUNDAMENTOS')
    titulo(s, 'Seis métricas, dois eixos')
    for i, (t, l1, l2) in enumerate([
            ('Desempenho de classificação',
             '**Acurácia top-1** — acerto da classe de maior score',
             '**ROC AUC** — qualidade do ordenamento, independente do limiar'),
            ('Eficiência de recursos',
             '**Tamanho** do arquivo .tflite  ·  **MACs**',
             '**Tempo** de pré-processamento, modelo e total  ·  **Pico de RAM**')]):
        x = MARGEM + i * (col + Inches(0.3))
        cartao(s, x, Inches(2.1), col, Inches(1.85), BANDA, LINHA)
        tf = caixa(s, x + Inches(0.26), Inches(2.33), col - Inches(0.52), Inches(1.5))
        par(tf, t, 16, INK, negrito=True, primeiro=True, espaco=10)
        par(tf, l1, 14, INK, espaco=8, entrelinha=1.3)
        par(tf, l2, 14, INK, entrelinha=1.3)
    cartao(s, MARGEM, Inches(4.3), LARG, Inches(1.5), TEAL)
    tf = caixa(s, MARGEM + Inches(0.3), Inches(4.55), LARG - Inches(0.6), Inches(1.1))
    par(tf, 'O ranking considera todas, não uma só', 17, PAPER, negrito=True,
        primeiro=True, espaco=8)
    par(tf, 'Não existe um vencedor único, existe uma fronteira de compromissos. '
            'É o eixo de toda a discussão que vem a seguir.', 14, PAPER, entrelinha=1.3)

    # 8 desafio ---------------------------------------------------------------
    s = nova(prs, INK)
    eyebrow(s, 'O DESAFIO', True)
    titulo(s, 'BioDCASE 2026 — Tarefa 3', True)
    tf = caixa(s, MARGEM, Inches(2.15), col, Inches(3.3))
    par(tf, 'Seis tarefas de bioacústica em 2026: alinhamento multicanal, baleias '
            'antárticas, **hardware minúsculo**, aprendizado ativo, mosquitos e '
            'contagem de aves.', 15, PAPER, primeiro=True, espaco=12, entrelinha=1.35)
    par(tf, 'Escolhemos a Tarefa 3. Encerrou em junho de 2026; resultados e '
            'relatórios das dez submissões estão publicados.',
        15, PAPER, espaco=12, entrelinha=1.35)
    par(tf, 'Cornell, TU Chemnitz e Univ. de Medicina Veterinária de Viena. '
            'Placa-alvo: ESP32-S3-Korvo-2.', 12.5, ON_DARK, entrelinha=1.3)
    x2 = MARGEM + col + Inches(0.3)
    cartao(s, x2, Inches(2.15), col, Inches(2.9), CARTAO_ESC)
    tf = caixa(s, x2 + Inches(0.28), Inches(2.42), col - Inches(0.56), Inches(2.4))
    par(tf, 'Por que esta tarefa', 16, PAPER, negrito=True, primeiro=True, espaco=12)
    for t in ['O desafio já encerrou: temos baseline, métrica e ranking final '
              'para comparar',
              'O dataset tem 254 MB — cabe num notebook comum',
              'A restrição de hardware força uma pergunta científica nítida']:
        par(tf, '•  ' + t, 14, ON_DARK, espaco=9, entrelinha=1.3)

    # 9 dataset ---------------------------------------------------------------
    s = nova(prs, PAPER)
    eyebrow(s, 'O DESAFIO · DADOS')
    titulo(s, 'Onze classes, 2 749 clipes de 3 segundos')
    tabela(s, [['Classe', 'Classe'],
               ['Background (ruído urbano)', 'Great Spotted Woodpecker'],
               ['Common Chaffinch', 'Great Tit'],
               ['Common Chiffchaff', 'Mallard'],
               ['Eurasian Blackbird', 'Song Thrush'],
               ['Eurasian Blackcap', 'Tawny Owl'],
               ['Eurasian Blue Tit', '']],
           MARGEM, Inches(2.05), col + Inches(0.9), [0.5, 0.5], tam=14)
    xt = MARGEM + col + Inches(1.2)
    wt = L - xt - MARGEM
    tabela(s, [['Divisão', ''],
               ['Treino', '~200 / classe~'],
               ['Validação', '~50 / classe~'],
               ['Teste', '~oculto~']],
           xt, Inches(2.05), wt, [0.58, 0.42], tam=14)
    tf = caixa(s, xt, Inches(4.15), wt, Inches(1.6))
    par(tf, 'Great Tit tem 49 na validação, não 50 — o total é 549, e não 550. '
            'Foi isso que confirmou que avaliamos no mesmo conjunto que o trabalho '
            'que replicamos.', 12.5, MUTED, primeiro=True, entrelinha=1.35)
    rodape(s, '24 kHz · mono · 16 bit · CC BY-SA 4.0 · Zenodo 10.5281/zenodo.19453065')

    # 10 baseline -------------------------------------------------------------
    s = nova(prs, TEAL)
    eyebrow(s, 'UMA PERGUNTA PARA A TURMA', True)
    tf = caixa(s, MARGEM, Inches(0.92), LARG, Inches(1.0))
    par(tf, 'O baseline acerta 56% — mas tem AUC de 0,89', 32, PAPER, negrito=True,
        primeiro=True, entrelinha=1.05)
    for i, (n, r) in enumerate([('0,5647', 'acurácia top-1, em 11 classes'),
                                ('0,8921', 'ROC AUC')]):
        x = MARGEM + i * (col + Inches(0.3))
        cartao(s, x, Inches(2.4), col, Inches(1.75), RGBColor(0x3C, 0x7C, 0x6E))
        tf = caixa(s, x + Inches(0.2), Inches(2.62), col - Inches(0.4), Inches(0.8))
        p = par(tf, n, 38, PAPER, negrito=True, fonte=MONO, primeiro=True, entrelinha=1.0)
        p.alignment = PP_ALIGN.CENTER
        tf2 = caixa(s, x + Inches(0.2), Inches(3.45), col - Inches(0.4), Inches(0.5))
        p2 = par(tf2, r, 12.5, PAPER, primeiro=True)
        p2.alignment = PP_ALIGN.CENTER
    tf = caixa(s, MARGEM, Inches(4.6), LARG, Inches(0.7))
    par(tf, 'O que essa combinação significa?', 22, PAPER, negrito=True, primeiro=True)

    # 11 reproducao -----------------------------------------------------------
    s = nova(prs, PAPER)
    eyebrow(s, 'O DESAFIO · NOSSA REPRODUÇÃO')
    titulo(s, 'Baseline reproduzido')
    tabela(s, [['Métrica', 'Oficial', 'Nosso (3 execuções)', 'Distância'],
               ['Acurácia top-1', '~0,5647~', '~0,5780 ± 0,0092~', '1,45 σ'],
               ['ROC AUC', '~0,8921~', '~0,8932 ± 0,0036~', '0,31 σ'],
               ['Tamanho do modelo', '~393 109 B~', '~393 237 B~', '+0,03%'],
               ['Tamanho quantizado', '~111 408 B~', '~110 968 B~', '−0,4%'],
               ['**MACs**', '~23 326 923~', '~23 326 923~', '**exato**']],
           MARGEM, Inches(2.05), LARG, [0.34, 0.2, 0.28, 0.18], tam=14.5,
           pinta={5: HIT})
    cartao(s, MARGEM, Inches(4.95), LARG, Inches(1.25), TEAL)
    tf = caixa(s, MARGEM + Inches(0.3), Inches(5.2), LARG - Inches(0.6), Inches(0.9))
    par(tf, 'Os MACs são determinísticos. Bater o número dígito por dígito confirma '
            'a arquitetura com mais força do que a acurácia, que oscila porque o '
            'framework não fixa seed.', 15, PAPER, primeiro=True, entrelinha=1.3)

    # 12 oficiais -------------------------------------------------------------
    s = nova(prs, PAPER)
    eyebrow(s, 'METODOLOGIA')
    titulo(s, 'As dez submissões oficiais')
    tabela(s, [['#', 'Equipe e solução', 'Acurácia', 'Modelo', 'RAM', 'Inferência'],
               ['—', 'Baseline oficial', '~0,5647~', '~393 KB~', '~202 KB~', '~1 890 ms~'],
               ['**1**', '**Hai et al. — MobileNetV2-lite**', '~0,7382~', '~78 KB~', '~96 KB~', '~664 ms~'],
               ['2', 'You (PKU) — TV8414', '~0,7545~', '~294 KB~', '~2 817 KB~', '~9 652 ms~'],
               ['5', 'You (PKU) — TVLow8423', '~0,7636~', '~894 KB~', '~2 874 KB~', '~28 462 ms~'],
               ['7', 'You (PKU) — TVLow8424', '~0,7636~', '~1 193 KB~', '~2 885 KB~', '~37 858 ms~'],
               ['8', 'Guimarães & Falk — FreqTimeNet', '~0,7709~', '~157 KB~', '—', '—'],
               ['9', 'You (PKU) — CleanP14', '~0,7745~', '~4 179 KB~', '—', '—'],
               ['10', 'Mannini et al. — WrenNet', '~0,6600~', '~4 755 KB~', '~264 KB~', '~4 461 ms~']],
           MARGEM, Inches(1.95), LARG, [0.06, 0.34, 0.15, 0.15, 0.15, 0.15], tam=13,
           pinta={2: HIT, 4: MISS, 5: MISS})
    rodape(s, 'biodcase.github.io/challenge2026/task3-results · ranking multicritério')

    # 13 critica-tempo --------------------------------------------------------
    s = nova(prs, INK)
    eyebrow(s, 'CRÍTICA · O RANKING PREMIA O QUE NÃO FUNCIONA', True)
    titulo(s, '38 segundos para classificar 3 segundos', True)
    for i, (n, r, c) in enumerate([('92 ms', 'Hai et al. — ranking #1', ON_DARK),
                                   ('1 890 ms', 'baseline oficial', ON_DARK),
                                   ('37 858 ms', 'You (PKU) — maior acurácia', AMBER)]):
        stat(s, MARGEM + i * (col3 + Inches(0.25)), Inches(2.2), col3, n, r,
             escuro=True, cor=c)
    tf = caixa(s, MARGEM, Inches(4.15), LARG, Inches(1.6))
    par(tf, 'As submissões de maior acurácia levam de 9 a 38 segundos para processar '
            'um clipe de 3 segundos — **dez vezes mais lento que o tempo real**, '
            'num dispositivo movido a bateria cujo propósito é decidir em campo se '
            'vale gravar.', 17, PAPER, primeiro=True, espaco=12, entrelinha=1.3)
    par(tf, 'Elas otimizaram a métrica e abandonaram o problema. A solução de '
            'ranking #1 é a única do topo que respeita o orçamento.',
        13, ON_DARK, entrelinha=1.3)

    # 14 alvo -----------------------------------------------------------------
    s = nova(prs, PAPER)
    eyebrow(s, 'METODOLOGIA · ESCOLHA DO ALVO')
    titulo(s, 'Replicar o Lite-Perch, não o ranking #1')
    tf = caixa(s, MARGEM, Inches(2.05), col, Inches(3.4))
    par(tf, 'Por que descartamos Hai et al. (#1)', 15, INK, negrito=True,
        primeiro=True, espaco=8)
    par(tf, 'O ganho vem de destilação a partir de um **pool de 19 modelos '
            'professores**, descritos só genericamente. Nenhum é especificado.',
        13.5, MUTED, espaco=16, entrelinha=1.35)
    par(tf, 'Por que escolhemos Guimarães & Falk', 15, INK, negrito=True, espaco=8)
    par(tf, 'Arquitetura camada por camada, todos os hiperparâmetros — e uma '
            '**tabela de ablação cumulativa**, que dá seis pontos de verificação '
            'em vez de um número final.', 13.5, MUTED, entrelinha=1.35)
    xt = MARGEM + col + Inches(0.3)
    tabela(s, [['A ablação deles', 'Acc.', 'Params'],
               ['Professor: Perch 2.0', '~0,8925~', '—'],
               ['0 · Baseline, sem destilação', '~0,5628~', '~97k~'],
               ['1 · + destilação de logits', '~0,5974~', '~97k~'],
               ['2 · + frontend PCEN', '~0,6497~', '~97k~'],
               ['3 · + embedding hint', '~0,6952~', '~97k~'],
               ['4 · + arquitetura nova', '~0,7274~', '~81k~'],
               ['5 · + dados externos', '~0,7650~', '~81k~']],
           xt, Inches(2.05), col, [0.56, 0.22, 0.22], tam=13.5)

    # 15 pergunta -------------------------------------------------------------
    s = nova(prs, TEAL)
    eyebrow(s, 'A PERGUNTA DO TRABALHO', True)
    tf = caixa(s, MARGEM, Inches(1.5), LARG, Inches(1.6))
    par(tf, 'Quanto do Lite-Perch funciona', 38, PAPER, negrito=True, primeiro=True,
        entrelinha=1.08)
    par(tf, 'sem o professor?', 38, PAPER, negrito=True, entrelinha=1.08)
    tf = caixa(s, MARGEM, Inches(3.5), LARG, Inches(0.9))
    par(tf, 'Na ablação deles, a destilação está em todas as linhas de 1 a 5. '
            'O efeito do PCEN e da arquitetura **isolados nunca foi medido**.',
        18, PAPER, primeiro=True, entrelinha=1.3)
    cartao(s, MARGEM, Inches(4.75), LARG, Inches(1.2), RGBColor(0x3C, 0x7C, 0x6E))
    tf = caixa(s, MARGEM + Inches(0.3), Inches(4.98), LARG - Inches(0.6), Inches(0.9))
    par(tf, 'A pergunta é prática: o professor é um modelo de fundação que precisa '
            'rodar para gerar rótulos. Se o ganho vier da arquitetura, dá para '
            'obtê-lo sem isso.', 14.5, PAPER, primeiro=True, entrelinha=1.3)

    # 16 arquitetura ----------------------------------------------------------
    s = nova(prs, PAPER)
    eyebrow(s, 'METODOLOGIA · REPLICAÇÃO')
    titulo(s, 'A arquitetura, camada por camada')
    cartao(s, MARGEM, Inches(2.0), col + Inches(0.4), Inches(3.9), BANDA, LINHA)
    tf = caixa(s, MARGEM + Inches(0.26), Inches(2.2), col - Inches(0.1), Inches(3.5))
    linhas = ['entrada 40 × 133', '↓', 'Conv2D 9×9, 32 canais, init Gabor (STRF)',
              '↓', 'Módulo de frequência', '   MaxPool(2,1) → Conv 3×3 dil(2,1)',
              '   MaxPool(2,1) → Conv 3×3 dil(2,1)', '   AdaptiveAvgPool → (B, 64, 133)',
              '↓', 'Módulo temporal · 4 blocos residuais',
              '   DWConv1d k=7, dilatação {1, 2, 4, 8}', '↓',
              'statistics pooling → 128', '↓', 'Linear(128,32) → Linear(32,11)']
    for i, t in enumerate(linhas):
        par(tf, t, 11.5, INK, fonte=MONO, primeiro=(i == 0), espaco=2, entrelinha=1.22)
    xt = MARGEM + col + Inches(0.8)
    wt = L - xt - MARGEM
    cartao(s, xt, Inches(2.0), wt, Inches(1.5), TEAL)
    tf = caixa(s, xt + Inches(0.2), Inches(2.2), wt - Inches(0.4), Inches(0.7))
    p = par(tf, '81 451', 36, PAPER, negrito=True, fonte=MONO, primeiro=True,
            entrelinha=1.0)
    p.alignment = PP_ALIGN.CENTER
    tf = caixa(s, xt + Inches(0.2), Inches(2.95), wt - Inches(0.4), Inches(0.5))
    p = par(tf, 'parâmetros — idêntico ao declarado no relatório', 12, PAPER,
            primeiro=True)
    p.alignment = PP_ALIGN.CENTER
    tf = caixa(s, xt, Inches(3.75), wt, Inches(2.2))
    par(tf, 'A contagem exata resolveu uma ambiguidade: o texto não diz quais camadas '
            'têm bias. Só fecha em 81 451 se a convolução pontual dos blocos '
            'temporais **não** tiver.', 13, MUTED, primeiro=True, espaco=12,
        entrelinha=1.35)
    par(tf, 'O banco de Gabor é descrito só qualitativamente. Usamos 4 escalas × '
            '4 taxas × 2 fases. **É suposição nossa.**', 13, MUTED, entrelinha=1.35)

    # 17 macs -----------------------------------------------------------------
    s = nova(prs, INK)
    eyebrow(s, 'ACHADO INTERMEDIÁRIO', True)
    titulo(s, 'Menos parâmetros, cinco vezes mais contas', True)
    tabela(s, [['Sistema', 'Parâmetros', 'MACs', 'Tempo no chip'],
               ['Hai et al. (ranking #1)', '—', '~5,38 M~', '~92,7 ms (medido)~'],
               ['Baseline', '~97 163~', '~23,33 M~', '~330 ms (medido)~'],
               ['**Lite-Perch**', '~81 451~', '~114,56 M~', '~1 900 ms (estimado)~']],
           MARGEM, Inches(2.05), LARG, [0.34, 0.2, 0.2, 0.26], tam=14.5, escuro=True)
    tf = caixa(s, MARGEM, Inches(4.15), LARG, Inches(1.9))
    par(tf, 'O Lite-Perch tem **16% menos parâmetros** que o baseline e **4,9× mais '
            'computação**. E 21 vezes mais MACs que a solução de ranking #1.',
        18, PAPER, primeiro=True, espaco=14, entrelinha=1.3)
    par(tf, 'A causa é arquitetural: ele preserva os 133 quadros do início ao fim, '
            'para manter a estrutura temporal. O baseline reduz resolução cedo, e '
            'suas convoluções profundas rodam sobre mapas minúsculos.',
        13, ON_DARK, entrelinha=1.3)

    # 18 protocolo ------------------------------------------------------------
    s = nova(prs, PAPER)
    eyebrow(s, 'METODOLOGIA · UMA CORREÇÃO QUE MUDOU TUDO')
    titulo(s, 'Fidelidade de protocolo não é detalhe')
    cartao(s, MARGEM, Inches(2.05), col, Inches(1.95), BANDA, LINHA)
    tf = caixa(s, MARGEM + Inches(0.26), Inches(2.28), col - Inches(0.52), Inches(1.6))
    par(tf, 'O que faltava', 15, INK, negrito=True, primeiro=True, espaco=10)
    par(tf, 'O framework treina com taxa de aprendizado **constante** e exporta a '
            '**última época**. O relatório especifica cosine schedule com warmup '
            'de 5 épocas e **melhor checkpoint**.', 13, INK, entrelinha=1.35)
    xt = MARGEM + col + Inches(0.3)
    tf = caixa(s, xt, Inches(2.05), col, Inches(0.4))
    par(tf, 'O efeito', 15, INK, negrito=True, primeiro=True)
    tabela(s, [['Gap melhor−última', 'Sem', 'Com'],
               ['Baseline', '~+1,45 pp~', '~+0,91 pp~'],
               ['**Lite-Perch**', '~+8,02 pp~', '~+0,91 pp~']],
           xt, Inches(2.55), col, [0.42, 0.29, 0.29], tam=14.5, pinta={2: HIT})
    cartao(s, MARGEM, Inches(4.35), LARG, Inches(1.35), TEAL)
    tf = caixa(s, MARGEM + Inches(0.3), Inches(4.6), LARG - Inches(0.6), Inches(1.0))
    par(tf, 'Sem o scheduler, a conclusão sobre a arquitetura **invertia de sinal** '
            'conforme a época escolhida: −3,2 pp pela última, +3,8 pp pela melhor. '
            'Eram o mesmo problema visto de dois ângulos.',
        15, PAPER, primeiro=True, entrelinha=1.3)

    # 19 tabela-s -------------------------------------------------------------
    s = nova(prs, PAPER)
    eyebrow(s, 'RESULTADOS · A TABELA S')
    titulo(s, 'Quanto funciona sem professor')
    tabela(s, [['', 'Variante', 'Acurácia (3 execuções)', 'Δ vs controle', 'Significativo?'],
               ['S0b', 'baseline + log-mel (controle)', '~0,6114 ± 0,0059~', '—', '—'],
               ['S1', 'PCEN + arq. baseline', '~0,6169 ± 0,0046~', '~+0,55 pp~', 'não · 0,8 σ'],
               ['**S2**', '**arq. Lite-Perch + log-mel**', '~0,6636 ± 0,0064~', '~+5,22 pp~', '**sim · 7,7 σ**'],
               ['S3', 'PCEN + arq. Lite-Perch', '~0,6278 ± 0,0103~', '~+1,64 pp~', 'sim · 2,4 σ'],
               ['', '**PCEN sobre a arquitetura** (S3 − S2)', '', '~−3,58 pp~', '**sim · −5,3 σ**']],
           MARGEM, Inches(2.05), LARG, [0.07, 0.33, 0.24, 0.18, 0.18], tam=14,
           pinta={3: HIT, 5: MISS})
    tf = caixa(s, MARGEM, Inches(5.05), LARG, Inches(1.0))
    par(tf, 'A arquitetura rende **+5,22 pp sem professor nenhum**. Os autores '
            'atribuem +3,2 pp a ela, sempre com destilação.',
        17, INK, primeiro=True, entrelinha=1.3)
    rodape(s, 'Limiar de significância: 2 desvios = 1,36 pp · três execuções por '
              'variante, sem seed fixa')

    # 20 pcen -----------------------------------------------------------------
    s = nova(prs, INK)
    eyebrow(s, 'O RESULTADO QUE NÃO ESPERÁVAMOS', True)
    titulo(s, 'O PCEN não ajuda — e atrapalha', True)
    for i, (t, n, r, c) in enumerate([
            ('O que eles reportam', '+5,2 pp',
             'atribuídos ao frontend PCEN, sempre com professor presente', ON_DARK),
            ('O que medimos', '−3,58 pp',
             'quando aplicado sobre a arquitetura Lite-Perch', AMBER)]):
        x = MARGEM + i * (col + Inches(0.3))
        cartao(s, x, Inches(2.05), col, Inches(1.95), CARTAO_ESC)
        tf = caixa(s, x + Inches(0.26), Inches(2.25), col - Inches(0.52), Inches(0.4))
        par(tf, t, 14, PAPER, negrito=True, primeiro=True)
        tf = caixa(s, x + Inches(0.26), Inches(2.72), col - Inches(0.52), Inches(0.7))
        par(tf, n, 34, c, negrito=True, fonte=MONO, primeiro=True, entrelinha=1.0)
        tf = caixa(s, x + Inches(0.26), Inches(3.48), col - Inches(0.52), Inches(0.5))
        par(tf, r, 12, ON_DARK, primeiro=True, entrelinha=1.25)
    tf = caixa(s, MARGEM, Inches(4.25), LARG, Inches(1.6))
    par(tf, 'Nossa própria hipótese, ao olhar os espectrogramas, era que o PCEN '
            'ajudaria: os dados têm ruído estacionário forte, e é para isso que ele '
            'serve. **A hipótese não se sustentou.**',
        17, PAPER, primeiro=True, espaco=12, entrelinha=1.3)
    par(tf, 'Os dois atacam o mesmo problema. O módulo de frequência do Lite-Perch '
            'já lida com a estrutura que o PCEN normaliza.',
        13, ON_DARK, entrelinha=1.3)

    # 21 implantavel ----------------------------------------------------------
    s = nova(prs, TEAL)
    eyebrow(s, 'A CONSEQUÊNCIA PRÁTICA', True)
    tf = caixa(s, MARGEM, Inches(0.92), LARG, Inches(1.0))
    par(tf, 'O componente que impedia a implantação é o que não funciona',
        30, PAPER, negrito=True, primeiro=True, entrelinha=1.08)
    tabela(s, [['', 'PCEN', 'log-mel'],
               ['Já existe no firmware', '**não**', '**sim**'],
               ['Exige escrever C++ em ponto fixo', '**sim**', '**não**'],
               ['Acurácia com a arq. Lite-Perch', '~0,6278~', '~0,6636~']],
           MARGEM, Inches(2.3), LARG, [0.46, 0.27, 0.27], tam=15)
    tf = caixa(s, MARGEM, Inches(4.7), LARG, Inches(1.5))
    par(tf, 'Guimarães & Falk registram o porte do PCEN para ponto fixo como '
            'trabalho futuro — é por isso que a submissão deles aparece sem RAM e '
            'sem tempo. **Nossos dados mostram que esse trabalho é desnecessário.**',
        17, PAPER, primeiro=True, entrelinha=1.3)

    # 22 erros ----------------------------------------------------------------
    s = nova(prs, PAPER)
    eyebrow(s, 'RESULTADOS · ANÁLISE DE ERRO')
    titulo(s, 'Onde o melhor modelo erra')
    s.shapes.add_picture(str(APRES / 'img' / 'cm_liteperch.png'),
                         E(MARGEM), E(Inches(1.95)), width=E(Inches(7.3)))
    xt = MARGEM + Inches(7.55)
    wt = L - xt - MARGEM
    tf = caixa(s, xt, Inches(1.95), wt, Inches(4.5))
    par(tf, 'O que confirmou', 14, INK, negrito=True, primeiro=True, espaco=6)
    par(tf, 'Blue Tit e Great Tit se confundem — mesma família, Paridae. Tawny Owl '
            'é das mais fáceis: frequência bem mais baixa.',
        12.5, MUTED, espaco=14, entrelinha=1.3)
    par(tf, 'O que refutou', 14, INK, negrito=True, espaco=6)
    par(tf, 'Supúnhamos que o Great Spotted Woodpecker seria fácil, por produzir '
            'percussão. No baseline era o oposto: uma **atratora de erro**.',
        12.5, MUTED, espaco=14, entrelinha=1.3)
    par(tf, 'O que melhorou', 14, INK, negrito=True, espaco=6)
    par(tf, 'Song Thrush 20 → 30 acertos. Mallard 34 → 42. Chiffchaff 24 → 35. '
            'E o efeito atrator praticamente sumiu.', 12.5, MUTED, entrelinha=1.3)

    # 23 licoes ---------------------------------------------------------------
    s = nova(prs, PAPER)
    eyebrow(s, 'DISCUSSÃO')
    titulo(s, 'Três coisas que aprendemos reproduzindo')
    for i, (t, c) in enumerate([
            ('1 · O protocolo é o experimento',
             'Faltavam o scheduler e o melhor checkpoint. Com taxa constante, o PCEN '
             'parecia render +2,19 pp. Com o protocolo correto, +0,55 pp. **Sem '
             'corrigir, teríamos concluído o contrário.**'),
            ('2 · Medir o ruído primeiro',
             'Três execuções do baseline deram desvio de 0,92 pp, logo o limiar de '
             'significância é ~1,8 pp. Sem essa régua, qualquer diferença de um ponto '
             'viraria “resultado”.'),
            ('3 · Controle antes de conclusão',
             'As variantes usavam hiperparâmetros diferentes do baseline. Rodamos um '
             'controle para separar os efeitos: deu exatamente zero. A suspeita estava '
             'errada, mas verificá-la custou um treino.')]):
        x = MARGEM + i * (col3 + Inches(0.25))
        cartao(s, x, Inches(2.05), col3, Inches(2.5), BANDA, LINHA)
        tf = caixa(s, x + Inches(0.22), Inches(2.25), col3 - Inches(0.44), Inches(0.6))
        par(tf, t, 14, INK, negrito=True, primeiro=True, entrelinha=1.2)
        tf = caixa(s, x + Inches(0.22), Inches(2.95), col3 - Inches(0.44), Inches(1.5))
        par(tf, c, 12, MUTED, primeiro=True, entrelinha=1.32)
    cartao(s, MARGEM, Inches(4.85), LARG, Inches(0.9), TEAL)
    tf = caixa(s, MARGEM + Inches(0.3), Inches(5.08), LARG - Inches(0.6), Inches(0.5))
    par(tf, 'Nenhuma das três é sobre bioacústica. São sobre o que separa uma '
            'reprodução de uma repetição.', 15, PAPER, primeiro=True)

    # 24 limitacoes -----------------------------------------------------------
    s = nova(prs, PAPER)
    eyebrow(s, 'DISCUSSÃO')
    titulo(s, 'O que este trabalho não mostra')
    tf = caixa(s, MARGEM, Inches(2.0), col, Inches(3.0))
    par(tf, 'Escopo que cortamos por decisão', 15, INK, negrito=True, primeiro=True,
        espaco=10)
    for t in ['Destilação do Perch 2.0 e embedding hint — cerca de dois terços '
              'do ganho deles',
              '86,3 mil clipes externos do Xeno-canto',
              'Calibração de limiar, augmentação e compressão',
              'Não compramos a placa ESP32-S3']:
        par(tf, '•  ' + t, 12.5, MUTED, espaco=8, entrelinha=1.3)
    xt = MARGEM + col + Inches(0.3)
    tf = caixa(s, xt, Inches(2.0), col, Inches(3.0))
    par(tf, 'Limites do que medimos', 15, INK, negrito=True, primeiro=True, espaco=10)
    for t in ['Validação, não o teste oculto: não comparável à tabela oficial',
              'Tempo e RAM não medidos no chip — o emulador QEMU não funciona',
              'Melhor época selecionada na própria validação',
              'Sobreajuste severo: treino 0,003 contra validação acima de 2,6',
              'A parametrização do banco de Gabor é suposição nossa']:
        par(tf, '•  ' + t, 12.5, MUTED, espaco=8, entrelinha=1.3)
    tf = caixa(s, MARGEM, Inches(5.1), LARG, Inches(0.9))
    par(tf, 'Nosso melhor sem professor é 0,6636. A linha 4 deles, com professor, '
            'é 0,7274. **A distância de 6,4 pontos é exatamente o que fomos medir.**',
        16, INK, primeiro=True, entrelinha=1.3)

    # 25 fim ------------------------------------------------------------------
    s = nova(prs, INK)
    eyebrow(s, 'CONCLUSÃO', True)
    titulo(s, 'O que levamos', True)
    for i, (n, r, c) in enumerate([
            ('exato', 'baseline reproduzido: MACs idênticos, 23 326 923', ON_DARK),
            ('+5,22 pp', 'a arquitetura rende isso sem professor nenhum', ON_DARK),
            ('−3,58 pp', 'o PCEN atrapalha, e era o que impedia a implantação', AMBER)]):
        stat(s, MARGEM + i * (col3 + Inches(0.25)), Inches(2.1), col3, n, r,
             escuro=True, cor=c, h=1.7)
    tf = caixa(s, MARGEM, Inches(4.2), LARG, Inches(1.8))
    par(tf, 'A tarefa é sobre o compromisso entre acurácia e custo. As submissões de '
            'maior acurácia levam de 9 a 38 segundos para processar 3 segundos de '
            'áudio: otimizaram a métrica e abandonaram o problema.',
        16, PAPER, primeiro=True, espaco=12, entrelinha=1.3)
    par(tf, 'Nosso trabalho mediu quanto do ganho se obtém **mantendo a restrição** '
            '— e encontrou um caminho mais simples e mais implantável que o original.',
        16, PAPER, entrelinha=1.3)
    rodape(s, 'Obrigado · github.com/GabrielFloriano03/Projeto_BioAcustics', True)

    # notas do apresentador ---------------------------------------------------
    slides = list(prs.slides)
    assert len(slides) == len(ordem), \
        f'{len(slides)} laminas construidas, {len(ordem)} no deck.json'
    for slide, sid in zip(slides, ordem):
        txt = notas.get(sid, '')
        if txt:
            slide.notes_slide.notes_text_frame.text = txt

    prs.save(str(SAIDA))
    return len(slides), ordem


if __name__ == '__main__':
    n, ordem = construir()
    kb = SAIDA.stat().st_size / 1024
    print(f'gerado : {SAIDA.relative_to(RAIZ)}')
    print(f'laminas: {n} (esperado {len(ordem)})')
    print(f'tamanho: {kb:.0f} KB')
