# -*- coding: utf-8 -*-
"""Monta SLIDES_Brasileirao.pptx (16:9) a partir dos assets reais."""
import os
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

BASE = r"C:\Users\Gestor Estoque\BI_Brasileirao"
A = os.path.join(BASE, "assets")

VERDE = RGBColor(0x0B, 0x3D, 0x2E)
VERDE2 = RGBColor(0x12, 0x80, 0x5C)
OURO = RGBColor(0xE8, 0xB0, 0x4B)
CINZA = RGBColor(0x1F, 0x29, 0x37)
CINZA2 = RGBColor(0x5A, 0x60, 0x69)
CLARO = RGBColor(0xF4, 0xF7, 0xF5)
BRANCO = RGBColor(0xFF, 0xFF, 0xFF)
FONTE = "Segoe UI"

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
BLANK = prs.slide_layouts[6]


def add_slide():
    return prs.slides.add_slide(BLANK)


def rect(s, x, y, w, h, fill=None, line=None, shape=MSO_SHAPE.RECTANGLE, lw=1):
    sp = s.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    sp.shadow.inherit = False
    if fill is None:
        sp.fill.background()
    else:
        sp.fill.solid()
        sp.fill.fore_color.rgb = fill
    if line is None:
        sp.line.fill.background()
    else:
        sp.line.color.rgb = line
        sp.line.width = Pt(lw)
    return sp


def txt(s, x, y, w, h, text, size=18, bold=False, color=CINZA, align=PP_ALIGN.LEFT,
        italic=False, anchor=MSO_ANCHOR.TOP, spacing=1.0, space_after=0):
    tb = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = Inches(0.02)
    tf.margin_top = tf.margin_bottom = 0
    lines = text.split("\n")
    for i, ln in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.line_spacing = spacing
        p.space_after = Pt(space_after)
        r = p.add_run()
        r.text = ln
        r.font.size = Pt(size)
        r.font.bold = bold
        r.font.italic = italic
        r.font.name = FONTE
        r.font.color.rgb = color
    return tb


def header(s, kicker, title):
    rect(s, 0, 0, 13.333, 0.09, fill=OURO)
    if kicker:
        txt(s, 0.75, 0.42, 11.8, 0.3, kicker.upper(), size=11.5, bold=True, color=VERDE2)
    txt(s, 0.75, 0.68, 11.8, 0.75, title, size=30, bold=True, color=VERDE)


def footer(s, n):
    txt(s, 0.75, 7.08, 9.0, 0.3,
        "Desempenho dos Times — Brasileirão Série A · Painel de BI (2003–2024)",
        size=10, color=RGBColor(0x9A, 0xA1, 0xAA))
    txt(s, 12.3, 7.08, 0.5, 0.3, str(n), size=10, bold=True, color=VERDE2, align=PP_ALIGN.RIGHT)


def notes(s, text):
    s.notes_slide.notes_text_frame.text = text


def pic(s, name, x, y, w=None, h=None):
    p = os.path.join(A, name)
    kw = {}
    if w:
        kw["width"] = Inches(w)
    if h:
        kw["height"] = Inches(h)
    return s.shapes.add_picture(p, Inches(x), Inches(y), **kw)


# ---------------------------------------------------------------- 1 CAPA
s = add_slide()
s.shapes.add_picture(os.path.join(A, "cover_bg.png"), 0, 0,
                     width=prs.slide_width, height=prs.slide_height)
txt(s, 0.95, 0.95, 8.0, 0.35, "TRABALHO FINAL  ·  BUSINESS INTELLIGENCE",
    size=12, bold=True, color=OURO)
txt(s, 0.95, 1.55, 9.6, 1.9,
    "Desempenho dos Times\nBrasileirão Série A", size=46, bold=True, color=BRANCO, spacing=1.0)
rect(s, 0.98, 3.62, 1.6, 0.06, fill=OURO)
txt(s, 0.95, 3.9, 9.0, 0.4, "Painel de BI interativo  ·  2003–2024  ·  dados públicos do Campeonato Brasileiro",
    size=17.5, color=RGBColor(0xD8, 0xE8, 0xE1))
txt(s, 0.95, 4.45, 9.0, 0.4, "Disciplina: Business Intelligence   ·   Professor: Alan Carlos   ·   Equipe: ____________________",
    size=14.5, bold=True, color=BRANCO)
q = rect(s, 0.95, 5.35, 9.6, 1.35, fill=RGBColor(0x0A, 0x33, 0x27), line=RGBColor(0x1F, 0x5C, 0x4A))
rect(s, 1.2, 5.6, 0.075, 0.85, fill=OURO)
txt(s, 1.5, 5.58, 8.8, 0.95,
    "“A mente que se abre a uma nova ideia jamais voltará ao seu tamanho original.”\nAlbert Einstein",
    size=16.5, italic=True, color=RGBColor(0xE6, 0xF0, 0xEB), spacing=1.15)
notes(s, "Abertura. Apresentar o tema, o professor Alan Carlos e a frase de Einstein. "
         "Dizer que o painel foi construído do zero com dados públicos: 8.785 partidas reais.")

# ---------------------------------------------------------------- 2 EQUIPE
s = add_slide()
header(s, "Quem fez o quê", "Equipe e divisão de trabalho")
papeis = [
    ("Power Query", "Extração, limpeza, unpivot\ne padronização da base"),
    ("DAX & Modelo", "Modelo estrela, medidas\ne relacionamentos"),
    ("Design & UX", "Layout, paleta, KPIs\ne experiências de filtro"),
    ("Análise", "Diagnóstico do Fortaleza\n2024 e plano de ação"),
    ("Apresentação", "Roteiro, slides\ne demonstração ao vivo"),
]
x = 0.75
for i, (tit, desc) in enumerate(papeis):
    xx = x + i * 2.47
    rect(s, xx, 1.85, 2.28, 3.05, fill=CLARO, line=RGBColor(0xD9, 0xE3, 0xDE))
    rect(s, xx, 1.85, 2.28, 0.07, fill=OURO if i % 2 else VERDE2)
    txt(s, xx + 0.2, 2.08, 1.9, 0.35, f"0{i+1}", size=13, bold=True, color=OURO)
    txt(s, xx + 0.2, 2.42, 1.95, 0.6, tit, size=17, bold=True, color=VERDE)
    txt(s, xx + 0.2, 3.05, 1.95, 1.0, desc, size=13, color=CINZA2, spacing=1.15)
    txt(s, xx + 0.2, 4.25, 1.9, 0.35, "Nome:", size=12, bold=True, color=CINZA2)
    rect(s, xx + 0.2, 4.52, 1.85, 0.02, fill=RGBColor(0xB8, 0xC4, 0xBE))
txt(s, 0.75, 5.3, 11.8, 0.4, "Atenção: uma pessoa pode acumular papéis — o importante é demonstrar domínio de cada etapa na banca.",
    size=13.5, italic=True, color=VERDE2)
footer(s, 2)
notes(s, "Preencher os nomes. Explicar rapidamente o papel de cada um. Enfatizar que todos sabem "
         "explicar o fluxo completo, mesmo tendo se aprofundado em uma etapa.")

# ---------------------------------------------------------------- 3 PROBLEMA
s = add_slide()
header(s, "Seção 1 · Definição do problema", "Dados dispersos, decisões no escuro")
cols = [
    ("O problema", "8.785 partidas em uma planilha bruta, sem visão consolidada.\nQuem rende mais? Casa ou fora? O jogo ficou mais ofensivo?"),
    ("Por que importa", "Clubes, comissões e patrocinadores decidem com achismo.\nSem indicadores, o histórico não vira estratégia."),
    ("O objetivo", "Transformar dados em decisão:\ndados → informação → decisão → ação,\ncom um painel interativo que responde em segundos."),
]
for i, (tit, desc) in enumerate(cols):
    xx = 0.75 + i * 4.02
    rect(s, xx, 1.85, 3.75, 2.55, fill=CLARO, line=RGBColor(0xD9, 0xE3, 0xDE))
    txt(s, xx + 0.25, 2.02, 3.2, 0.35, tit, size=17.5, bold=True, color=VERDE)
    txt(s, xx + 0.25, 2.48, 3.28, 1.8, desc, size=13.5, color=CINZA2, spacing=1.2)
chain = ["DADOS", "INFORMAÇÃO", "DECISÃO", "AÇÃO"]
for i, c in enumerate(chain):
    xx = 0.75 + i * 3.03
    fill = VERDE if i < 3 else OURO
    txt(s, xx, 5.0, 2.75, 0.55, c, size=15, bold=True,
        color=BRANCO if i < 3 else CINZA, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    rect(s, xx, 5.0, 2.75, 0.55, fill=fill)
    txt(s, xx, 5.0, 2.75, 0.55, c, size=15, bold=True,
        color=BRANCO if i < 3 else CINZA, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    if i < 3:
        txt(s, xx + 2.76, 5.0, 0.26, 0.55, "›", size=22, bold=True, color=VERDE2,
            align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
footer(s, 3)
notes(s, "Contextualizar a dor: planilha sem visão consolidada. Perguntas de negócio que o painel responde. "
         "Fechar com a cadeia dados → informação → decisão → ação.")

# ---------------------------------------------------------------- 4 METADADOS
s = add_slide()
header(s, "Seção 2 · Metadados e estrutura", "Fonte pública e modelo estrela")
b = ("• Fonte: base pública de partidas da Série A (GitHub).\n"
     "• 8.785 partidas · 16 colunas · 2003 a 2024 · 45 clubes.\n"
     "• Data, times, placares, arena, UF e formações/técnicos.\n"
     "• Modelo estrela com fato no grão clube × partida.")
txt(s, 0.75, 1.72, 5.6, 2.1, b, size=14, color=CINZA2, spacing=1.25, space_after=5)
for i, (t, d) in enumerate([("fato_time", "17.570 linhas"),
                            ("dim_times", "45 clubes"),
                            ("dim_calendario", "ano · mês · trimestre")]):
    xx = 0.75 + i * 1.92
    rect(s, xx, 4.15, 1.78, 0.95, fill=VERDE if i == 0 else CLARO,
         line=None if i == 0 else RGBColor(0xD9, 0xE3, 0xDE))
    txt(s, xx + 0.12, 4.26, 1.55, 0.3, t, size=13, bold=True,
        color=BRANCO if i == 0 else VERDE)
    txt(s, xx + 0.12, 4.58, 1.55, 0.3, d, size=11,
        color=RGBColor(0xD8, 0xE8, 0xE1) if i == 0 else CINZA2)
txt(s, 0.75, 3.9, 6.0, 0.25, "Tabelas do modelo", size=12, bold=True, color=CINZA2)
pic(s, "metadados.png", 6.62, 1.7, w=5.9)
txt(s, 6.62, 3.12, 6.0, 0.3, "Print real da base bruta — dados/bruto.csv",
    size=11, italic=True, color=CINZA2)
txt(s, 6.62, 3.6, 5.9, 1.4,
    "A partida vira duas linhas (casa e fora) no unpivot — assim qualquer clube pode ser analisado "
    "como protagonista sem duplicar relacionamentos.",
    size=13, color=CINZA2, spacing=1.2)
footer(s, 4)
notes(s, "Mostrar a fonte, as 16 colunas e o modelo estrela. Explicar por que o grão clube × partida "
         "facilita filtros por time, mando e estado.")

# ---------------------------------------------------------------- 5 PRÉ-PROCESSAMENTO
s = add_slide()
header(s, "Seção 3 · Pré-processamento", "Do CSV bruto ao modelo confiável")
b = ("• Limpeza: 0 duplicatas, padronização de nomes de clubes e arenas vazias → “Não informado”.\n"
     "• Transformação: data texto → Data, TotalGols, Resultado e Pontos (3/1/0).\n"
     "• Unpivot: visão casa + visão fora empilhadas = 17.570 linhas.\n"
     "• Redução: apenas Série A, recorte 2003–2024, só colunas usadas na análise.")
txt(s, 0.75, 1.72, 5.55, 2.6, b, size=14, color=CINZA2, spacing=1.35, space_after=6)
rect(s, 0.75, 4.42, 5.2, 1.35, fill=CLARO, line=RGBColor(0xD9, 0xE3, 0xDE))
txt(s, 0.95, 4.55, 4.9, 0.3, "Trilha de qualidade", size=12.5, bold=True, color=VERDE)
txt(s, 0.95, 4.85, 4.85, 0.85,
    "bruto 8.785 → sem nulos essenciais → tipos corretos → unpivot 17.570 → medidas validadas",
    size=12.5, color=CINZA2, spacing=1.2)
pic(s, "etapas.png", 6.7, 1.6, w=5.8)
txt(s, 6.7, 4.72, 6.0, 0.3, "Etapas Aplicadas da consulta fato_time",
    size=11, italic=True, color=CINZA2)
txt(s, 6.7, 5.05, 5.95, 0.9,
    "Cada passo é rastreável no Power Query: dá para auditar e reproduzir todo o processo.",
    size=13, color=CINZA2, spacing=1.2)
footer(s, 5)
notes(s, "Explicar limpeza, transformação e redução. Se a banca pedir, mostrar ao vivo as Etapas "
         "Aplicadas no Power Query. Destacar que a base final tem 17.570 linhas.")

# ---------------------------------------------------------------- 6 DASHBOARD
s = add_slide()
header(s, "Seção 4 · Dashboard", "O painel: leitura executiva em 5 indicadores")
pic(s, "dash_canvas.png", 2.54, 1.48, h=4.92)
txt(s, 0.75, 6.6, 11.8, 0.35,
    "Print real do arquivo BI_Brasileirao.pbix — dados embutidos, sem necessidade de atualizar.",
    size=11.5, italic=True, color=CINZA2)
footer(s, 6)
notes(s, "Aqui começa a demo ao vivo: abrir o .pbix. KPIs: 8.785 partidas, 23 mil gols, média 2,56, "
         "aproveitamento 45,6%, 36,8% de vitórias. Apontar ranking, linha, donut e Casa × Fora.")

# ---------------------------------------------------------------- 7 INTERATIVIDADE
s = add_slide()
header(s, "Interatividade obrigatória", "Filtros combinados e gráficos que conversam")
steps = [
    ("1", "Filtre a temporada", "Selecione 2024 no filtro de Temporada.\nTodos os visuais se recalculam na hora."),
    ("2", "Clique em Fortaleza", "Clique na barra do clube no ranking.\nLinha, donut e Casa × Fora reagem juntos."),
    ("3", "Combine filtros", "Some Estado ou Mando (Casa/Fora) com Ctrl.\nAs quatro segmentações funcionam em conjunto."),
]
for i, (n, tit, desc) in enumerate(steps):
    xx = 0.75 + i * 4.02
    rect(s, xx, 1.85, 3.75, 2.15, fill=CLARO, line=RGBColor(0xD9, 0xE3, 0xDE))
    rect(s, xx + 0.22, 2.0, 0.46, 0.46, fill=OURO, shape=MSO_SHAPE.OVAL)
    txt(s, xx + 0.22, 2.0, 0.46, 0.46, n, size=16, bold=True, color=CINZA,
        align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    txt(s, xx + 0.8, 2.05, 2.75, 0.4, tit, size=16, bold=True, color=VERDE)
    txt(s, xx + 0.25, 2.7, 3.3, 1.15, desc, size=13, color=CINZA2, spacing=1.2)
rect(s, 0.75, 4.35, 11.83, 0.95, fill=VERDE)
txt(s, 1.0, 4.45, 11.3, 0.75,
    "“Os gráficos conversam entre si — não é um painel estático.”",
    size=20, bold=True, italic=True, color=BRANCO, anchor=MSO_ANCHOR.MIDDLE)
txt(s, 0.75, 5.6, 11.8, 0.6,
    "A demonstração é feita ao vivo no Power BI: filtrar 2024, clicar em Fortaleza e narrar cada mudança.",
    size=13.5, color=CINZA2)
footer(s, 7)
notes(s, "Demonstração ao vivo: narrar cada clique. Temporada 2024 → clicar Fortaleza. "
         "Mostrar que linha, donut e gap mudam juntos. Frase-chave obrigatória.")

# ---------------------------------------------------------------- 8 JUSTIFICATIVA
s = add_slide()
header(s, "Seção 5 · Justificativa visual", "Cada visual tem um porquê")
tiles = [
    ("Barras", "COMPARAÇÃO", "Nomes legíveis no eixo vertical; ideal para ranking de aproveitamento entre clubes."),
    ("Linha", "TENDÊNCIA", "Melhor forma de mostrar evolução ano a ano da média de gols."),
    ("Donut", "PROPORÇÃO", "Poucas categorias (vitória/empate/derrota) com leitura rápida da fatia de empates."),
    ("Casa × Fora", "CONTRASTE", "Barras agrupadas comparam dois contextos do mesmo clube e expõem o gap de mando."),
]
for i, (t, tag, d) in enumerate(tiles):
    xx = 0.75 + (i % 2) * 6.06
    yy = 1.8 + (i // 2) * 2.2
    rect(s, xx, yy, 5.78, 1.95, fill=CLARO, line=RGBColor(0xD9, 0xE3, 0xDE))
    rect(s, xx, yy, 0.09, 1.95, fill=VERDE2 if i % 2 == 0 else OURO)
    txt(s, xx + 0.3, yy + 0.18, 5.2, 0.35, f"{t}  ·  {tag}", size=17, bold=True, color=VERDE)
    txt(s, xx + 0.3, yy + 0.75, 5.25, 1.0, d, size=13.5, color=CINZA2, spacing=1.2)
txt(s, 0.75, 6.35, 11.8, 0.4,
    "Cores com significado: verde/dourado (identidade esportiva) e vermelho apenas para indicadores negativos.",
    size=13, italic=True, color=VERDE2)
footer(s, 8)
notes(s, "Justificar cada escolha de gráfico: comparação, tendência, proporção e contraste. "
         "Explicar o uso das cores.")

# ---------------------------------------------------------------- 9 DIAGNÓSTICO
s = add_slide()
header(s, "Seção 6 · Diagnóstico e prescrição", "O caso Fortaleza 2024")
pic(s, "gap_fortaleza.png", 0.75, 1.7, w=6.2)
b = ("• Anomalia: 82,5% de aproveitamento em casa contra 36,8% fora — gap de 45,6 p.p.\n"
     "• Em casa: invicto e apenas 8 gols sofridos. Fora: 31 gols sofridos em 19 jogos.\n"
     "• Impacto: terminou com 68 pontos, 11 atrás do campeão Botafogo (79).\n"
     "• Prescrição: esquema mais defensivo fora, logística de viagem e campanha comercial nos jogos em casa.")
txt(s, 7.15, 1.75, 5.45, 3.6, b, size=14, color=CINZA2, spacing=1.35, space_after=7)
rect(s, 7.15, 5.35, 5.4, 0.95, fill=OURO)
txt(s, 7.35, 5.45, 5.0, 0.75,
    "Achado extra: a média de gols caiu de 3,13 (2005) para 2,44 (2024).",
    size=13.5, bold=True, color=CINZA, anchor=MSO_ANCHOR.MIDDLE)
footer(s, 9)
notes(s, "Contar o caso: Fortaleza forte em casa e frágil fora. Explicar o impacto nos pontos e a "
         "prescrição prática. Fechar com a queda da média de gols do campeonato.")

# ---------------------------------------------------------------- 10 CONCLUSÃO
s = add_slide()
s.shapes.add_picture(os.path.join(A, "cover_bg.png"), 0, 0,
                     width=prs.slide_width, height=prs.slide_height)
txt(s, 0.95, 0.8, 9.0, 0.35, "VALOR E CONCLUSÃO", size=12, bold=True, color=OURO)
cols = [
    ("De planilha a decisão", "Respostas em segundos, com filtros combinados e números auditáveis."),
    ("Quem usa", "Comissão técnica, patrocinadores e gestão do campeonato."),
    ("Aprendizados", "Modelagem, DAX, storytelling com dados e rigor no tratamento."),
]
for i, (t, d) in enumerate(cols):
    xx = 0.95 + i * 3.95
    rect(s, xx, 1.55, 3.55, 1.85, fill=RGBColor(0x0A, 0x33, 0x27), line=RGBColor(0x1F, 0x5C, 0x4A))
    txt(s, xx + 0.22, 1.72, 3.1, 0.4, t, size=15.5, bold=True, color=OURO)
    txt(s, xx + 0.22, 2.18, 3.15, 1.0, d, size=13, color=RGBColor(0xD8, 0xE8, 0xE1), spacing=1.2)
rect(s, 0.95, 3.75, 11.6, 0.06, fill=OURO)
txt(s, 0.95, 4.0, 11.6, 1.2,
    "Obrigado, Professor Alan Carlos!", size=40, bold=True, color=BRANCO)
txt(s, 0.95, 4.95, 11.0, 0.6,
    "Pelos ensinamentos que transformaram dados em decisão — e por abrir a mente da turma para uma nova ideia.",
    size=15.5, italic=True, color=RGBColor(0xD8, 0xE8, 0xE1))
txt(s, 0.95, 6.15, 8.0, 0.6, "Perguntas?", size=24, bold=True, color=OURO)
footer(s, 10)
notes(s, "Fechar com valor prático, público-alvo e aprendizados. Agradecer ao professor Alan Carlos "
         "e abrir para perguntas. Manter o .pbix aberto para a banca.")

out = os.path.join(BASE, "SLIDES_Brasileirao.pptx")
prs.save(out)
print("ok:", out, "slides:", len(prs.slides.__iter__.__self__._sldIdLst))
