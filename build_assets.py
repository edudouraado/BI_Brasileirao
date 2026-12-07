# -*- coding: utf-8 -*-
"""Gera assets (imagens) e a apresentacao SLIDES_Brasileirao.pptx."""
import os
from PIL import Image, ImageDraw, ImageFont
import pandas as pd

BASE = r"C:\Users\Gestor Estoque\BI_Brasileirao"
TMP = r"C:\Users\GESTOR~1\AppData\Local\Temp\opencode"
ASSETS = os.path.join(BASE, "assets")
os.makedirs(ASSETS, exist_ok=True)

VERDE = (11, 61, 46)
VERDE2 = (18, 128, 92)
OURO = (232, 176, 75)
CINZA = (31, 41, 55)
CLARO = (244, 247, 245)
BRANCO = (255, 255, 255)


def font(size, bold=False):
    for name in (("segoeuib.ttf" if bold else "segoeui.ttf"), "arialbd.ttf" if bold else "arial.ttf"):
        for root in (r"C:\Windows\Fonts",):
            p = os.path.join(root, name)
            if os.path.exists(p):
                return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def grad_bg(w, h):
    img = Image.new("RGB", (w, h))
    d = ImageDraw.Draw(img)
    for y in range(h):
        t = y / (h - 1)
        c = tuple(int(VERDE[i] + (VERDE2[i] - VERDE[i]) * t) for i in range(3))
        d.line([(0, y), (w, y)], fill=c)
    overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    od.ellipse([w * 0.62, -h * 0.35, w * 1.25, h * 0.72], fill=(255, 255, 255, 16))
    od.ellipse([-w * 0.25, h * 0.55, w * 0.55, h * 1.6], fill=(232, 176, 75, 22))
    return Image.alpha_composite(img.convert("RGBA"), overlay).convert("RGB")


# 1) fundo da capa
grad_bg(1920, 1080).save(os.path.join(ASSETS, "cover_bg.png"))

# 2) crop do dashboard real (captura full_dash.png)
src = os.path.join(TMP, "full_dash.png")
if os.path.exists(src):
    im = Image.open(src)
    im.crop((278, 232, 1438, 928)).save(os.path.join(ASSETS, "dash_canvas.png"))
    im.crop((286, 246, 1352, 360)).save(os.path.join(ASSETS, "dash_kpis.png"))

# 3) tabela de metadados (print da base bruta)
df = pd.read_csv(os.path.join(BASE, "dados", "bruto.csv"), nrows=7, dtype=str)
cols = list(df.columns)
show = ["ID", "data", "mandante", "visitante", "mandante_Placar",
        "visitante_Placar", "arena", "mandante_Estado", "visitante_Estado"]
show = [c for c in show if c in cols]
df = df[show].fillna("")
W, RH, HH = 1760, 46, 54
H = HH + RH * len(df) + 10
img = Image.new("RGB", (W, H), BRANCO)
d = ImageDraw.Draw(img)
d.rectangle([0, 0, W, HH], fill=VERDE)
d.text((6, 6), " ", font=font(4))
cw = W // len(show)
for i, c in enumerate(show):
    d.text((i * cw + 10, 14), c, font=font(19, True), fill=BRANCO)
for r, (_, row) in enumerate(df.iterrows()):
    y = HH + r * RH
    if r % 2 == 1:
        d.rectangle([0, y, W, y + RH], fill=(244, 247, 245))
    for i, c in enumerate(show):
        v = str(row[c])[:26]
        d.text((i * cw + 10, y + 12), v, font=font(18), fill=CINZA)
d.line([0, HH, W, HH], fill=OURO, width=2)
img.save(os.path.join(ASSETS, "metadados.png"))

# 4) "Etapas Aplicadas" do Power Query (lista real de etapas do script M)
etapas = [
    ("Fonte", "Csv.Document(File.Contents(bruto.csv), latin-1)"),
    ("Cabecalho", "Table.PromoteHeaders"),
    ("SemDuplicatas", "Table.Distinct  (0 duplicatas)"),
    ("Tipos", "ID/placares Int64, data = Data"),
    ("SemNulos", "descarta linhas-chave nulas"),
    ("Padroniza", "Text.Trim + arena vazia -> Não informado"),
    ("AddTemporada", "Date.Year([data])"),
    ("AddTotalGols", "gols mandante + visitante"),
    ("CasaMando", "visão casa (Mando = Casa)"),
    ("ForaMando", "visão fora (Mando = Fora)"),
    ("Empilhado", "Table.Combine -> 2 linhas/partida"),
    ("AddResultado", "Vitória / Empate / Derrota"),
    ("AddPontos", "3 / 1 / 0 pontos"),
    ("Ordenado", "sort Data, ID"),
    ("Final", "seleciona 14 colunas do modelo"),
]
CW, CH = 1500, 82
CH_ROWS = 9
top = etapas[:CH_ROWS]
img = Image.new("RGB", (CW, 40 + CH * len(top)), (250, 250, 250))
d = ImageDraw.Draw(img)
d.rectangle([0, 0, CW, 40], fill=(237, 237, 237))
d.text((14, 8), "ETAPAS APLICADAS  (Consulta: fato_time)", font=font(19, True), fill=CINZA)
for i, (n, desc) in enumerate(top):
    y = 40 + i * CH
    if i == len(top) - 1:
        fill = (226, 240, 234)
    elif i % 2 == 0:
        fill = (250, 250, 250)
    else:
        fill = (242, 242, 242)
    d.rectangle([0, y, CW, y + CH], fill=fill)
    d.text((14, y + 12), "•", font=font(20), fill=VERDE2)
    d.text((44, y + 8), n, font=font(21, True), fill=VERDE)
    d.text((44, y + 40), desc, font=font(17), fill=(90, 96, 105))
    d.line([0, y, CW, y], fill=(220, 220, 220))
img.save(os.path.join(ASSETS, "etapas.png"))

# 5) gráfico casa x fora Fortaleza 2024
f = pd.read_csv(os.path.join(BASE, "dados", "fato_time.csv"))
f = f[(f.Time == "Fortaleza") & (f.Temporada == 2024)]
g = f.groupby("Mando").agg(j=("ID", "count"), p=("Pontos", "sum"))
pct = {k: round(100 * g.loc[k, "p"] / (3 * g.loc[k, "j"]), 1) for k in ("Casa", "Fora")}
W, H = 1200, 640
img = Image.new("RGB", (W, H), BRANCO)
d = ImageDraw.Draw(img)
d.text((40, 26), "Fortaleza 2024 — aproveitamento por mando", font=font(30, True), fill=VERDE)
base_y, top_y = H - 110, 120
scale = (base_y - top_y) / 100.0
for i, k in enumerate(("Casa", "Fora")):
    v = pct[k]
    x0 = 220 + i * 380
    x1 = x0 + 220
    ytop = base_y - v * scale
    d.rectangle([x0, ytop, x1, base_y], fill=VERDE2 if k == "Casa" else OURO)
    vtxt = f"{v:.1f}%".replace(".", ",")
    d.text((x0 + (220 - len(vtxt) * 11) // 2, ytop - 44), vtxt,
           font=font(34, True), fill=CINZA)
    d.text((x0 + 82, base_y + 16), k, font=font(26, True), fill=CINZA)
    d.text((x0 + 26, base_y + 52), f"{g.loc[k,'j']} jogos · {g.loc[k,'p']} pts",
           font=font(17), fill=(107, 114, 128))
d.line([120, base_y, W - 80, base_y], fill=(200, 200, 200), width=2)
img.save(os.path.join(ASSETS, "gap_fortaleza.png"))

print("assets ok:", sorted(os.listdir(ASSETS)))
