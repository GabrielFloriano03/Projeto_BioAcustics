"""
Gera a apresentacao para a turma de Biologia e o roteiro que a acompanha.

  Apresentacao/Apresentacao_Biologia.pptx   22 laminas, 16:9, notas em todas
  Apresentacao/ROTEIRO_Biologia.md          roteiro com tempos, falas e Q&A

As duas saidas vem da mesma fonte (a lista LAMINAS abaixo): o texto das notas
do apresentador e o roteiro nao podem divergir.

Publico: alunos de Biologia. Por isso os resultados aparecem como "acertos a
cada 100 cantos", o desenho experimental e comparado a um fatorial de campo, e
as duas pecas do modelo sao explicadas pela biologia da audicao.

Todos os numeros vem de Resultados/fiel/RESULTADO_FINAL.md, ESTADO.md e das
matrizes de confusao de S0b_fiel e S2_fiel (execucao 1).

Uso (da raiz do repositorio):
  python scripts/gerar_figuras_biologia.py    # sonogramas, uma vez
  python scripts/gerar_pptx_biologia.py
"""
import re
import uuid
from pathlib import Path

from lxml import etree
from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION, XL_LEGEND_POSITION, XL_TICK_MARK
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, MSO_AUTO_SIZE, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Emu, Inches, Pt

RAIZ = Path(__file__).resolve().parent.parent
APRES = RAIZ / 'Apresentacao'
IMG = APRES / 'img'
SAIDA = APRES / 'Apresentacao_Biologia.pptx'
ROTEIRO = APRES / 'ROTEIRO_Biologia.md'

# geometria, em polegadas
LS, AS = 13.333, 7.5
X0 = 0.6
W = LS - 2 * X0
YC = 1.95                       # topo do conteudo

# paleta do projeto (a mesma do deck principal)
INK = RGBColor(0x16, 0x25, 0x1F)
PAPER = RGBColor(0xF7, 0xF5, 0xEF)
TEAL = RGBColor(0x2F, 0x6F, 0x62)
TEAL_CLARO = RGBColor(0x3E, 0x8E, 0x7E)
RUST = RGBColor(0xA8, 0x50, 0x2A)
AMBER = RGBColor(0xD9, 0x8E, 0x3C)
MUTED = RGBColor(0x4A, 0x5A, 0x52)
ON_DARK = RGBColor(0xBF, 0xD8, 0xD0)
BANDA = RGBColor(0xED, 0xEA, 0xE0)
HIT = RGBColor(0xDC, 0xEA, 0xE4)
MISS = RGBColor(0xF2, 0xE0, 0xD5)
LINHA = RGBColor(0xD6, 0xD2, 0xC6)
CINZA_BARRA = RGBColor(0xB5, 0xC2, 0xBB)
BRANCO = RGBColor(0xFF, 0xFF, 0xFF)

FONTE = 'Calibri'


# ------------------------------------------------------------------ primitivas

def E(polegadas):
    """Polegadas -> EMU inteiro. Tabela com EMU fracionario corrompe o arquivo."""
    return Emu(int(round(Inches(polegadas))))


AL = {'l': PP_ALIGN.LEFT, 'c': PP_ALIGN.CENTER, 'r': PP_ALIGN.RIGHT}
ANC = {'t': MSO_ANCHOR.TOP, 'm': MSO_ANCHOR.MIDDLE, 'b': MSO_ANCHOR.BOTTOM}
TOKEN = re.compile(r'(\*\*.+?\*\*|_[^_]+?_)')


def P(t, tam=16, cor=None, b=False, it=False, al='l', ls=1.1, sa=6, bullet=False):
    return dict(t=t, tam=tam, cor=INK if cor is None else cor, b=b, it=it,
                al=al, ls=ls, sa=sa, bullet=bullet)


def _runs(p, texto, tam, cor, negrito=False, italico=False):
    """**negrito** e _italico_ inline."""
    for pedaco in TOKEN.split(texto):
        if not pedaco:
            continue
        b, it = negrito, italico
        if pedaco.startswith('**') and pedaco.endswith('**'):
            pedaco, b = pedaco[2:-2], True
        elif pedaco.startswith('_') and pedaco.endswith('_') and len(pedaco) > 2:
            pedaco, it = pedaco[1:-1], True
        r = p.add_run()
        r.text = pedaco
        f = r.font
        f.name = FONTE
        f.size = Pt(tam)
        f.color.rgb = cor
        f.bold = b
        f.italic = it


def _bullet(p, cor):
    pPr = p._p.get_or_add_pPr()
    pPr.set('marL', str(int(Inches(0.28))))
    pPr.set('indent', str(-int(Inches(0.28))))
    buClr = etree.SubElement(pPr, qn('a:buClr'))
    etree.SubElement(buClr, qn('a:srgbClr')).set('val', str(cor))
    etree.SubElement(pPr, qn('a:buFont')).set('typeface', 'Arial')
    etree.SubElement(pPr, qn('a:buChar')).set('char', '•')


def _paragrafos(tf, paras):
    for k, pa in enumerate(paras):
        d = pa if isinstance(pa, dict) else P(pa)
        p = tf.paragraphs[0] if k == 0 else tf.add_paragraph()
        p.alignment = AL[d['al']]
        p.line_spacing = d['ls']
        p.space_after = Pt(d['sa'])
        if d['bullet']:
            _bullet(p, TEAL)
        _runs(p, d['t'], d['tam'], d['cor'], d['b'], d['it'])


def texto(s, x, y, w, h, paras, anc='t', nome=None):
    tb = s.shapes.add_textbox(E(x), E(y), E(w), E(h))
    if nome:
        tb.name = nome
    tf = tb.text_frame
    tf.word_wrap = True
    tf.auto_size = MSO_AUTO_SIZE.NONE
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = ANC[anc]
    _paragrafos(tf, paras)
    return tb


def forma(s, tipo, x, y, w, h, fundo=None, borda=None, larg_borda=1.0, nome=None):
    f = s.shapes.add_shape(tipo, E(x), E(y), E(w), E(h))
    if fundo is None:
        f.fill.background()
    else:
        f.fill.solid()
        f.fill.fore_color.rgb = fundo
    if borda is None:
        f.line.fill.background()
    else:
        f.line.color.rgb = borda
        f.line.width = Pt(larg_borda)
    f.shadow.inherit = False
    if nome:
        f.name = nome
    return f


def cartao(s, x, y, w, h, fundo, borda=None, nome=None, raio=0.07):
    c = forma(s, MSO_SHAPE.ROUNDED_RECTANGLE, x, y, w, h, fundo, borda, nome=nome)
    c.adjustments[0] = raio
    return c


def circulo(s, x, y, d, fundo, rotulo='', cor=PAPER, tam=14, borda=None, nome=None):
    c = forma(s, MSO_SHAPE.OVAL, x, y, d, d, fundo, borda, larg_borda=1.25, nome=nome)
    if rotulo:
        tf = c.text_frame
        tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        tf.word_wrap = False
        p = tf.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        _runs(p, rotulo, tam, cor, negrito=True)
    return c


def linha(s, x1, y1, x2, y2, cor=LINHA, larg=2.0):
    c = s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, E(x1), E(y1), E(x2), E(y2))
    c.line.color.rgb = cor
    c.line.width = Pt(larg)
    return c


def imagem(s, caminho, x, y, w=None, h=None, nome=None, alt=None):
    pic = s.shapes.add_picture(str(caminho), E(x), E(y),
                               E(w) if w else None, E(h) if h else None)
    if nome:
        pic.name = nome
    if alt:
        pic._element.nvPicPr.cNvPr.set('descr', alt)
    return pic


def tabela(s, x, y, larguras, alt_linha, linhas, fundo_de, nome=None):
    nl, nc = len(linhas), len(linhas[0])
    gf = s.shapes.add_table(nl, nc, E(x), E(y), E(sum(larguras)), E(alt_linha * nl))
    if nome:
        gf.name = nome
    tbl = gf.table
    tbl.first_row = False
    tbl.horz_banding = False
    # "No Style, No Grid": as cores vem todas das celulas
    estilo = tbl._tbl.tblPr.find(qn('a:tableStyleId'))
    if estilo is None:
        estilo = etree.SubElement(tbl._tbl.tblPr, qn('a:tableStyleId'))
    estilo.text = '{2D5ABB26-0587-4C30-8999-92F81FD0307C}'
    for j, wd in enumerate(larguras):
        tbl.columns[j].width = E(wd)
    for r in range(nl):
        tbl.rows[r].height = E(alt_linha)
        for c in range(nc):
            cel = tbl.cell(r, c)
            cel.fill.solid()
            cel.fill.fore_color.rgb = fundo_de(r, c)
            cel.margin_left = cel.margin_right = Inches(0.15)
            cel.margin_top = cel.margin_bottom = Inches(0.04)
            cel.vertical_anchor = MSO_ANCHOR.MIDDLE
            spec = linhas[r][c]
            d = spec if isinstance(spec, dict) else P(spec)
            p = cel.text_frame.paragraphs[0]
            p.alignment = AL[d['al']]
            _runs(p, d['t'], d['tam'], d['cor'], d['b'], d['it'])
    return gf


def grafico_barras(s, x, y, w, h, categorias, series, cores, maximo,
                   tam_cat=15, tam_rot=16, legenda=False, gap=55, nome=None):
    cd = CategoryChartData()
    cd.categories = categorias
    for nome_serie, valores in series:
        cd.add_series(nome_serie, valores)
    gf = s.shapes.add_chart(XL_CHART_TYPE.BAR_CLUSTERED, E(x), E(y), E(w), E(h), cd)
    if nome:
        gf.name = nome
    ch = gf.chart
    ch.font.name = FONTE
    ch.font.size = Pt(tam_cat)
    ch.font.color.rgb = INK

    ca = ch.category_axis
    ca.reverse_order = True               # primeira categoria no topo
    ca.has_major_gridlines = False
    ca.major_tick_mark = XL_TICK_MARK.NONE
    ca.format.line.color.rgb = LINHA
    ca.tick_labels.font.size = Pt(tam_cat)
    ca.tick_labels.font.color.rgb = INK

    va = ch.value_axis
    va.minimum_scale = 0
    va.maximum_scale = maximo
    va.has_major_gridlines = False
    va.visible = False

    plot = ch.plots[0]
    plot.gap_width = gap
    plot.vary_by_categories = False
    if len(series) > 1:
        plot.overlap = -8
    plot.has_data_labels = True
    dl = plot.data_labels
    dl.number_format = '0.0' if maximo <= 100 and isinstance(series[0][1][0], float) else '0'
    dl.number_format_is_linked = False
    dl.position = XL_LABEL_POSITION.OUTSIDE_END
    dl.font.size = Pt(tam_rot)
    dl.font.bold = True
    dl.font.color.rgb = INK

    for serie, cor in zip(plot.series, cores):
        serie.format.fill.solid()
        serie.format.fill.fore_color.rgb = cor
        serie.format.line.fill.background()

    ch.has_title = False
    ch.has_legend = legenda
    if legenda:
        ch.legend.position = XL_LEGEND_POSITION.TOP
        ch.legend.include_in_layout = False
        ch.legend.font.size = Pt(14)
        ch.legend.font.color.rgb = INK
    return ch


# --------------------------------------------------------------- moldura comum

ETAPAS = [
    ('Calibrar a régua', 'rodar o código oficial e conferir'),
    ('Escolher o alvo', 'uma das equipes do ranking'),
    ('Achar a lacuna', 'o que ninguém mediu'),
    ('Reconstruir', 'do texto ao código'),
    ('Desenhar o teste', '4 combinações, 3 réplicas'),
    ('Medir', 'e traduzir em acertos'),
    ('Declarar limites', 'o que não sabemos'),
]
DESTAQUE = {3, 5}


def trilha(s, etapa):
    """Motivo visual: as etapas no canto, com a atual em destaque."""
    atuais = {etapa} if isinstance(etapa, int) else set(etapa)
    n = len(ETAPAS)
    d, gap = 0.30, 0.09
    x = LS - X0 - (n * d + (n - 1) * gap)
    for k in range(1, n + 1):
        xi = x + (k - 1) * (d + gap)
        if k in atuais:
            circulo(s, xi, 0.42, d, TEAL, str(k), PAPER, 11, nome=f'Etapa {k} (atual)')
        elif k < min(atuais):
            circulo(s, xi, 0.42, d, HIT, str(k), TEAL, 11, nome=f'Etapa {k}')
        else:
            circulo(s, xi, 0.42, d, None, str(k), MUTED, 11, borda=LINHA, nome=f'Etapa {k}')


def nova(prs, titulo, eyebrow=None, fundo=PAPER, etapa=None, tam=30,
         tx=X0, ty=0.8, tw=W, th=1.0, escuro=False):
    s = prs.slides.add_slide(prs.slide_layouts[5])          # "Title Only"
    s.background.fill.solid()
    s.background.fill.fore_color.rgb = fundo
    t = s.shapes.title
    t.left, t.top, t.width, t.height = E(tx), E(ty), E(tw), E(th)
    tf = t.text_frame
    tf.word_wrap = True
    tf.auto_size = MSO_AUTO_SIZE.NONE
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = MSO_ANCHOR.TOP
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.LEFT
    p.line_spacing = 1.0
    _runs(p, titulo, tam, PAPER if escuro else INK, negrito=True)
    if eyebrow:
        texto(s, X0, 0.44, 8.4, 0.3,
              [P(eyebrow, 12, ON_DARK if escuro else TEAL, b=True)], nome='Rótulo da seção')
    if etapa:
        trilha(s, etapa)
    return s


def rodape(s, t, escuro=False):
    texto(s, X0, AS - 0.55, W, 0.3, [P(t, 11, ON_DARK if escuro else MUTED)], nome='Rodapé')


# ---------------------------------------------------------------------- lâminas

def l01_capa(prs):
    s = nova(prs, 'Ensinar um chip a reconhecer aves', fundo=INK, escuro=True,
             tam=44, ty=2.05, tw=6.6, th=1.7)
    texto(s, X0, 1.2, 6.6, 0.35,
          [P('INTRODUÇÃO À BIOACÚSTICA COMPUTACIONAL · PUCRS', 12, ON_DARK, b=True)],
          nome='Disciplina')
    texto(s, X0, 3.85, 6.4, 1.3,
          [P('BioDCASE 2026 – Tarefa 3 bioacústica em hardware minúsculo.', 20, ON_DARK,
             ls=1.15)], nome='Subtítulo')
    texto(s, X0, 5.75, 6.4, 0.9,
          [P('Gabriel Floriano', 18, PAPER, b=True, sa=2)],
          nome='Autoria')
    imagem(s, IMG / 'sonograma_coruja_escuro.png', LS - 5.5, 0, w=5.5, h=7.5,
           nome='Sonograma da capa',
           alt='Sonograma de 3 segundos com o pio de uma coruja-do-mato')


def l02_problema(prs):
    s = nova(prs, 'Gravadores autônomos não são tão autônomos', 'POR QUE ISSO IMPORTA')
    texto(s, X0, YC, 11.2, 1.0,
          [P('No **monitoramento acústico passivo**, um gravador fica preso a uma árvore '
             'registrando tudo o que soa ao redor. Ele funciona sozinho — até a bateria '
             'ou o cartão acabarem.', 19, ls=1.2)])
    dados = [
        ('US$ 100–700', 'por gravador'),
        ('200–500 h', 'de bateria: poucas semanas em campo'),
        ('1 viagem', 'a cada troca de bateria ou cartão — e alguém ainda precisa ouvir '
                     'tudo depois'),
    ]
    wc = (W - 2 * 0.4) / 3
    for k, (num, rot) in enumerate(dados):
        x = X0 + k * (wc + 0.4)
        cartao(s, x, 3.35, wc, 2.65, BANDA, nome=f'Cartão {num}')
        texto(s, x + 0.3, 3.65, wc - 0.6, 0.9, [P(num, 40, TEAL, b=True)])
        texto(s, x + 0.3, 4.6, wc - 0.6, 1.3, [P(rot, 17, ls=1.15)])
    rodape(s, 'Custo e bateria: Carmantini et al., DCASE 2025 Workshop, pp. 80–84')


def l03_ideia(prs):
    s = nova(prs, 'E se o próprio gravador reconhecesse a ave?', 'A IDEIA')
    texto(s, X0, YC, 5.5, 4.6, [
        P('Em vez de gravar tudo, o aparelho **escuta, decide e guarda só o que '
          'importa**.', 19, ls=1.2, sa=14),
        P('A bateria dura mais e o cartão enche menos', 17, bullet=True, sa=8),
        P('Menos viagens ao campo', 17, bullet=True, sa=8),
        P('Menos vozes humanas gravadas sem consentimento', 17, bullet=True, sa=18),
        P('**O problema:** o “cérebro” disponível é um chip minúsculo.', 19, ls=1.2),
    ])
    xt = 6.55
    larg = [1.7, 2.25, 2.23]
    cab = lambda t: P(t, 15, PAPER, b=True)
    linhas = [
        [cab(''), cab('Notebook'), cab('Chip ESP32-S3')],
        [P('Memória', 15, MUTED, b=True), P('8–32 GB', 17), P('~512 KB', 17, TEAL, b=True)],
        [P('Energia', 15, MUTED, b=True), P('30–100 W', 17), P('miliwatts', 17, TEAL, b=True)],
        [P('Preço', 15, MUTED, b=True), P('milhares de reais', 17), P('dezenas de reais', 17, TEAL, b=True)],
    ]
    tabela(s, xt, YC, larg, 0.62, linhas,
           lambda r, c: INK if r == 0 else (BANDA if r % 2 else PAPER),
           nome='Notebook contra chip')
    cartao(s, xt, 4.75, sum(larg), 1.75, HIT, nome='Destaque da memória')
    texto(s, xt + 0.3, 4.95, 1.9, 1.35, [P('30 mil×', 34, TEAL, b=True)], anc='m')
    texto(s, xt + 2.25, 4.95, sum(larg) - 2.55, 1.35,
          [P('menos memória que um notebook. O chip tem menos espaço do que ocupa uma '
             'única foto de celular.', 16, ls=1.15)], anc='m')


def l04_desafio(prs):
    s = nova(prs, 'BioDCASE 2026: bioacústica em hardware minúsculo', 'O DESAFIO')
    texto(s, X0, YC, 5.4, 2.6, [
        P('Uma competição científica internacional, com equipes de vários países.',
          18, ls=1.2, sa=12),
        P('**Tarefa 3:** ouvir 3 segundos de áudio e dizer qual das **11 categorias** '
          'está ali — rodando **dentro do chip**.', 18, ls=1.2),
    ])
    cartao(s, X0, 4.6, 5.4, 1.9, HIT, nome='Por que um desafio encerrado')
    texto(s, X0 + 0.3, 4.8, 4.8, 1.5, [
        P('**Encerrado em junho de 2026.** Isso foi uma vantagem: temos o código oficial, '
          'o ranking e os relatórios técnicos das equipes para comparar.', 16, ls=1.2),
    ], anc='m')
    crit = [('✓', 'Acertos', 'quantos clipes classifica corretamente'),
            ('KB', 'Tamanho', 'quanto espaço o modelo ocupa no chip'),
            ('ms', 'Tempo', 'quanto demora para decidir'),
            ('RAM', 'Memória', 'quanta memória usa enquanto decide')]
    xg, wc, hc, g = 6.5, 3.0, 2.0, 0.23
    for k, (sim, nome, desc) in enumerate(crit):
        x = xg + (k % 2) * (wc + g)
        y = YC + (k // 2) * (hc + g)
        cartao(s, x, y, wc, hc, BANDA, nome=f'Critério {nome}')
        circulo(s, x + 0.25, y + 0.25, 0.62, TEAL, sim, PAPER, 14)
        texto(s, x + 1.0, y + 0.3, wc - 1.2, 0.5, [P(nome, 18, b=True)])
        texto(s, x + 0.25, y + 1.0, wc - 0.5, 0.9, [P(desc, 15, MUTED, ls=1.1)])
    texto(s, xg, YC + 2 * hc + g + 0.12, 2 * wc + g, 0.4,
          [P('Cada critério tem ranking próprio: ser o mais preciso não basta.', 15, MUTED, it=True)])


ESPECIES = [
    ('Tentilhão-comum', 'Fringilla coelebs'),
    ('Felosa-comum', 'Phylloscopus collybita'),
    ('Melro-preto', 'Turdus merula'),
    ('Toutinegra-de-barrete', 'Sylvia atricapilla'),
    ('Chapim-azul', 'Cyanistes caeruleus'),
    ('Chapim-real', 'Parus major'),
    ('Pica-pau-malhado-grande', 'Dendrocopos major'),
    ('Pato-real', 'Anas platyrhynchos'),
    ('Tordo-pinto', 'Turdus philomelos'),
    ('Coruja-do-mato', 'Strix aluco'),
]


def l05_dados(prs):
    s = nova(prs, '10 espécies europeias e uma categoria de ruído urbano', 'OS DADOS')
    wc, hc, gx, gy = (W - 3 * 0.25) / 4, 1.28, 0.25, 0.2
    cartoes = [(n, f'_{c}_') for n, c in ESPECIES] + [('Ruído urbano', 'sem ave: a categoria “nada”')]
    for k, (nome, sub) in enumerate(cartoes):
        x = X0 + (k % 4) * (wc + gx)
        y = YC + (k // 4) * (hc + gy)
        cartao(s, x, y, wc, hc, BANDA if k < 10 else HIT, nome=f'Classe {nome}')
        texto(s, x + 0.22, y + 0.1, wc - 0.44, hc - 0.2,
              [P(nome, 16, b=True, sa=2, ls=1.0), P(sub, 14, MUTED, ls=1.0)], anc='m')
    x = X0 + 3 * (wc + gx)
    y = YC + 2 * (hc + gy)
    cartao(s, x, y, wc, hc, INK, nome='Resumo dos dados')
    texto(s, x + 0.22, y + 0.1, wc - 0.44, hc - 0.2, [
        P('3 s por clipe', 16, PAPER, b=True, sa=2, ls=1.0),
        P('200 para treinar e 50 para testar, por categoria', 14, ON_DARK, ls=1.0),
    ], anc='m')
    rodape(s, 'Nomes populares em português europeu; o nome científico é a referência. '
              'Gravações na Alemanha, com unidades eciPi, anotadas por Ralph Martin.')


def l06_modelo_base(prs):
    s = nova(prs, 'O ponto de partida: como o modelo do desafio ouve', 'O MODELO-BASE DO DESAFIO')
    n, g = 4, 0.42
    wc = (W - (n - 1) * g) / n
    y, h = YC, 3.15
    etapas = [
        ('Ouvir', 'Os 3 s viram um **sonograma** de 40 faixas de frequência, numa escala '
                  'que imita o ouvido.'),
        ('Procurar padrões', 'Três camadas de **“lupas”** buscam traços simples, depois '
                             'combinações. E a imagem vai **encolhendo**.'),
        ('Resumir', 'Para cada padrão, **quanto** ele apareceu no clipe inteiro.'),
        ('Decidir', 'O resumo vira **11 notas**, uma por categoria. A maior é a resposta.'),
    ]
    yv, hv = y + 0.22, 0.95                 # faixa do desenho de cada etapa
    for k, (cab, corpo) in enumerate(etapas):
        x = X0 + k * (wc + g)
        cx = x + wc / 2
        cartao(s, x, y, wc, h, BANDA, nome=f'Etapa {cab}')
        if k < n - 1:
            forma(s, MSO_SHAPE.RIGHT_ARROW, x + wc + 0.08, y + h / 2 - 0.16, g - 0.16, 0.32,
                  CINZA_BARRA, nome='Seta')
        if k == 0:
            wi = hv * 7.2 / 4.0
            imagem(s, IMG / 'sonograma_coruja.png', cx - wi / 2, yv, w=wi, h=hv,
                   nome='Sonograma em miniatura', alt='Sonograma de 3 segundos')
        elif k == 1:
            lados, gq = [0.8, 0.52, 0.28], 0.22
            xi = cx - (sum(lados) + gq * (len(lados) - 1)) / 2
            for lado in lados:
                cartao(s, xi, yv + hv - lado, lado, lado, HIT, borda=TEAL,
                       nome='Imagem encolhendo', raio=0.12)
                xi += lado + gq
        elif k == 2:
            alturas = [0.35, 0.8, 0.5, 0.9, 0.25, 0.6, 0.45, 0.75, 0.3, 0.55]
            wb, gb = 0.13, 0.08
            xi = cx - (len(alturas) * wb + (len(alturas) - 1) * gb) / 2
            for a in alturas:
                forma(s, MSO_SHAPE.RECTANGLE, xi, yv + hv - a, wb, a, TEAL, nome='Barra do resumo')
                xi += wb + gb
        else:
            texto(s, x + 0.3, yv + 0.02, wc - 0.6, hv, [
                P('tentilhão 41%', 14, TEAL, b=True, sa=2, ls=1.0),
                P('tordo-pinto 20%', 14, MUTED, sa=2, ls=1.0),
                P('toutinegra 9% …', 14, MUTED, sa=0, ls=1.0)], nome='Exemplo de notas')
        circulo(s, x + 0.22, y + 1.38, 0.42, TEAL, str(k + 1), PAPER, 14)
        texto(s, x + 0.76, y + 1.38, wc - 0.95, 0.42, [P(cab, 17, b=True)], anc='m')
        texto(s, x + 0.22, y + 1.95, wc - 0.44, h - 2.05, [P(corpo, 14, ls=1.1)])
    yb = y + h + 0.3
    wl = 7.4
    cartao(s, X0, yb, wl, 1.3, MISS, nome='O ponto fraco')
    texto(s, X0 + 0.3, yb, wl - 0.6, 1.3, [
        P('**O ponto fraco:** cada “lupa” enxerga menos de 1 segundo de cada vez, e o resumo '
          'mistura tudo. O modelo sabe **quais** padrões apareceram, mas pouco sobre **como '
          'se encadeiam** — uma lista de ingredientes sem a receita.', 15, ls=1.12)], anc='m')
    xr = X0 + wl + 0.3
    cartao(s, xr, yb, LS - X0 - xr, 1.3, INK, nome='Números do modelo-base')
    texto(s, xr + 0.3, yb, LS - X0 - xr - 0.6, 1.3, [
        P('**97 mil** parâmetros', 15, PAPER, sa=2, ls=1.0),
        P('acerta **cerca de 57 em 100**', 15, PAPER, ls=1.0)], anc='m')


def l06_cronologia(prs):
    n = len(ETAPAS)
    s = nova(prs, f'O que fiz, em {n} etapas', 'CRONOLOGIA')
    col = W / n
    grupos = [('PREPARAR', 1, 2), ('RECONSTRUIR', 3, 4), ('TESTAR', 5, 6), ('CONCLUIR', 7, 7)]
    for nome, ini, fim in grupos:
        x = X0 + (ini - 1) * col + 0.06
        larg = (fim - ini + 1) * col - 0.12
        cartao(s, x, 2.05, larg, 3.4, BANDA, nome=f'Grupo {nome}', raio=0.05)
        texto(s, x, 2.2, larg, 0.3, [P(nome, 12, TEAL, b=True, al='c')])
    yc, d = 2.75, 0.82
    cx = [X0 + col * (k + 0.5) for k in range(n)]
    linha(s, cx[0], yc + d / 2, cx[-1], yc + d / 2, LINHA, 2.5)
    for k, (nome, desc) in enumerate(ETAPAS, start=1):
        c = cx[k - 1]
        circulo(s, c - d / 2, yc, d, AMBER if k in DESTAQUE else TEAL, str(k), PAPER, 22,
                nome=f'Etapa {k}')
        texto(s, c - col / 2 + 0.08, 3.8, col - 0.16, 0.75, [P(nome, 16, b=True, al='c', ls=1.0)])
        texto(s, c - col / 2 + 0.08, 4.55, col - 0.16, 1.5, [P(desc, 14, MUTED, al='c', ls=1.05)])
    texto(s, X0, 5.85, W, 0.45, [
        P('As etapas em laranja — **3 e 5** — são o que transforma uma cópia em ciência.',
          17, al='c')])


def l07_calibrar(prs):
    s = nova(prs, 'Antes de medir, calibrar a balança', 'ETAPAS 1 E 2 · PREPARAR', etapa=(1, 2))
    wc = (W - 0.4) / 2
    # etapa 1
    cartao(s, X0, YC, wc, 4.65, BANDA, nome='Etapa 1')
    texto(s, X0 + 0.35, YC + 0.3, wc - 0.7, 1.3, [
        P('1 · Rodamos o código oficial, sem mudar nada', 19, b=True, sa=8),
        P('Como pesar uma amostra: primeiro se confere a balança com um peso conhecido.',
          16, MUTED, ls=1.15)])
    for k, (num, rot) in enumerate([('56,5', 'acertos em 100, publicados pelos organizadores'),
                                    ('57,8', 'nos nossos 3 treinos (± 0,9)')]):
        y = YC + 1.75 + k * 0.95
        texto(s, X0 + 0.35, y, 1.6, 0.8, [P(num, 32, TEAL, b=True)], anc='m')
        texto(s, X0 + 2.0, y, wc - 2.35, 0.8, [P(rot, 16, ls=1.1)], anc='m')
    # etapa 2
    x2 = X0 + wc + 0.4
    cartao(s, x2, YC, wc, 4.65, BANDA, nome='Etapa 2')
    texto(s, x2 + 0.35, YC + 0.3, wc - 0.7, 1.3, [
        P('2 · Escolhemos quem reconstruir', 19, b=True, sa=8),
        P('Critério: só serve quem descreveu o método com detalhe suficiente para refazê-lo.',
          16, MUTED, ls=1.15)])
    opcoes = [(RUST, '×', '**1º lugar** — Hai et al. (China e Finlândia)',
               'Descartado: usa 19 modelos-professores que o relatório não descreve.'),
              (TEAL, '✓', '**8º lugar** — Guimarães e Falk (INRS, Canadá)',
               'Escolhido: método descrito em 3 páginas — mas sem código publicado.')]
    for k, (cor, sim, cab, desc) in enumerate(opcoes):
        y = YC + 1.75 + k * 1.4
        circulo(s, x2 + 0.35, y + 0.05, 0.5, cor, sim, PAPER, 16)
        texto(s, x2 + 1.05, y, wc - 1.4, 1.3, [P(cab, 16, sa=3), P(desc, 15, MUTED, ls=1.1)])


def l08a_mestre(prs):
    s = nova(prs, 'Mestre e aprendiz: o pequeno aprende com o grande',
             'ETAPA 3 · O MÉTODO DOS AUTORES', etapa=3)
    y, h = YC, 2.75
    ga = 0.45                                  # espaço das setas
    # o canto de treino
    wa = 2.35
    cartao(s, X0, y, wa, h, BANDA, nome='Canto de treino')
    alturas = [0.2, 0.45, 0.8, 0.55, 1.0, 0.7, 0.35, 0.9, 0.6, 0.3, 0.5, 0.25]
    wb_, gb_ = 0.08, 0.07
    xi = X0 + wa / 2 - (len(alturas) * wb_ + (len(alturas) - 1) * gb_) / 2
    for a in alturas:
        forma(s, MSO_SHAPE.RECTANGLE, xi, y + 0.95 - a / 2, wb_, a, TEAL, nome='Onda sonora')
        xi += wb_ + gb_
    texto(s, X0 + 0.2, y + 1.65, wa - 0.4, 0.95, [
        P('Um canto de **tentilhão**', 16, al='c', sa=2, ls=1.05),
        P('do conjunto de treino', 14, MUTED, al='c', ls=1.05)])
    # mestre e gabarito
    xb, wb = X0 + wa + ga, 4.4
    hm = 1.6
    cartao(s, xb, y, wb, hm, INK, nome='Mestre')
    texto(s, xb + 0.3, y, wb - 0.6, hm, [
        P('MESTRE · Perch 2.0 (Google)', 13, AMBER, b=True, sa=4),
        P('~12 milhões de botões · acerta 89 em 100 · **não cabe no chip**', 14, ON_DARK,
          sa=6, ls=1.05),
        P('“tentilhão 72% · tordo-pinto 19% · toutinegra 6% …”', 15, PAPER, b=True, ls=1.05)],
          anc='m')
    yg, hg = y + hm + 0.2, h - hm - 0.2
    cartao(s, xb, yg, wb, hg, PAPER, borda=LINHA, nome='Gabarito')
    texto(s, xb + 0.3, yg, wb - 0.6, hg, [
        P('GABARITO', 13, MUTED, b=True, sa=2),
        P('“tentilhão”, e mais nada', 15, b=True)], anc='m')
    # aprendiz
    xc = xb + wb + ga
    wc = LS - X0 - xc
    cartao(s, xc, y, wc, h, TEAL, nome='Aprendiz')
    texto(s, xc + 0.3, y, wc - 0.6, h, [
        P('APRENDIZ · Lite-Perch', 13, HIT, b=True, sa=2),
        P('criado pelos autores', 13, HIT, it=True, sa=10),
        P('**81 mil** botões: cerca de **150 vezes** menor', 15, PAPER, sa=10, ls=1.05),
        P('É corrigido para dar a **mesma resposta do mestre** e acertar o gabarito.', 15,
          PAPER, ls=1.1)], anc='m')
    for ym in (y + hm / 2, yg + hg / 2):
        for xs in (X0 + wa, xb + wb):
            forma(s, MSO_SHAPE.RIGHT_ARROW, xs + 0.08, ym - 0.13, ga - 0.16, 0.26,
                  CINZA_BARRA, nome='Seta')
    # o que o aprendiz aprende
    y3, h3, g3 = y + h + 0.3, 1.3, 0.3
    w3 = (W - 2 * g3) / 3
    itens = [('Imita as respostas',
              'inclusive as dúvidas: aprende **quem se parece com quem**.'),
             ('Copia a impressão interna',
              'a **dica do mestre**: como ele descreve o som por dentro.'),
             ('O mestre fica em casa',
              'depois do treino, **só o aprendiz** vai para o chip.')]
    for k, (cab, corpo) in enumerate(itens):
        x = X0 + k * (w3 + g3)
        cartao(s, x, y3, w3, h3, BANDA, nome=f'Item {k + 1}')
        circulo(s, x + 0.22, y3 + 0.2, 0.42, TEAL, str(k + 1), PAPER, 14)
        texto(s, x + 0.8, y3 + 0.18, w3 - 0.95, 0.45, [P(cab, 15, b=True)], anc='m')
        texto(s, x + 0.8, y3 + 0.62, w3 - 0.95, h3 - 0.66, [P(corpo, 14, ls=1.1)])
    texto(s, X0, y3 + h3 + 0.12, W, 0.4, [
        P('Como o filhote de mandarim, que aprende o canto imitando um tutor adulto.',
          15, MUTED, it=True)])


def l08_lacuna(prs):
    s = nova(prs, 'O aprendiz nunca foi testado sem o mestre', 'ETAPA 3 · ACHAR A LACUNA', etapa=3)
    texto(s, X0, YC, 5.6, 2.3, [
        P('O que falta na tabela', 19, b=True, sa=8),
        P('Reparem na coluna da direita: do segundo degrau em diante, o **mestre está sempre '
          'presente**.', 16, ls=1.15, sa=8),
        P('Então quanto vale cada peça **sozinha**, sem o mestre? **Ninguém mediu.**',
          16, ls=1.15)])
    cartao(s, X0, 4.35, 5.6, 1.15, BANDA, nome='Analogia do cursinho')
    texto(s, X0 + 0.3, 4.35, 5.0, 1.15, [
        P('É como avaliar um cursinho só com alunos que já têm **professor particular**.',
          17, it=True, ls=1.15)], anc='m')
    xt = 6.6
    texto(s, xt, YC, 6.1, 0.35,
          [P('A partir do modelo do desafio, os autores somaram uma peça por linha', 14, MUTED, it=True)])
    cab = lambda t, al='l': P(t, 14, PAPER, b=True, al=al)
    linhas = [[cab('Etapa'), cab('Acertos em 100', 'c'), cab('Mestre?', 'c')],
              [P('Ponto de partida', 16), P('56', 17, b=True, al='c'), P('—', 16, MUTED, al='c')],
              [P('+ mestre', 16), P('60', 17, b=True, al='c'), P('sim', 16, TEAL, b=True, al='c')],
              [P('+ filtro de ruído', 16), P('65', 17, b=True, al='c'), P('sim', 16, TEAL, b=True, al='c')],
              [P('+ dica do mestre', 16), P('70', 17, b=True, al='c'), P('sim', 16, TEAL, b=True, al='c')],
              [P('+ nova arquitetura', 16), P('73', 17, b=True, al='c'), P('sim', 16, TEAL, b=True, al='c')]]
    tabela(s, xt, YC + 0.45, [2.75, 1.85, 1.5], 0.52, linhas,
           lambda r, c: INK if r == 0 else (PAPER if r == 1 else HIT),
           nome='Ablação dos autores')
    cartao(s, X0, 5.85, W, 0.95, INK, nome='A pergunta do trabalho')
    texto(s, X0 + 0.4, 5.85, W - 0.8, 0.95, [
        P('**A nossa pergunta:** quanto de cada peça sobra para quem **não tem** o mestre?',
          20, PAPER)], anc='m')


def l08c_por_que(prs):
    s = nova(prs, 'Por que vale medir sem o mestre', 'ETAPA 3 · POR QUE ESSA PERGUNTA', etapa=3)
    n, g = 3, 0.35
    wc = (W - (n - 1) * g) / n
    y, h = YC, 3.45
    motivos = [
        ('Para quem vai usar',
         'Treinar com o mestre exige rodar um **modelo gigante** sobre cada canto do treino. '
         'Nem todo grupo de pesquisa tem essa estrutura.',
         'Saber o que funciona **sem ele** serve a quem não tem.'),
        ('Para a ciência',
         'Com o mestre sempre presente, parte do ganho de cada peça pode ser **do mestre**. '
         'Como testar um remédio só junto com outro.',
         'Separar é o único jeito de saber **a quem dar o crédito**.'),
        ('Para o chip',
         'Cada peça tem um **custo**: memória, bateria e trabalho para levá-la ao chip.',
         'Saber quanto cada uma rende diz **o que vale embarcar**.'),
    ]
    for k, (cab, corpo, conclusao) in enumerate(motivos):
        x = X0 + k * (wc + g)
        cartao(s, x, y, wc, h, BANDA, nome=f'Motivo {k + 1}')
        circulo(s, x + 0.3, y + 0.3, 0.5, TEAL, str(k + 1), PAPER, 16)
        texto(s, x + 0.95, y + 0.3, wc - 1.2, 0.5, [P(cab, 19, b=True)], anc='m')
        texto(s, x + 0.3, y + 1.05, wc - 0.6, 1.5, [P(corpo, 16, ls=1.15)])
        linha(s, x + 0.3, y + h - 0.95, x + wc - 0.3, y + h - 0.95, LINHA, 1.5)
        texto(s, x + 0.3, y + h - 0.85, wc - 0.6, 0.75, [P(conclusao, 16, TEAL, ls=1.1)])
    cartao(s, X0, 5.85, W, 0.95, INK, nome='Replicar é testar')
    texto(s, X0 + 0.4, 5.85, W - 0.8, 0.95, [
        P('Replicar não é copiar o número final: é **testar se cada afirmação se sustenta**.',
          20, PAPER)], anc='m')


def l08b_camadas(prs):
    s = nova(prs, 'Como o aprendiz ouve: as camadas do Lite-Perch', 'ETAPA 4 · RECONSTRUIR', etapa=4)
    n, g = 5, 0.26
    wc = (W - (n - 1) * g) / n
    y, h = YC, 2.95
    camadas = [
        ('Ouvir sem o fundo', 'PEÇA 1',
         'O mesmo sonograma de 40 faixas, passando por um **filtro de ruído**.'),
        ('Lupas de nascença', 'PEÇA 2',
         'A 1ª camada já nasce como **detector de trinados** e de notas que sobem ou descem.'),
        ('Ler as frequências', None,
         'Junta as 40 faixas num perfil por instante: encolhe **só a altura**, nunca o tempo.'),
        ('Ler o tempo', None,
         'Lupas com passos cada vez maiores enxergam **cerca de 2 s** de uma vez.'),
        ('Resumir e decidir', None,
         'Para cada padrão, a **média e a variação** no clipe. Depois, as 11 notas.'),
    ]
    for k, (cab, tag, corpo) in enumerate(camadas):
        x = X0 + k * (wc + g)
        cartao(s, x, y, wc, h, BANDA, nome=f'Camada {k + 1}')
        if k < n - 1:
            forma(s, MSO_SHAPE.RIGHT_ARROW, x + wc + 0.04, y + 0.31, g - 0.08, 0.2,
                  CINZA_BARRA, nome='Seta')
        circulo(s, x + 0.2, y + 0.2, 0.42, TEAL, str(k + 1), PAPER, 14)
        if tag:
            texto(s, x + 0.72, y + 0.2, wc - 0.9, 0.42, [P(tag, 12, RUST, b=True)], anc='m',
                  nome='Peça da próxima lâmina')
        texto(s, x + 0.2, y + 0.78, wc - 0.4, 0.62, [P(cab, 16, b=True, ls=1.0)])
        texto(s, x + 0.2, y + 1.42, wc - 0.4, h - 1.5, [P(corpo, 14, ls=1.1)])
    # quanto cada modelo enxerga de uma vez
    yb, wl = y + h + 0.3, 7.4
    texto(s, X0, yb, wl, 0.3, [P('Quanto cada um enxerga de uma vez, num clipe de 3 s', 13,
                                 MUTED, b=True)], nome='Legenda da régua')
    xt0, L = X0 + 2.3, wl - 2.4
    for i, (rot, seg, cor, val) in enumerate([('modelo do desafio', 0.7, CINZA_BARRA, '< 1 s'),
                                              ('Lite-Perch', 1.9, TEAL, '≈ 2 s')]):
        yr = yb + 0.42 + i * 0.42
        texto(s, X0, yr - 0.03, 2.15, 0.36, [P(rot, 14, MUTED, al='r', sa=0)], anc='m')
        forma(s, MSO_SHAPE.RECTANGLE, xt0, yr, L, 0.3, LINHA, nome='Clipe de 3 s')
        forma(s, MSO_SHAPE.RECTANGLE, xt0, yr, L * seg / 3, 0.3, cor, nome=f'Janela {rot}')
        texto(s, xt0 + L * seg / 3 + 0.1, yr - 0.03, 1.0, 0.36,
              [P(val, 14, INK if i == 0 else TEAL, b=True, sa=0)], anc='m')
    for i in range(4):
        texto(s, xt0 + L * i / 3 - 0.3, yb + 1.28, 0.6, 0.25, [P(f'{i} s', 11, MUTED, al='c', sa=0)])
    xr = X0 + wl + 0.3
    cartao(s, xr, yb, LS - X0 - xr, 1.5, INK, nome='O que muda')
    texto(s, xr + 0.3, yb, LS - X0 - xr - 0.6, 1.5, [
        P('O QUE MUDA EM RELAÇÃO AO MODELO DO DESAFIO', 12, ON_DARK, b=True, sa=6),
        P('enxerga **trechos mais longos**', 15, PAPER, sa=2, ls=1.0),
        P('a imagem **não encolhe no tempo**', 15, PAPER, sa=2, ls=1.0),
        P('resume com **média e variação**', 15, PAPER, ls=1.0)], anc='m')


def l09_pecas(prs):
    s = nova(prs, 'Duas peças inspiradas em como os animais ouvem', 'ETAPA 4 · RECONSTRUIR', etapa=4)
    wi = 5.9
    imagem(s, IMG / 'sonograma_coruja.png', X0, YC, w=wi, nome='Sonograma da coruja',
           alt='Sonograma de 3 segundos: faixa de ruído constante abaixo de 0,4 kHz e o pio '
               'da coruja como um traço fino perto de 0,9 kHz')
    texto(s, X0, YC + wi * 4.0 / 7.2 + 0.12, wi, 1.0, [
        P('Coruja-do-mato, 3 s. **Faixa clara embaixo:** ruído de fundo constante. '
          '**Traço laranja perto de 0,9 kHz**, de 1,4 a 2,2 s: o pio.', 14, MUTED, ls=1.1)])
    xr, wr = 6.9, LS - X0 - 6.9
    blocos = [('1', 'Filtro de ruído (PCEN)',
               'Como a **adaptação sensorial**: o ouvido deixa de perceber o zumbido da '
               'geladeira. Cada faixa de frequência estima o próprio fundo e o desconta.'),
              ('2', 'Filtros de Gabor',
               'Como os **neurônios do córtex auditivo**: a primeira camada nasce como '
               'detectores de padrões de tempo e frequência — trinados, notas que sobem ou '
               'descem.')]
    for k, (n, cab, corpo) in enumerate(blocos):
        y = YC + k * 2.12
        cartao(s, xr, y, wr, 1.95, BANDA, nome=f'Peça {n}')
        circulo(s, xr + 0.25, y + 0.25, 0.5, TEAL, n, PAPER, 16)
        texto(s, xr + 0.95, y + 0.27, wr - 1.2, 0.45, [P(cab, 18, b=True)])
        texto(s, xr + 0.25, y + 0.85, wr - 0.5, 1.05, [P(corpo, 15, ls=1.1)])


def l10_experimento(prs):
    s = nova(prs, 'Um experimento fatorial, como no campo', 'ETAPA 5 · DESENHAR O TESTE', etapa=5)
    texto(s, X0, YC, 5.0, 3.7, [
        P('Para saber se o **adubo** ou a **irrigação** aumenta a colheita, não se testa os '
          'dois juntos: testam-se **as quatro combinações**.', 18, ls=1.2, sa=14),
        P('Fizemos o mesmo com as duas peças: **arquitetura × filtro de ruído**.',
          18, ls=1.2, sa=14),
        P('E cada combinação foi treinada **3 vezes**: o treino tem variação natural, como '
          'duas parcelas com o mesmo tratamento.', 16, MUTED, ls=1.2),
    ])
    xg, wh, wcell, g = 6.05, 1.6, 2.4, 0.15
    xc = [xg + wh + g, xg + wh + g + wcell + g]
    for j, cab in enumerate(['sem filtro de ruído', 'com filtro de ruído']):
        texto(s, xc[j], YC, wcell, 0.4, [P(cab, 14, MUTED, b=True, al='c')], anc='b')
    celulas = [[('Controle', True), ('Só o filtro', False)],
               [('Só a arquitetura', False), ('As duas juntas', False)]]
    for i, cab in enumerate(['arquitetura original', 'nova arquitetura']):
        y = YC + 0.5 + i * (1.45 + g)
        texto(s, xg, y, wh, 1.45, [P(cab, 14, MUTED, b=True, al='r', ls=1.05)], anc='m')
        for j in range(2):
            rot, controle = celulas[i][j]
            cartao(s, xc[j], y, wcell, 1.45, HIT if controle else BANDA,
                   borda=TEAL if controle else None, nome=f'Tratamento {rot}')
            texto(s, xc[j], y, wcell, 1.45, [P(rot, 18, b=True, al='c')], anc='m')
    cartao(s, X0, 5.85, W, 0.95, INK, nome='Réplicas e variação natural')
    texto(s, X0 + 0.4, 5.85, W - 0.8, 0.95, [
        P('4 combinações × 3 réplicas = **12 treinos**. Variação natural entre réplicas: '
          '**± 1,4 acerto em 100** — diferenças menores que isso não contam.', 18, PAPER)], anc='m')


def l12_ler(prs):
    s = nova(prs, 'Como ler os números daqui em diante', 'ETAPA 6 · MEDIR', etapa=6)
    texto(s, X0, YC, W, 0.6, [
        P('**Acurácia 0,66** = o modelo acerta **66 de cada 100** cantos que nunca ouviu.', 22)])
    # régua de 0 a 100
    xr, wr, yb, hb = X0 + 0.2, W - 0.4, 4.0, 0.36
    px = lambda v: xr + wr * v / 100
    cartao(s, xr, yb, wr, hb, BANDA, nome='Régua de 0 a 100', raio=0.5)
    cartao(s, px(61), yb, px(69) - px(61), hb, TEAL, nome='Faixa dos nossos modelos', raio=0.2)
    for v in (0, 50, 100):
        texto(s, px(v) - 0.4, yb + hb + 0.08, 0.8, 0.3, [P(str(v), 13, MUTED, al='c')])
    marcas = [(9, MUTED, 'acaso: **9**', '1 entre 11 categorias'),
              (65, TEAL, 'nossos modelos: **61 a 69**', ''),
              (89, AMBER, 'mestre gigante: **89**', 'não cabe no chip')]
    for v, cor, rot, sub in marcas:
        if v != 65:
            circulo(s, px(v) - 0.17, yb + hb / 2 - 0.17, 0.34, cor, nome=f'Marca {v}')
        linha(s, px(v), yb - 0.08, px(v), yb - 0.4, cor, 1.5)
        texto(s, px(v) - 1.6, yb - 1.25, 3.2, 0.85,
              [P(rot, 17, cor if cor != MUTED else INK, al='c', sa=0)] +
              ([P(sub, 14, MUTED, al='c')] if sub else []), anc='b')
    cartao(s, X0, 5.2, W, 1.4, HIT, nome='Variação natural')
    circulo(s, X0 + 0.35, 5.5, 0.8, TEAL, '±', PAPER, 26)
    texto(s, X0 + 1.45, 5.2, W - 1.8, 1.4, [
        P('**± 1,4 acerto em 100** é a variação natural entre réplicas do mesmo tratamento. '
          'Diferença menor que isso, tratamos como ruído.', 18, ls=1.15)], anc='m')


def l13_arquitetura(prs):
    s = nova(prs, 'A nova arquitetura, sozinha, acerta 5 cantos a mais em cada 100',
             'RESULTADO 1', etapa=6)
    ch = grafico_barras(s, X0, YC, 6.9, 4.5,
                        ['Controle', 'Só o filtro de ruído', 'Só a nova arquitetura', 'As duas juntas'],
                        [('Acertos em 100', (61.1, 65.2, 66.4, 68.7))],
                        [CINZA_BARRA], 80, tam_cat=16, tam_rot=18, gap=45,
                        nome='Acertos em 100 por tratamento')
    pts = ch.plots[0].series[0].points
    for k, cor in enumerate([CINZA_BARRA, CINZA_BARRA, TEAL, CINZA_BARRA]):
        pts[k].format.fill.solid()
        pts[k].format.fill.fore_color.rgb = cor
    xr, wr = 7.85, LS - X0 - 7.85
    texto(s, xr, YC + 0.05, wr, 4.6, [
        P('61 → 66', 44, TEAL, b=True, sa=0, ls=1.0),
        P('acertos em 100, do controle à nova arquitetura', 15, MUTED, sa=16),
        P('13% menos erros', 26, b=True, sa=0, ls=1.0),
        P('39 erros em 100 viram 34', 15, MUTED, sa=16),
        P('A diferença é **quase 4 vezes** a variação natural: resultado firme.', 16, ls=1.15, sa=10),
        P('Os autores davam à arquitetura +3, sempre com o mestre. **Sozinha, ela rende +5.**',
          16, ls=1.15),
    ])
    rodape(s, 'Média de 3 réplicas por tratamento (com filtro, 6), 549 clipes de validação. '
              'Valores: 61,1 · 65,2 · 66,4 · 68,7.')


def l14_filtro(prs):
    s = nova(prs, 'O filtro de ruído também ajuda sem o mestre', 'RESULTADO 2', etapa=6)
    wi = 6.3
    imagem(s, IMG / 'filtro_coruja.png', X0, YC, w=wi, nome='Coruja sem e com o filtro',
           alt='Dois sonogramas do mesmo clipe da coruja. Sem filtro, o ruído grave ocupa a '
               'base. Com o filtro, o ruído constante some e o pio se destaca.')
    texto(s, X0, YC + wi * 3.6 / 7.2 + 0.12, wi, 1.0, [
        P('O mesmo clipe da coruja. Com o filtro, o **ruído grave constante some** e o canto '
          'se destaca.', 14, MUTED, ls=1.1)])
    xr, wr = 7.3, LS - X0 - 7.3
    cards = [(HIT, TEAL, '+4 acertos, sozinho',
              'De 61 para 65 em cada 100 no modelo do desafio: **3 vezes** a variação '
              'natural.'),
             (HIT, TEAL, '68,7 junto da nova arquitetura',
              'O **melhor resultado sem o mestre**: 7,5 acertos a mais que o controle.'),
             (BANDA, MUTED, 'Os ganhos somam em parte',
              'Sozinhas, as peças rendem +5 e +4; juntas, +7,5. As duas ajudam a separar o '
              'canto do fundo.')]
    for k, (fundo, cor, cab, corpo) in enumerate(cards):
        y = YC + k * 1.55
        cartao(s, xr, y, wr, 1.42, fundo, nome=f'Filtro: {cab}')
        texto(s, xr + 0.3, y + 0.18, wr - 0.6, 0.4, [P(cab, 17, cor, b=True)])
        texto(s, xr + 0.3, y + 0.6, wr - 0.6, 0.8, [P(corpo, 15, ls=1.1)])
    texto(s, X0, 6.65, W, 0.45, [
        P('Os autores mediram +5,2 com o mestre: o ganho do filtro não depende do mestre.',
          15, MUTED, it=True)])


# acertos em 50 clipes por espécie, execução 1 de S0b_fiel e de S2_fiel
POR_ESPECIE = [
    ('Ruído urbano', 43, 45), ('Coruja-do-mato', 42, 44), ('Pato-real', 37, 42),
    ('Felosa-comum', 28, 35), ('Tentilhão-comum', 28, 30), ('Tordo-pinto', 21, 30),
    ('Toutinegra-de-barrete', 28, 29), ('Pica-pau-malhado-grande', 33, 29), ('Chapim-real', 25, 28),
    ('Chapim-azul', 31, 26), ('Melro-preto', 22, 23),
]
assert sum(c for _, c, _ in POR_ESPECIE) == 338      # 338/549 = 0,6157 (S0b, exec. 1)
assert sum(n for _, _, n in POR_ESPECIE) == 361      # 361/549 = 0,6576 (S2, exec. 1)


def l15_especies(prs):
    s = nova(prs, 'Onde o modelo acerta e onde ainda confunde', 'RESULTADO 3 · POR ESPÉCIE', etapa=6)
    grafico_barras(s, X0, 1.8, 7.3, 4.95, [n for n, _, _ in POR_ESPECIE],
                   [('Controle', tuple(c for _, c, _ in POR_ESPECIE)),
                    ('Nova arquitetura', tuple(n for _, _, n in POR_ESPECIE))],
                   [CINZA_BARRA, TEAL], 55, tam_cat=13, tam_rot=11, legenda=True, gap=40,
                   nome='Acertos em 50 por espécie')
    xr, wr = 8.2, LS - X0 - 8.2
    blocos = [(TEAL, 1.45, [P('**Fácil:** ruído e coruja (43 a 45 de 50). Separar ave de '
                              'não-ave é simples; difícil é dizer _qual_ ave. A coruja canta '
                              'grave, longe das outras.', 15, ls=1.12)]),
              (TEAL, 1.45, [P('**Maiores ganhos:**', 15, sa=2),
                            P('tordo-pinto 21 → 30', 15, sa=0),
                            P('felosa-comum 28 → 35', 15, sa=0),
                            P('pato-real 37 → 42', 15, sa=0)]),
              (AMBER, 1.45, [P('**Ainda difícil:** chapim-real e chapim-azul, da mesma '
                               'família (Paridae), trocam-se 14 vezes no controle e 11 na '
                               'nova arquitetura.', 15, ls=1.12)])]
    y = YC
    for cor, alt, paras in blocos:
        circulo(s, xr, y + 0.08, 0.22, cor)
        texto(s, xr + 0.4, y, wr - 0.4, alt, paras)
        y += alt + 0.15
    rodape(s, 'Acertos em 50 clipes por espécie, uma réplica de cada modelo. '
              'Diferenças de poucos acertos numa espécie podem ser acaso.')


def l16_preco(prs):
    s = nova(prs, 'Mais acertos custam mais memória e mais bateria', 'O PREÇO', etapa=6)
    cards = [(HIT, TEAL, 'Acertos em 100', '61 → 66', '+5 acertos: 13% menos erros'),
             (MISS, RUST, 'Tamanho do arquivo no chip', '108 → 147 KB', '35% maior'),
             (MISS, RUST, 'Contas por clipe de 3 s', '23 → 115 mi',
              '5 vezes mais: mais tempo e energia por decisão')]
    wc = (W - 2 * 0.4) / 3
    for k, (fundo, cor, rot, num, sub) in enumerate(cards):
        x = X0 + k * (wc + 0.4)
        cartao(s, x, YC, wc, 3.0, fundo, nome=f'Custo {rot}')
        texto(s, x + 0.35, YC + 0.3, wc - 0.7, 0.45, [P(rot, 16, MUTED, b=True)])
        texto(s, x + 0.35, YC + 0.85, wc - 0.7, 0.9, [P(num, 36, cor, b=True)], anc='m')
        texto(s, x + 0.35, YC + 1.9, wc - 0.7, 0.95, [P(sub, 16, ls=1.12)])
    cartao(s, X0, 5.3, W, 1.45, INK, nome='A armadilha dos parâmetros')
    texto(s, X0 + 0.4, 5.3, W - 0.8, 1.45, [
        P('**Armadilha:** o modelo novo tem **16% menos parâmetros** — os “botões” que o '
          'treino ajusta. Mesmo assim, o arquivo é maior e o cálculo, 5× mais pesado. '
          '**Contar parâmetros não mede o custo num chip.**', 17, PAPER, ls=1.15)], anc='m')


def l17_mostramos(prs):
    s = nova(prs, 'O que de fato mostramos — e o que não mostramos', 'CONCLUSÃO', etapa=7)
    wl = (W - 0.4) * 0.55
    wr = W - 0.4 - wl
    cartao(s, X0, YC, wl, 4.75, HIT, nome='Mostramos')
    texto(s, X0 + 0.35, YC + 0.25, wl - 0.7, 0.45, [P('Mostramos, com dados', 19, TEAL, b=True)])
    itens = ['A nova arquitetura **vale por si**: +5 acertos em 100, sem mestre.',
             'O filtro de ruído **também**: +4 sozinho. Juntos, **68,7** contra 61,1.',
             'O modelo do desafio, refeito por nós, **bate com o oficial**: 57,8 contra 56,5.',
             'Contar parâmetros **engana**: menos parâmetros, arquivo maior e 5× mais contas.']
    for k, t in enumerate(itens):
        y = YC + 0.9 + k * 0.95
        circulo(s, X0 + 0.35, y + 0.03, 0.42, TEAL, str(k + 1), PAPER, 14)
        texto(s, X0 + 1.0, y, wl - 1.35, 0.9, [P(t, 16, ls=1.12)])
    x2 = X0 + wl + 0.4
    cartao(s, x2, YC, wr, 4.75, BANDA, nome='Não mostramos')
    texto(s, x2 + 0.35, YC + 0.25, wr - 0.7, 0.45, [P('Não mostramos', 19, RUST, b=True)])
    itens2 = ['**Que nosso filtro é idêntico ao deles** — o código não foi publicado.',
              '**Tempo e bateria reais** — não tínhamos a placa.',
              '**O resultado no teste secreto** do desafio — medimos na validação.',
              '**O sistema completo** — o mestre e os dados extras ficaram de fora.']
    for k, t in enumerate(itens2):
        y = YC + 0.9 + k * 0.95
        circulo(s, x2 + 0.35, y + 0.03, 0.42, RUST, '×', PAPER, 16)
        texto(s, x2 + 1.0, y, wr - 1.35, 0.9, [P(t, 15, ls=1.1)])


def l18_futuro(prs):
    s = nova(prs, 'Com mais tempo, o que faríamos', 'PRÓXIMOS PASSOS')
    col = [('EM DIAS', [('Comprar a placa', 'e medir tempo e bateria de verdade.'),
                        ('Combater a “decoreba”',
                         'o modelo acerta quase tudo no treino e bem menos em clipes novos. '
                         'Variar os dados ensina a generalizar.')]),
           ('EM SEMANAS', [('Levar o filtro ao chip',
                            'reescrevendo-o com contas que o chip faz bem. Agora sabemos que '
                            'vale a pena.'),
                           ('Enxugar as contas', 'para caber no orçamento de bateria.')]),
           ('COM MAIS FÔLEGO', [('Treinar com o mestre',
                                 'e os 86 mil clipes do Xeno-canto: daí veio a maior fatia do '
                                 'ganho dos autores.')])]
    wc = (W - 2 * 0.4) / 3
    linha(s, X0 + wc / 2, YC + 0.27, X0 + 2.5 * wc + 0.8, YC + 0.27, LINHA, 2.5)
    for k, (horiz, itens) in enumerate(col):
        x = X0 + k * (wc + 0.4)
        chip = cartao(s, x + wc / 2 - 0.95, YC, 1.9, 0.54, TEAL, nome=f'Horizonte {horiz}', raio=0.5)
        texto(s, x + wc / 2 - 0.95, YC, 1.9, 0.54, [P(horiz, 13, PAPER, b=True, al='c')], anc='m')
        cartao(s, x, YC + 0.8, wc, 3.05, BANDA, nome=f'Ações {horiz}')
        paras = []
        for cab, corpo in itens:
            paras += [P(cab, 17, b=True, sa=2), P(corpo, 15, ls=1.12, sa=14)]
        texto(s, x + 0.3, YC + 1.1, wc - 0.6, 2.7, paras)
    texto(s, X0, 6.1, W, 0.45, [
        P('Referência: com o mestre e os dados extras, os autores chegaram a '
          '**76,5 acertos em 100**.', 15, MUTED)])


def l19_fim(prs):
    s = nova(prs, 'Medir cada peça separadamente mudou a conclusão', fundo=INK, escuro=True,
             tam=40, ty=1.5, tw=6.6, th=2.2)
    texto(s, X0, 3.85, 6.4, 1.5, [
        P('Sem o mestre, as duas peças funcionam: a nova arquitetura rende +5 acertos em '
          'cada 100, e o filtro de ruído, +4.', 20, ON_DARK, ls=1.2)], nome='Mensagem')
    texto(s, X0, 5.6, 6.4, 1.2, [
        P('Obrigado — perguntas?', 26, AMBER, b=True, sa=4),
        P('Gabriel Floriano · PUCRS · Introdução à Bioacústica Computacional', 14, ON_DARK)],
          nome='Agradecimento')
    imagem(s, IMG / 'sonograma_coruja_escuro.png', LS - 5.5, 0, w=5.5, h=7.5,
           nome='Sonograma de encerramento',
           alt='Sonograma de 3 segundos com o pio de uma coruja-do-mato')


# -------------------------------------------------------- conteúdo do roteiro
# tempo em segundos; 'fala' vira a nota do apresentador e o corpo do roteiro

LAMINAS = [
    dict(fn=l01_capa, titulo='Ensinar um chip a reconhecer aves', bloco=1, tempo=30,
         fala='Boa tarde. Vou mostrar como se ensina um chip do tamanho de uma unha a '
              'reconhecer aves pelo canto, e o que descobrimos ao reconstruir, peça por '
              'peça, a solução de uma das equipes de uma competição internacional.\n'
              'A imagem ao lado é o que o computador "vê" de 3 segundos de gravação: um '
              'sonograma, que vocês conhecem bem.',
         transicao='Começo pelo problema de campo, que é de vocês.'),
    dict(fn=l02_problema, titulo='Gravadores autônomos não são tão autônomos', bloco=1, tempo=90,
         fala='No monitoramento acústico passivo, deixa-se um gravador no campo. Cada um custa '
              'de 100 a 700 dólares, e a bateria dura de 200 a 500 horas: poucas semanas.\n'
              'Cada troca de bateria ou de cartão exige uma viagem. E o trabalho não acaba aí: '
              'semanas de áudio precisam ser ouvidas ou processadas depois.\n'
              'A pergunta é: o próprio gravador pode fazer parte desse trabalho?',
         pergunta='Alguém aqui já precisou trocar bateria ou cartão de um gravador em campo?',
         transicao='A ideia que motiva o desafio é justamente essa.'),
    dict(fn=l03_ideia, titulo='E se o próprio gravador reconhecesse a ave?', bloco=1, tempo=75,
         fala='Se o aparelho reconhece a ave, ele grava só o que interessa: a bateria dura '
              'mais, o cartão enche menos, há menos viagens. E um ganho de privacidade: '
              'gravações de campo capturam vozes de pessoas que não sabem que foram gravadas.\n'
              'O preço é o chip. Ele tem cerca de 512 KB de memória, umas 30 mil vezes menos '
              'que um notebook, menos do que ocupa uma única foto de celular. Não tem placa '
              'de vídeo e consome miliwatts. O desafio inteiro é caber nisso.',
         transicao='Foi esse o desafio que escolhemos replicar.'),
    dict(fn=l04_desafio, titulo='BioDCASE 2026: bioacústica em hardware minúsculo', bloco=1, tempo=60,
         fala='O BioDCASE é uma competição científica internacional. Na Tarefa 3, o modelo '
              'ouve 3 segundos de áudio e diz qual das 11 categorias está ali, rodando dentro '
              'de um chip chamado ESP32-S3.\n'
              'São quatro critérios, cada um com ranking próprio: ser o mais preciso não '
              'basta se o modelo não couber ou demorar demais.\n'
              'O desafio encerrou em junho de 2026, e isso foi o que nos permitiu trabalhar: '
              'temos o código oficial, o ranking e os relatórios das equipes.',
         corte='Diga só "quatro critérios, cada um com ranking próprio" e passe.',
         transicao='Vejam com quais espécies.'),
    dict(fn=l05_dados, titulo='10 espécies europeias e uma categoria de ruído urbano', bloco=1, tempo=75,
         fala='Dez espécies comuns na Europa e uma categoria de ruído urbano: o "nada", que o '
              'modelo precisa reconhecer para não disparar à toa.\n'
              '200 clipes para treinar e 50 para testar por categoria. É pouco, e isso vai '
              'importar.\n'
              'Reparem em dois pares que vão reaparecer: os dois chapins, da mesma família, '
              'Paridae; e melro e tordo-pinto, do mesmo gênero, Turdus.',
         pergunta='Antes de ver os resultados: quais espécies vocês acham que o modelo mais '
                  'confunde? (A resposta vem na lâmina 18.)',
         transicao='Antes do trabalho em si, o ponto de partida: o modelo do desafio.'),
    dict(fn=l06_modelo_base, titulo='O ponto de partida: como o modelo do desafio ouve', bloco=1, tempo=75,
         fala='Antes do trabalho em si, o ponto de partida: o modelo que os organizadores '
              'entregam a todas as equipes. Ele trata o som como uma imagem.\n'
              'Primeiro, os 3 segundos viram um sonograma de 40 faixas de frequência, numa '
              'escala que imita o ouvido humano.\n'
              'Depois, três camadas de "lupas" percorrem essa imagem procurando padrões: '
              'primeiro traços simples, depois combinações, como notas e trinados. E a imagem '
              'vai encolhendo, guardando só o sinal mais forte de cada região. É isso que deixa '
              'o modelo barato.\n'
              'Então ele resume o clipe inteiro, anotando quanto cada padrão apareceu, e '
              'transforma esse resumo em 11 notas, uma por categoria. A maior é a resposta.\n'
              'O ponto fraco: cada lupa enxerga menos de um segundo de cada vez, e o resumo '
              'mistura tudo. O modelo sabe quais padrões apareceram, mas pouco sobre como eles '
              'se encadeiam: é uma lista de ingredientes sem a receita. Guardem isso, porque é '
              'o que a nova arquitetura muda.',
         transicao='Agora, as etapas do trabalho, em ordem.'),
    dict(fn=l06_cronologia, titulo='O que fiz, em 7 etapas', bloco=2, tempo=75,
         fala='O trabalho, em 7 etapas. O ponto importante: o objetivo não era ganhar o '
              'desafio, mas medir uma coisa que ninguém tinha medido.\n'
              'As etapas 1 e 2 preparam o terreno; 3 e 4 reconstroem; 5 e 6 testam; a 7 '
              'conclui.\n'
              'As duas em laranja são as que tornam isto ciência e não cópia: achar a '
              'pergunta e desenhar um experimento que a responda.\n'
              'A trilha de bolinhas no canto das próximas lâminas mostra em que etapa estamos.',
         transicao='Etapa 1: a balança.'),
    dict(fn=l07_calibrar, titulo='Antes de medir, calibrar a balança', bloco=2, tempo=90,
         fala='Antes de qualquer medida, rodamos o código oficial sem mudar nada, três vezes. '
              'Deu 57,8 acertos em 100, contra 56,5 publicados: dentro da variação. E o '
              'número de contas por clipe bateu até a unidade. Isso prova que o nosso '
              'ambiente reproduz o oficial.\n'
              'Depois escolhemos quem estudar. O 1º lugar foi descartado: o ganho dele vem de '
              '19 modelos-professores que o relatório não descreve, então é impossível '
              'refazer. Ficamos com o 8º, Guimarães e Falk, do Canadá: método bem descrito, '
              'embora sem código publicado.\n'
              'Replicar não é escolher o melhor; é escolher o que dá para refazer.',
         transicao='Para entender a lacuna, primeiro a técnica central deles.'),
    dict(fn=l08a_mestre, titulo='Mestre e aprendiz: o pequeno aprende com o grande', bloco=2, tempo=90,
         fala='Para entender a lacuna, primeiro a técnica central dos autores: mestre e aprendiz, '
              'que em computação se chama destilação.\n'
              'O mestre é o Perch 2.0, do Google: um modelo já consolidado, treinado com uma '
              'enorme coleção de sons de aves. Tem cerca de 12 milhões de botões e acerta 89 em '
              '100. Mas não cabe no chip.\n'
              'O aprendiz é o Lite-Perch, criado pelos autores: 81 mil botões, cerca de 150 vezes '
              'menor. Atenção ao nome: ele não é um Perch encolhido; é outro modelo, que aprende '
              'com o Perch.\n'
              'No treino, cada canto vai para os dois. O gabarito só diz "tentilhão". O mestre '
              'diz "tentilhão, mas parece um pouco tordo-pinto", e o aprendiz é corrigido para '
              'imitar essa resposta, inclusive as dúvidas. Assim aprende quais espécies se '
              'parecem. Os números na lâmina são ilustrativos.\n'
              'Ele também copia a impressão interna do mestre, o jeito como o mestre descreve o '
              'som por dentro: é a "dica do mestre" que vai aparecer na tabela.\n'
              'Terminado o treino, o mestre fica em casa: só o aprendiz vai para o chip. É como '
              'o filhote de mandarim, que aprende o canto imitando um tutor adulto.',
         transicao='Agora, a tabela deles.'),
    dict(fn=l08_lacuna, titulo='O aprendiz nunca foi testado sem o mestre', bloco=2, tempo=60,
         fala='Agora a tabela deles. Eles partiram do modelo do desafio, o mesmo da lâmina 6, '
              'e foram somando uma peça por linha: o mestre, o filtro de ruído, a dica do mestre '
              'e, só no último degrau, a nova arquitetura.\n'
              'Reparem na última coluna: do segundo degrau em diante, o mestre está sempre '
              'presente. Então quanto vale o filtro de ruído sozinho? E a arquitetura sozinha? '
              'Ninguém sabe.\n'
              'É como avaliar um cursinho só com alunos que já têm professor particular.\n'
              'Essa é a nossa pergunta: quanto de cada peça sobra para quem não tem o mestre?',
         transicao='E por que essa pergunta importa?'),
    dict(fn=l08c_por_que, titulo='Por que vale medir sem o mestre', bloco=2, tempo=60,
         fala='Por que gastar um experimento inteiro com essa pergunta? Por três motivos.\n'
              'Para quem vai usar: treinar com o mestre exige rodar um modelo gigante sobre cada '
              'canto do treino. Nem todo grupo de pesquisa tem essa estrutura. Saber o que '
              'funciona sem ele serve a quem não tem.\n'
              'Para a ciência: com o mestre sempre presente, parte do ganho atribuído a cada peça '
              'pode ser, na verdade, do mestre. Separar é o único jeito de saber a quem dar o '
              'crédito, como testar um remédio sozinho, e não só junto com outro.\n'
              'E para o chip: cada peça tem um custo em memória e bateria. Saber quanto cada uma '
              'rende diz o que vale a pena levar.\n'
              'Replicar não é copiar o número final; é testar se cada afirmação se sustenta.',
         transicao='Para responder, primeiro, como o aprendiz ouve.'),
    dict(fn=l08b_camadas, titulo='Como o aprendiz ouve: as camadas do Lite-Perch', bloco=2, tempo=90,
         fala='Esta é a arquitetura do aprendiz, que reconstruímos. Comparem com o modelo do '
              'desafio que vimos antes: a ideia é a mesma, tratar o som como imagem, mas cada '
              'camada muda.\n'
              'Primeiro, o sonograma passa por um filtro de ruído. Depois, a primeira camada de '
              'lupas já nasce como detectores de trinados. Essas são as duas peças da próxima '
              'lâmina.\n'
              'Em seguida, uma camada junta as 40 faixas de frequência num perfil por instante. '
              'A imagem encolhe só na altura, nunca no tempo.\n'
              'Então vem a camada do tempo: lupas que dão passos cada vez maiores enxergam cerca '
              'de 2 segundos de uma vez, contra menos de 1 no modelo do desafio. Pegam o '
              'encadeamento: a receita, não só os ingredientes.\n'
              'Por fim, o resumo anota, para cada padrão, a média e a variação ao longo do '
              'clipe, e decide entre as 11 categorias.',
         transicao='Agora, as duas peças inspiradas na biologia.'),
    dict(fn=l09_pecas, titulo='Duas peças inspiradas em como os animais ouvem', bloco=2, tempo=105,
         fala='São duas peças, e as duas vêm da biologia da audição.\n'
              'A primeira, o filtro PCEN, funciona como adaptação sensorial. No sonograma, a '
              'faixa clara embaixo é ruído constante; o pio da coruja é o traço fino perto de '
              '0,9 kHz. O filtro aprende o fundo de cada faixa de frequência e o desconta, '
              'como o ouvido deixa de perceber a geladeira.\n'
              'A segunda, os filtros de Gabor, vem da neurociência: a primeira camada do '
              'modelo nasce imitando os campos receptivos de neurônios do córtex auditivo, '
              'detectores de trinados e de notas que sobem e descem.\n'
              'Os autores não publicaram código. Escrevemos do zero a partir do texto, e '
              'conferimos: exatamente 81.451 parâmetros, como declarado, e o arquivo final a '
              '4,5% do deles.',
         transicao='Com as peças em mãos, desenhamos o teste.'),
    dict(fn=l10_experimento, titulo='Um experimento fatorial, como no campo', bloco=2, tempo=90,
         fala='Aqui vocês estão em casa. Para separar o efeito do adubo e da irrigação, não se '
              'testa os dois juntos: testam-se as quatro combinações. Fizemos o mesmo: '
              'arquitetura original ou nova, com ou sem filtro de ruído.\n'
              'E réplicas: o treino de um modelo tem variação natural. Dois treinos idênticos '
              'dão resultados um pouco diferentes, como duas parcelas com o mesmo tratamento. '
              'Três réplicas de cada, 12 treinos.\n'
              'Com isso medimos a variação natural: cerca de 1,4 acerto em 100. Qualquer '
              'diferença menor que isso não conta.',
         transicao='Antes dos resultados, como ler os números.'),
    dict(fn=l12_ler, titulo='Como ler os números daqui em diante', bloco=3, tempo=75,
         fala='Vou falar sempre em acertos a cada 100 cantos que o modelo nunca ouviu.\n'
              'Três referências: chutando ao acaso, com 11 categorias, acerta-se 9. O gigante '
              'que não cabe no chip acerta 89. Os nossos modelos ficam entre 61 e 69.\n'
              'E guardem o ± 1,4: é o tamanho da variação natural.',
         pergunta='Pelo sonograma que vimos: vocês acham que o filtro de ruído vai ajudar?',
         transicao='Resultado 1.'),
    dict(fn=l13_arquitetura, titulo='A nova arquitetura, sozinha, acerta 5 cantos a mais em cada 100', bloco=3, tempo=90,
         fala='O controle acerta 61. Com só a nova arquitetura, 66: cinco a mais em cada 100. '
              'Dito de outro jeito, os erros caem de 39 para 34, 13% a menos.\n'
              'A diferença é quase 4 vezes a variação natural: é um resultado firme.\n'
              'E o curioso: os autores atribuíam à arquitetura só +3, sempre com o mestre '
              'presente. Sozinha, ela rende mais.\n'
              'As outras duas barras usam o filtro de ruído, que vem a seguir.',
         transicao='E o filtro de ruído?'),
    dict(fn=l14_filtro, titulo='O filtro de ruído também ajuda sem o mestre', bloco=3, tempo=90,
         fala='Agora o filtro de ruído.\n'
              '[Imagem] O mesmo clipe da coruja, sem e com o filtro: o ruído grave constante '
              'some e o canto se destaca, como na adaptação sensorial.\n'
              'Sozinho, no modelo do desafio, o filtro rende 4 acertos a mais em cada 100: de '
              '61 para 65, três vezes a variação natural.\n'
              'Junto da nova arquitetura, chega a 68,7: o melhor resultado sem o mestre.\n'
              'Os ganhos somam em parte: sozinhas, as peças rendem 5 e 4; juntas, 7,5. Faz '
              'sentido, porque as duas ajudam a separar o canto do fundo.\n'
              'E os autores mediram +5,2 para o filtro com o mestre. Então o ganho dele também '
              'não depende do mestre.',
         corte='Pule o parágrafo de "somam em parte".',
         transicao='E espécie por espécie?'),
    dict(fn=l15_especies, titulo='Onde o modelo acerta e onde ainda confunde', bloco=3, tempo=90,
         fala='Cada barra é quantos clipes, de 50, o modelo acertou.\n'
              'Ruído e coruja: quase sempre certos. Separar ave de não-ave é fácil; o difícil '
              'é dizer qual ave.\n'
              'Os maiores ganhos foram tordo-pinto, felosa-comum e pato-real.\n'
              'E os chapins, lembram da pergunta? Continuam se confundindo: mesma família, '
              'cantos parecidos.\n'
              'Uma ressalva honesta: isto é uma réplica de cada modelo, com 50 clipes por '
              'espécie. Chapim-azul e pica-pau até caíram um pouco, mas diferenças de 4 ou 5 '
              'numa espécie podem ser acaso.',
         transicao='E o que custa esse ganho?'),
    dict(fn=l16_preco, titulo='Mais acertos custam mais memória e mais bateria', bloco=3, tempo=90,
         fala='Nada é de graça. A nova arquitetura acerta mais, mas o arquivo no chip cresce '
              '35% e o número de contas por clipe é 5 vezes maior. Num aparelho a bateria, '
              'isso é mais tempo e mais energia para cada decisão.\n'
              'Por que tantas contas? Para enxergar trechos longos, o Lite-Perch mantém a '
              'imagem grande até o fim, em vez de encolhê-la logo no começo como o modelo do '
              'desafio.\n'
              'E a armadilha: o modelo novo tem 16% menos parâmetros, os "botões" que o treino '
              'ajusta. Muita gente leria isso como "menor e mais barato". É o contrário. '
              'Contar parâmetros não mede o custo num chip.',
         corte='Pule o cartão escuro da armadilha; fale só dos três números.',
         transicao='Resumindo o que fica.'),
    dict(fn=l17_mostramos, titulo='O que de fato mostramos — e o que não mostramos', bloco=4, tempo=105,
         fala='Quatro coisas que mostramos, com dados. [Ler os quatro itens da esquerda.]\n'
              'E quatro que não mostramos, e é importante dizer. [Ler os da direita.]\n'
              'O primeiro da direita: os autores não publicaram o código, então '
              'reconstruímos o filtro pelo texto e não há como garantir que é idêntico.',
         transicao='Com mais tempo...'),
    dict(fn=l18_futuro, titulo='Com mais tempo, o que faríamos', bloco=4, tempo=90,
         fala='Em ordem de prioridade.\n'
              'Em dias: comprar a placa, para medir tempo e bateria reais; e combater a '
              '"decoreba". O modelo acerta quase tudo no treino e bem menos em clipes novos, '
              'sinal de que decora em vez de aprender. Variar os dados ensina a generalizar.\n'
              'Em semanas: levar o filtro de ruído ao chip, que agora sabemos que vale a pena, '
              'e enxugar as contas da arquitetura para caber no orçamento de bateria.\n'
              'Com mais fôlego: o mestre e os 86 mil clipes do Xeno-canto, que deram a maior '
              'fatia do ganho deles: chegaram a 76,5.',
         transicao='Para fechar.'),
    dict(fn=l19_fim, titulo='Medir cada peça separadamente mudou a conclusão', bloco=4, tempo=45,
         fala='Se fica uma coisa: medir cada peça separadamente mudou a conclusão. Os autores '
              'só mediram as peças junto com o mestre. Sem ele, as duas funcionam: a '
              'arquitetura rende cinco acertos a mais em cada 100; o filtro, quatro.\n'
              'É o mesmo princípio de um experimento fatorial, e vale para modelos e para '
              'organismos. Obrigado.',
         transicao=''),
]

BLOCOS = {1: 'Por que isso importa', 2: 'O que fizemos', 3: 'O que encontramos', 4: 'Fechamento'}


# ---------------------------------------------------------------- montagem

def secoes(prs):
    """Seções do PowerPoint (p14:sectionLst), uma por bloco do roteiro."""
    P14 = 'http://schemas.microsoft.com/office/powerpoint/2010/main'
    pres = prs.part._element
    ids = [str(s.id) for s in prs.slides._sldIdLst]
    extLst = pres.find(qn('p:extLst'))
    if extLst is None:
        extLst = etree.SubElement(pres, qn('p:extLst'))
    ext = etree.SubElement(extLst, qn('p:ext'))
    ext.set('uri', '{521415D9-36F7-43E2-AB2F-B90AF26B5E84}')
    lst = etree.SubElement(ext, f'{{{P14}}}sectionLst', nsmap={'p14': P14})
    for b, nome in BLOCOS.items():
        sec = etree.SubElement(lst, f'{{{P14}}}section')
        sec.set('name', nome)
        sec.set('id', '{' + str(uuid.uuid4()).upper() + '}')
        sl = etree.SubElement(sec, f'{{{P14}}}sldIdLst')
        for k, lam in enumerate(LAMINAS):
            if lam['bloco'] == b:
                etree.SubElement(sl, f'{{{P14}}}sldId').set('id', ids[k])


def mmss(seg):
    return f'{seg // 60}:{seg % 60:02d}'


def nota(lam, inicio):
    partes = [f'[{mmss(inicio)}–{mmss(inicio + lam["tempo"])} · {lam["tempo"]} s]', '',
              lam['fala']]
    if lam.get('pergunta'):
        partes += ['', 'PERGUNTE À TURMA: ' + lam['pergunta']]
    if lam.get('corte'):
        partes += ['', 'SE O TEMPO APERTAR: ' + lam['corte']]
    if lam.get('transicao'):
        partes += ['', 'TRANSIÇÃO: ' + lam['transicao']]
    return '\n'.join(partes)


def destino_seguro():
    """
    Não sobrescreve edições feitas à mão no PowerPoint.

    Se o .pptx foi salvo depois da última geração (o roteiro é gravado junto com ele),
    a nova versão vai para Apresentacao_Biologia_gerada.pptx e o arquivo editado fica
    intacto.
    """
    if SAIDA.exists() and ROTEIRO.exists() and SAIDA.stat().st_mtime > ROTEIRO.stat().st_mtime + 60:
        alt = SAIDA.with_name(SAIDA.stem + '_gerada.pptx')
        print(f'AVISO: {SAIDA.name} foi editado fora do script; gravando em {alt.name}')
        return alt
    return SAIDA


def gerar_pptx():
    prs = Presentation()
    prs.slide_width = E(LS)
    prs.slide_height = E(AS)
    prs.core_properties.title = 'Ensinar um chip a reconhecer aves'
    prs.core_properties.author = 'Gabriel Floriano'
    inicio = 0
    for lam in LAMINAS:
        lam['fn'](prs)
        prs.slides[-1].notes_slide.notes_text_frame.text = nota(lam, inicio)
        inicio += lam['tempo']
    secoes(prs)
    destino = destino_seguro()
    prs.save(destino)
    print(f'{destino.name}: {len(LAMINAS)} lâminas, {mmss(inicio)} de fala')
    return inicio


def gerar_roteiro(total):
    L = []
    w = L.append
    w('# Roteiro — apresentação para a turma de Biologia\n')
    w('Gerado por `scripts/gerar_pptx_biologia.py`, da mesma fonte que as notas do '
      'apresentador em `Apresentacao_Biologia.pptx`. Para mudar uma fala, edite o script e '
      'regere os dois.\n')
    w('## Em uma frase\n')
    w('> Medir cada peça separadamente mudou a conclusão: sem o mestre, a nova arquitetura '
      'e o filtro de ruído funcionam.\n')
    w(f'**Duração prevista:** {mmss(total)} de fala, deixando {mmss(30 * 60 - total)} de folga '
      'dentro dos 30 minutos. **Público:** alunos de Biologia, sem formação em computação.\n')
    w('**Três regras de tradução, para a apresentação inteira:**\n')
    w('1. Acurácia vira **acertos a cada 100 cantos** ("0,66" é "66 de cada 100").')
    w('2. Diferenças são sempre comparadas com a **variação natural entre réplicas** (± 1,4).')
    w('3. Termo técnico só com tradução na mesma frase: destilação = mestre e aprendiz; '
      'PCEN = filtro de ruído (adaptação sensorial); parâmetros = "botões" que o treino ajusta; '
      'contas por clipe = custo de bateria.\n')

    w('## Mapa do tempo\n')
    w('| # | Lâmina | Bloco | Duração | Começa em |')
    w('|---|---|---|---|---|')
    inicio = 0
    for k, lam in enumerate(LAMINAS, start=1):
        w(f'| {k} | {lam["titulo"]} | {BLOCOS[lam["bloco"]]} | {lam["tempo"]} s | {mmss(inicio)} |')
        lam['_inicio'] = inicio
        inicio += lam['tempo']
    w('')
    w('**Pontos de controle.** Se estiver atrasado em algum deles, use as instruções '
      '"Se o tempo apertar" das lâminas seguintes.\n')
    for k in (7, 15, 20):
        w(f'- Ao abrir a lâmina {k}: relógio em **{mmss(LAMINAS[k - 1]["_inicio"])}**')
    w('')

    for b, nome in BLOCOS.items():
        lams = [(k, l) for k, l in enumerate(LAMINAS, start=1) if l['bloco'] == b]
        dur = sum(l['tempo'] for _, l in lams)
        w(f'## Bloco {b} · {nome} ({mmss(dur)})\n')
        for k, lam in lams:
            ini = lam['_inicio']
            w(f'### {k} · {lam["titulo"]}\n')
            w(f'*{mmss(ini)} – {mmss(ini + lam["tempo"])} · {lam["tempo"]} s*\n')
            w('**Fale:**\n')
            for par in lam['fala'].split('\n'):
                w(f'> {par}\n>')
            L[-1] = L[-1][:-2]
            w('')
            if lam.get('pergunta'):
                w(f'**Pergunte à turma:** {lam["pergunta"]}\n')
            if lam.get('corte'):
                w(f'**Se o tempo apertar:** {lam["corte"]}\n')
            if lam.get('transicao'):
                w(f'**Transição:** *{lam["transicao"]}*\n')

    w('## Perguntas prováveis da turma\n')
    qa = [
        ('Por que não mandar o áudio para um computador potente, na nuvem?',
         'No campo raramente há internet, e transmitir áudio gasta muito mais bateria que '
         'processá-lo no próprio chip. Também há a questão de privacidade: decidir no aparelho '
         'e descartar o resto evita guardar vozes de pessoas.'),
        ('66 acertos em 100 é bom?',
         'Depende da referência. O acaso dá 9; o mestre gigante, que não cabe no chip, dá 89. '
         'A comparação justa é com o nosso controle, 61, treinado nas mesmas condições. As '
         'equipes do topo do desafio passaram de 74 usando o mestre e dados extras, que ficaram '
         'fora do nosso escopo, e foram medidas noutro conjunto de teste.'),
        ('Funcionaria com aves do Brasil?',
         'Não diretamente: o modelo só conhece estas 11 categorias e teria que ser retreinado '
         'com gravações daqui. O método, sim, se aplica igual.'),
        ('O filtro e a arquitetura somam os ganhos?',
         'Em parte. Sozinhos, rendem +4 e +5; juntos, +7,5, e não +9. As duas peças se '
         'sobrepõem um pouco: ambas ajudam a separar o canto do fundo.'),
        ('Vocês testaram no chip de verdade?',
         'Não. Sem a placa, medimos o tamanho do arquivo e o número de contas, mas não o tempo '
         'nem a bateria. O simulador oficial não funciona, segundo os próprios organizadores.'),
        ('O Lite-Perch é uma versão reduzida do Perch?',
         'Não. É outro modelo, criado pelos autores, com arquitetura própria e cerca de 81 mil '
         'parâmetros. O Perch 2.0 é um modelo consolidado do Google, muito maior, que serve '
         'só de professor durante o treino. O nome homenageia o mestre; no chip vai só o aluno.'),
        ('O que é um parâmetro?',
         'Um número ajustável do modelo, como um botão que o treino vai girando até o modelo '
         'acertar mais. O modelo novo tem cerca de 81 mil.'),
        ('E quando duas aves cantam ao mesmo tempo?',
         'Neste desafio cada clipe tem um único rótulo e foi recortado com a vocalização no '
         'centro. Em campo seria mais difícil: é uma limitação do conjunto de dados.'),
    ]
    for q, a in qa:
        w(f'**{q}**\n')
        w(f'{a}\n')

    w('## Números para ter na ponta da língua\n')
    w('| O quê | Valor | Como dizer |')
    w('|---|---|---|')
    nums = [
        ('Controle (arquitetura original)', '0,611', '61 acertos em 100'),
        ('Só a nova arquitetura', '0,664', '66 em 100: +5, ou 13% menos erros'),
        ('Só o filtro de ruído', '0,652', '+4: firme, cerca de 3 vezes a variação'),
        ('As duas juntas', '0,687', '68,7 em 100: o melhor sem o mestre'),
        ('Variação natural entre réplicas', '1,36 pp', '± 1,4 acerto em 100'),
        ('Acaso (11 categorias)', '0,091', '9 em 100'),
        ('Mestre Perch 2.0', '0,893', '89 em 100, não cabe no chip'),
        ('Sistema completo dos autores', '0,765', '76,5 em 100, com mestre e dados extras'),
        ('Baseline oficial reproduzido', '0,578 contra 0,565', 'dentro da variação'),
        ('Tamanho do arquivo', '108 → 147 KB', '35% maior'),
        ('Contas por clipe', '23,3 → 114,6 milhões', '5 vezes mais'),
        ('Parâmetros', '97.163 → 81.451', '16% menos, e mesmo assim mais caro'),
    ]
    for a, b, c in nums:
        w(f'| {a} | {b} | {c} |')
    w('')
    w('Fontes: `Resultados/fiel/RESULTADO_FINAL.md`, `ESTADO.md` e as matrizes de confusão '
      'da execução 1 de `S0b_fiel` e `S2_fiel` (lâmina 18).')
    ROTEIRO.write_text('\n'.join(L) + '\n', encoding='utf-8', newline='\n')


if __name__ == '__main__':
    total = gerar_pptx()
    gerar_roteiro(total)
    print(f'{ROTEIRO.name}: ok')
