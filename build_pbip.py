# -*- coding: utf-8 -*-
"""Monta o projeto PBIP (semantic model TMDL + relatorio PBIR) do BI do Brasileirao.
Versao 2: tema visual proprio (verde/dourado), layout com cabecalho, cards e graficos estilizados.
"""
import pandas as pd, os, json, subprocess, uuid, shutil

BASE = r"C:\Users\Gestor Estoque\BI_Brasileirao"
DADOS = os.path.join(BASE, "dados")
PROJ = os.path.join(BASE, "PBIP")
NAME = "BI_Brasileirao"

VERDE = "#0B3D2E"
VERDE2 = "#12805C"
OURO = "#E8B04B"
VERMELHO = "#B8443C"
CINZA = "#1F2937"
CINZA2 = "#5A6069"
LINHA = "#E2E8E5"
FUNDO = "#F4F7F5"

# ---------------- 1. Gera fato_time.csv (grao clube x partida) ----------------
fato = pd.read_csv(os.path.join(DADOS, "fato_jogos.csv"), encoding="utf-8-sig")
times = pd.read_csv(os.path.join(DADOS, "dim_times.csv"), encoding="utf-8-sig")
nome = dict(zip(times["IdTime"], times["Time"]))
uf = dict(zip(times["Time"], times["Estado"]))

linhas = []
for _, r in fato.iterrows():
    m, v = nome[int(r["IdMandante"])], nome[int(r["IdVisitante"])]
    gm, gv = int(r["GolsMandante"]), int(r["GolsVisitante"])
    linhas.append([r["IdJogo"], r["Data"], int(r["Rodada"]), int(r["Temporada"]),
                   m, v, "Casa", gm, gv, gm+gv,
                   "Vitória" if gm > gv else ("Empate" if gm == gv else "Derrota"),
                   3 if gm > gv else (1 if gm == gv else 0), r["Arena"], uf[m]])
    linhas.append([r["IdJogo"], r["Data"], int(r["Rodada"]), int(r["Temporada"]),
                   v, m, "Fora", gv, gm, gm+gv,
                   "Vitória" if gv > gm else ("Empate" if gv == gm else "Derrota"),
                   3 if gv > gm else (1 if gv == gm else 0), r["Arena"], uf[v]])

cols = ["ID", "Data", "Rodada", "Temporada", "Time", "Adversario", "Mando",
        "GolsPro", "GolsContra", "TotalGols", "ResultadoEquipe", "Pontos", "Arena", "Estado"]
df_fato = pd.DataFrame(linhas, columns=cols)
df_fato.to_csv(os.path.join(DADOS, "fato_time.csv"), index=False, encoding="utf-8-sig")
print("fato_time.csv:", len(df_fato), "linhas")

# ---------------- 2. Scaffold do projeto ----------------
if os.path.exists(PROJ):
    shutil.rmtree(PROJ, ignore_errors=True)
os.makedirs(PROJ, exist_ok=True)
r = subprocess.run(["powerbi-report-author", "scaffold", PROJ,
                    "--name", NAME, "--model-path", f"../{NAME}.SemanticModel",
                    "--page-name", "Visão Geral", "--offline", "--pretty"],
                   capture_output=True, text=True, shell=True)
out = json.loads(r.stdout)
print("scaffold:", out["data"]["validation"]["result"], "| page:", out["data"]["pageId"])
page_id = out["data"]["pageId"]

REPORT = os.path.join(PROJ, f"{NAME}.Report")
MODEL = os.path.join(PROJ, f"{NAME}.SemanticModel")

# ---------------- 3. Semantic model (TMDL) ----------------
def tmdl_expr(text, tabs=4):
    pref = "\t" * tabs
    return "\n".join(pref + ln if ln.strip() else "" for ln in text.strip("\n").split("\n"))

fato_path = os.path.join(DADOS, "fato_time.csv").replace("\\", "\\\\")
dim_path = os.path.join(DADOS, "dim_times.csv").replace("\\", "\\\\")

m_fato = f'''let
    Fonte = Csv.Document(File.Contents("{fato_path}"),[Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Cabecalho = Table.PromoteHeaders(Fonte, [PromoteAllScalars=true]),
    Tipos = Table.TransformColumnTypes(Cabecalho,{{{{"ID", Int64.Type}}, {{"Data", type date}}, {{"Rodada", Int64.Type}}, {{"Temporada", Int64.Type}}, {{"Time", type text}}, {{"Adversario", type text}}, {{"Mando", type text}}, {{"GolsPro", Int64.Type}}, {{"GolsContra", Int64.Type}}, {{"TotalGols", Int64.Type}}, {{"ResultadoEquipe", type text}}, {{"Pontos", Int64.Type}}, {{"Arena", type text}}, {{"Estado", type text}}}})
in
    Tipos'''

m_dim = f'''let
    Fonte = Csv.Document(File.Contents("{dim_path}"),[Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Cabecalho = Table.PromoteHeaders(Fonte, [PromoteAllScalars=true]),
    Tipos = Table.TransformColumnTypes(Cabecalho,{{{{"IdTime", Int64.Type}}, {{"Time", type text}}, {{"Estado", type text}}}})
in
    Tipos'''

def coluna(nome_col, tipo, fmt=None, source=None, summarize="none", key=False):
    s = f"\tcolumn {nome_col}\n\t\tdataType: {tipo}\n"
    if key:
        s += "\t\tisKey\n"
    if fmt:
        s += f"\t\tformatString: {fmt}\n"
    s += f"\t\tsummarizeBy: {summarize}\n\t\tsourceColumn: {source or nome_col}\n"
    s += "\n\t\tannotation SummarizationSetBy = Automatic\n"
    return s

tabela_fato = "table fato_time\n\n"
tabela_fato += coluna("ID", "int64", "0")
tabela_fato += "\n" + coluna("Data", "dateTime", "dd/mm/yyyy")
tabela_fato += "\n" + coluna("Rodada", "int64", "0")
tabela_fato += "\n" + coluna("Temporada", "int64", "0")
tabela_fato += "\n" + coluna("Time", "string")
tabela_fato += "\n" + coluna("Adversario", "string")
tabela_fato += "\n" + coluna("Mando", "string")
tabela_fato += "\n" + coluna("GolsPro", "int64", "0", summarize="sum")
tabela_fato += "\n" + coluna("GolsContra", "int64", "0", summarize="sum")
tabela_fato += "\n" + coluna("TotalGols", "int64", "0", summarize="sum")
tabela_fato += "\n" + coluna("ResultadoEquipe", "string")
tabela_fato += "\n" + coluna("PontosObtidos", "int64", "0", source="Pontos", summarize="sum")
tabela_fato += "\n" + coluna("Arena", "string")
tabela_fato += "\n" + coluna("Estado", "string")

medidas = [
    ("Total Partidas", "DISTINCTCOUNT(fato_time[ID])", "#,##0"),
    ("Total Gols", "SUM(fato_time[GolsPro])", "#,##0"),
    ("Média Gols por Partida", "DIVIDE([Total Gols], [Total Partidas], 0)", "0.00"),
    ("Vitórias", 'CALCULATE(COUNTROWS(fato_time), fato_time[ResultadoEquipe] = "Vitória")', "#,##0"),
    ("Empates", 'CALCULATE(COUNTROWS(fato_time), fato_time[ResultadoEquipe] = "Empate")', "#,##0"),
    ("Derrotas", 'CALCULATE(COUNTROWS(fato_time), fato_time[ResultadoEquipe] = "Derrota")', "#,##0"),
    ("% Vitórias", "DIVIDE([Vitórias], COUNTROWS(fato_time), 0)", "0.0%"),
    ("Pontos", "SUM(fato_time[PontosObtidos])", "#,##0"),
    ("Aproveitamento %", "DIVIDE([Pontos], COUNTROWS(fato_time) * 3, 0)", "0.0%"),
    ("Gols Pró", "SUM(fato_time[GolsPro])", "#,##0"),
    ("Gols Contra", "SUM(fato_time[GolsContra])", "#,##0"),
    ("Saldo de Gols", "[Gols Pró] - [Gols Contra]", "+#,##0;-#,##0;0"),
    ("Média Gols Marcados/Jogo", "DIVIDE([Gols Pró], COUNTROWS(fato_time), 0)", "0.00"),
    ("Média Gols Sofridos/Jogo", "DIVIDE([Gols Contra], COUNTROWS(fato_time), 0)", "0.00"),
    ("Aproveitamento Casa %", 'CALCULATE([Aproveitamento %], fato_time[Mando] = "Casa")', "0.0%"),
    ("Aproveitamento Fora %", 'CALCULATE([Aproveitamento %], fato_time[Mando] = "Fora")', "0.0%"),
    ("Gap Casa-Fora (p.p.)", "([Aproveitamento Casa %] - [Aproveitamento Fora %]) * 100", "0.0"),
    ("Qtde Registros", "COUNTROWS(fato_time)", "#,##0"),
]
for nome_m, expr, fmt in medidas:
    tabela_fato += f"\n\tmeasure '{nome_m}' = {expr}\n\t\tformatString: {fmt}\n"

tabela_fato += f"\n\tpartition fato_time = m\n\t\tmode: import\n\t\tsource =\n{tmdl_expr(m_fato)}\n"

tabela_dim = "table dim_times\n\n"
tabela_dim += coluna("IdTime", "int64", "0")
tabela_dim += "\n" + coluna("Time", "string", key=True)
tabela_dim += "\n" + coluna("Estado", "string")
tabela_dim += f"\n\tpartition dim_times = m\n\t\tmode: import\n\t\tsource =\n{tmdl_expr(m_dim)}\n"

rel_id = uuid.uuid4().hex
model_tmdl = f'''model Model
\tculture: pt-BR
\tdefaultPowerBIDataSourceVersion: powerBI_V3
\tsourceQueryCulture: pt-BR

ref table fato_time

ref table dim_times
'''

rel_tmdl = f'''relationship {rel_id}
\tfromColumn: fato_time.Time
\ttoColumn: dim_times.Time
'''

os.makedirs(os.path.join(MODEL, "definition", "tables"), exist_ok=True)
with open(os.path.join(MODEL, "definition", "database.tmdl"), "w", encoding="utf-8") as f:
    f.write("database\n\tcompatibilityLevel: 1550\n")
with open(os.path.join(MODEL, "definition", "model.tmdl"), "w", encoding="utf-8") as f:
    f.write(model_tmdl)
with open(os.path.join(MODEL, "definition", "relationships.tmdl"), "w", encoding="utf-8") as f:
    f.write(rel_tmdl)
with open(os.path.join(MODEL, "definition", "tables", "fato_time.tmdl"), "w", encoding="utf-8") as f:
    f.write(tabela_fato)
with open(os.path.join(MODEL, "definition", "tables", "dim_times.tmdl"), "w", encoding="utf-8") as f:
    f.write(tabela_dim)
with open(os.path.join(MODEL, "definition.pbism"), "w", encoding="utf-8") as f:
    json.dump({"$schema": "https://developer.microsoft.com/json-schemas/fabric/item/semanticModel/definitionProperties/1.0.0/schema.json",
               "version": "4.0", "settings": {}}, f, indent=2)
logical_model = str(uuid.uuid4())
with open(os.path.join(MODEL, ".platform"), "w", encoding="utf-8") as f:
    json.dump({"$schema": "https://developer.microsoft.com/json-schemas/fabric/gitIntegration/platformProperties/2.0.0/schema.json",
               "metadata": {"type": "SemanticModel", "displayName": NAME},
               "config": {"version": "2.0", "logicalId": logical_model}}, f, indent=2)

# ---------------- 4. Tema visual (edita o tema base empacotado) ----------------
tema_path = os.path.join(REPORT, "StaticResources", "SharedResources", "BaseThemes", "Fluent2-CY26SU10.json")
with open(tema_path, encoding="utf-8") as f:
    tema = json.load(f)

tema["dataColors"] = [VERDE, VERDE2, OURO, "#2F9E75", VERMELHO, "#7A8B82", "#8C6D1F", "#4A5D54"]
tema["background"] = FUNDO
tema["foreground"] = CINZA
tema["foregroundNeutralSecondary"] = CINZA2
tema["tableAccent"] = VERDE2
tema["good"] = "#9FD6B8"
tema["bad"] = "#E8A9A3"
tema["neutral"] = "#F2D9A6"
tema["textClasses"] = {
    "callout": {"fontSize": 26, "fontFace": "Segoe UI Semibold", "color": VERDE},
    "title": {"fontSize": 12, "fontFace": "Segoe UI Semibold", "color": VERDE},
    "header": {"fontSize": 12, "fontFace": "Segoe UI Semibold", "color": VERDE},
    "label": {"fontSize": 10, "fontFace": "Segoe UI", "color": CINZA2},
}

branco = {"solid": {"color": "#FFFFFF"}}
tema["visualStyles"] = {
    "*": {"*": {
        "background": [{"transparency": 0, "color": branco}],
        "border": [{"show": True, "radius": 8,
                    "color": {"solid": {"color": LINHA}}}],
        "dropShadow": [{"show": True, "preset": "BottomRight"}],
        "title": [{"show": True, "fontSize": 12, "fontFamily": "Segoe UI Semibold",
                   "fontColor": {"solid": {"color": VERDE}}, "alignment": "left"}],
        "subTitle": [{"show": False}],
    }},
    "page": {"*": {"background": [{"transparency": 0, "color": {"solid": {"color": FUNDO}}}]}},
    "card": {"*": {
        "labels": [{"fontSize": 26, "bold": True, "color": {"solid": {"color": VERDE}}}],
        "categoryLabels": [{"fontSize": 11, "color": {"solid": {"color": CINZA2}}}],
    }},
    "slicer": {"*": {
        "header": [{"fontSize": 11, "bold": True, "fontColor": {"solid": {"color": VERDE}}}],
        "items": [{"fontSize": 10, "fontColor": {"solid": {"color": CINZA}}}],
    }},
    "barChart": {"*": {
        "labels": [{"show": True, "fontSize": 10, "color": {"solid": {"color": CINZA}}}],
        "categoryAxis": [{"fontSize": 10, "labelColor": {"solid": {"color": CINZA2}}}],
        "valueAxis": [{"fontSize": 9, "labelColor": {"solid": {"color": "#8A929B"}},
                       "gridlineColor": {"solid": {"color": "#E8EDEA"}}, "show": True}],
        "legend": [{"show": False}],
    }},
    "lineChart": {"*": {
        "labels": [{"show": False}],
        "categoryAxis": [{"fontSize": 10, "labelColor": {"solid": {"color": CINZA2}}}],
        "valueAxis": [{"fontSize": 9, "labelColor": {"solid": {"color": "#8A929B"}},
                       "gridlineColor": {"solid": {"color": "#E8EDEA"}}, "show": True}],
        "legend": [{"show": False}],
    }},
    "donutChart": {"*": {
        "labels": [{"show": False}],
        "legend": [{"show": True, "position": "Right", "fontSize": 10,
                    "labelColor": {"solid": {"color": CINZA}}}],
    }},
    "clusteredBarChart": {"*": {
        "labels": [{"show": True, "fontSize": 9, "color": {"solid": {"color": CINZA}}}],
        "categoryAxis": [{"fontSize": 10, "labelColor": {"solid": {"color": CINZA2}}}],
        "valueAxis": [{"fontSize": 9, "labelColor": {"solid": {"color": "#8A929B"}},
                       "gridlineColor": {"solid": {"color": "#E8EDEA"}}, "show": True}],
        "legend": [{"show": True, "position": "Bottom", "fontSize": 10,
                    "labelColor": {"solid": {"color": CINZA}}}],
    }},
}
with open(tema_path, "w", encoding="utf-8") as f:
    json.dump(tema, f, indent=2, ensure_ascii=False)
print("tema:", tema_path)

# ---------------- 5. Relatorio (visuals) ----------------
VS = "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/visualContainer/2.7.0/schema.json"

def col_proj(entity, prop):
    return {"field": {"Column": {"Expression": {"SourceRef": {"Entity": entity}}, "Property": prop}},
            "queryRef": f"{entity}.{prop}", "nativeQueryRef": prop}

def meas_proj(entity, prop):
    return {"field": {"Measure": {"Expression": {"SourceRef": {"Entity": entity}}, "Property": prop}},
            "queryRef": f"{entity}.{prop}", "nativeQueryRef": prop}

def lit(v):
    return {"expr": {"Literal": {"Value": v}}}

def titulo(txt):
    return {"title": [{"properties": {"text": lit(f"'{txt}'")}}],
            "subTitle": [{"properties": {"show": lit("false")}}]}

def visual(vtype, nome, x, y, w, h, tab, query_state=None, title=None, sort=None,
           container=None, objects=None):
    v = {"$schema": VS, "name": nome,
         "position": {"x": x, "y": y, "z": 0, "width": w, "height": h, "tabOrder": tab},
         "visual": {"visualType": vtype}}
    if query_state:
        v["visual"]["query"] = {"queryState": query_state}
        if sort:
            v["visual"]["query"]["sortDefinition"] = {"sort": [{"field": sort, "direction": "Descending"}]}
    co = {}
    if title:
        co.update(titulo(title))
    if container:
        co.update(container)
    if co:
        v["visual"]["visualContainerObjects"] = co
    if objects:
        v["visual"]["objects"] = objects
    return v

def color_prop(valor, prop="color"):
    return {prop: {"solid": {"color": lit(f"'{valor}'")}}}

def texto_box(nome, x, y, w, h, runs, align="left", tab=0):
    """runs = [(texto, size_pt, cor, bold)]"""
    paragraph = {"textRuns": []}
    for txt, size, cor, bold in runs:
        st = {"fontSize": f"{size}pt", "fontFamily": "Segoe UI",
              "color": cor}
        if bold:
            st["fontWeight"] = "bold"
        paragraph["textRuns"].append({"value": txt, "textStyle": st})
    paragraph["horizontalTextAlignment"] = align
    return {"$schema": VS, "name": nome,
            "position": {"x": x, "y": y, "z": 0, "width": w, "height": h, "tabOrder": tab},
            "visual": {"visualType": "textbox",
                       "objects": {"general": [{"properties": {"paragraphs": [paragraph]}}]},
                       "visualContainerObjects": {
                           "background": [{"properties": {"show": lit("false")}}],
                           "border": [{"properties": {"show": lit("false")}}],
                           "dropShadow": [{"properties": {"show": lit("false")}}],
                           "title": [{"properties": {"show": lit("false")}}]}}}

def selector_categoria(entity, prop, valor):
    return {"data": [{"scopeId": {"Comparison": {
        "ComparisonKind": 0,
        "Left": {"Column": {"Expression": {"SourceRef": {"Entity": entity}}, "Property": prop}},
        "Right": {"Literal": {"Value": f"'{valor}'"}}}}}]}

visuais = []
tab = 0

# cabecalho
visuais.append(texto_box("txt_titulo", 24, 4, 860, 54,
                         [("Brasileirão Série A  ·  Desempenho dos Times", 24, VERDE, True)], tab=tab))
tab += 1
visuais.append(texto_box("txt_sub", 26, 58, 760, 34,
                         [("Painel interativo  ·  2003–2024  ·  fonte pública de partidas", 10.5, CINZA2, False)], tab=tab))
tab += 1

cards = [
    ("Total Partidas", "Partidas"),
    ("Total Gols", "Total de Gols"),
    ("Média Gols por Partida", "Média Gols/Partida"),
    ("Aproveitamento %", "Aproveitamento"),
    ("% Vitórias", "% Vitórias"),
]
for i, (m, t) in enumerate(cards):
    visuais.append(visual("card", f"card{i}", 204 + i * 208, 98, 196, 78, tab,
                          {"Values": {"projections": [meas_proj("fato_time", m)]}}, t))
    tab += 1

visuais.append(visual("barChart", "bar_aprov", 204, 190, 600, 236, tab,
    {"Category": {"projections": [col_proj("dim_times", "Time")]},
     "Y": {"projections": [meas_proj("fato_time", "Aproveitamento %")]}},
    "Aproveitamento por Time (%)", sort=meas_proj("fato_time", "Aproveitamento %")["field"]))
tab += 1

visuais.append(visual("lineChart", "line_gols", 816, 190, 420, 236, tab,
    {"Category": {"projections": [col_proj("fato_time", "Temporada")]},
     "Y": {"projections": [meas_proj("fato_time", "Média Gols por Partida")]}},
    "Média de Gols por Temporada"))
tab += 1

visuais.append(visual("donutChart", "donut_res", 204, 434, 330, 262, tab,
    {"Category": {"projections": [col_proj("fato_time", "ResultadoEquipe")]},
     "Y": {"projections": [meas_proj("fato_time", "Qtde Registros")]}},
    "Distribuição de Resultados"))
tab += 1

visuais.append(visual("clusteredBarChart", "bar_casa_fora", 546, 434, 690, 262, tab,
    {"Category": {"projections": [col_proj("dim_times", "Time")]},
     "Series": {"projections": [col_proj("fato_time", "Mando")]},
     "Y": {"projections": [meas_proj("fato_time", "Aproveitamento %")]}},
    "Casa × Fora por Time"))
tab += 1

slicers = [
    ("slicer_ano", 98, "Temporada", col_proj("fato_time", "Temporada")),
    ("slicer_time", 238, "Time", col_proj("dim_times", "Time")),
    ("slicer_uf", 374, "Estado", col_proj("dim_times", "Estado")),
    ("slicer_mando", 510, "Mando", col_proj("fato_time", "Mando")),
]
for nome_s, y, t, proj in slicers:
    visuais.append(visual("slicer", nome_s, 20, y, 168, 128, tab,
                          {"Values": {"projections": [proj]}}, t))
    tab += 1

vdir = os.path.join(REPORT, "definition", "pages", page_id, "visuals")
os.makedirs(vdir, exist_ok=True)
for v in visuais:
    d = os.path.join(vdir, v["name"])
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, "visual.json"), "w", encoding="utf-8") as f:
        json.dump(v, f, indent=2, ensure_ascii=False)

print("visuais:", len(visuais))

# ---------------- 6. Pagina e relatorio ----------------
page_path = os.path.join(REPORT, "definition", "pages", page_id, "page.json")
with open(page_path, encoding="utf-8") as f:
    page = json.load(f)
page["displayName"] = "Visão Geral"
page["displayOption"] = "FitToPage"
page["height"] = 720
page["width"] = 1280
page["objects"] = {"background": [{"properties": {
    "color": {"solid": {"color": {"expr": {"Literal": {"Value": f"'{FUNDO}'"}}}}},
    "transparency": {"expr": {"Literal": {"Value": "0D"}}}}}]}
with open(page_path, "w", encoding="utf-8") as f:
    json.dump(page, f, indent=2, ensure_ascii=False)

rp = os.path.join(REPORT, "definition", "report.json")
with open(rp, encoding="utf-8") as f:
    rep = json.load(f)
rep["objects"] = {"outspacePane": [{"properties": {
    "expanded": {"expr": {"Literal": {"Value": "false"}}},
    "visible": {"expr": {"Literal": {"Value": "false"}}}}}]}
with open(rp, "w", encoding="utf-8") as f:
    json.dump(rep, f, indent=2, ensure_ascii=False)

# ---------------- 7. Valida ----------------
val = subprocess.run(["powerbi-report-author", "validate", os.path.join(PROJ, f"{NAME}.pbip"), "--pretty"],
                     capture_output=True, text=True, shell=True)
print(val.stdout[-3500:])
print(val.stderr[-1500:])
