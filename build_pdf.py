# -*- coding: utf-8 -*-
"""Converte RELATORIO_TECNICO.md em HTML estilizado e depois em PDF (via Edge headless)."""
import io, os, re, subprocess, shutil
import markdown

BASE = r"C:\Users\Gestor Estoque\BI_Brasileirao"
MD = os.path.join(BASE, "RELATORIO_TECNICO.md")
HTML = os.path.join(BASE, "RELATORIO_TECNICO.html")
PDF = os.path.join(BASE, "RELATORIO_TECNICO.pdf")

texto = io.open(MD, encoding="utf-8").read()
# remove o titulo H1 original (vira capa)
texto = re.sub(r"^#\s.*\n", "", texto, count=1)
body = markdown.markdown(texto, extensions=["tables", "fenced_code", "sane_lists"])

CSS = """
@page { size: A4; margin: 18mm 16mm 16mm 16mm; }
* { box-sizing: border-box; }
body { font-family: 'Segoe UI', Calibri, Arial, sans-serif; color:#1F2937;
       font-size:10.5pt; line-height:1.55; margin:0; }
.capa { border-bottom:3px solid #E8B04B; padding-bottom:18px; margin-bottom:22px; }
.kicker { color:#12805C; font-size:9pt; font-weight:700; letter-spacing:.12em; text-transform:uppercase; }
h1 { color:#0B3D2E; font-size:22pt; margin:8px 0 4px; line-height:1.15; }
.capa .sub { color:#5A6069; font-size:11pt; margin:0 0 14px; }
.meta { font-size:9.5pt; color:#374151; }
.meta b { color:#0B3D2E; }
h2 { color:#0B3D2E; font-size:14pt; margin:26px 0 8px; padding:6px 10px;
     background:#F4F7F5; border-left:4px solid #12805C; page-break-after:avoid; }
h3 { color:#12805C; font-size:11.5pt; margin:16px 0 6px; page-break-after:avoid; }
p { margin:6px 0; text-align:justify; }
ul, ol { margin:6px 0 8px 0; padding-left:20px; }
li { margin:3px 0; }
strong { color:#0B3D2E; }
table { width:100%; border-collapse:collapse; margin:10px 0 14px; font-size:9pt; page-break-inside:avoid; }
th { background:#0B3D2E; color:#fff; text-align:left; padding:6px 7px; font-weight:600; }
td { border-bottom:1px solid #E2E8E5; padding:5px 7px; vertical-align:top; }
tr:nth-child(even) td { background:#F7FAF8; }
blockquote { margin:12px 0; padding:10px 14px; background:#F4F7F5;
             border-left:4px solid #E8B04B; color:#374151; font-style:italic; }
code { background:#EEF2F0; padding:1px 4px; border-radius:3px; font-family:Consolas,monospace; font-size:9pt; }
hr { border:none; border-top:1px solid #E2E8E5; margin:18px 0; }
.rodape { margin-top:26px; padding-top:10px; border-top:1px solid #E2E8E5;
          color:#9AA1AA; font-size:8.5pt; text-align:center; }
"""

capa = """
<div class="capa">
  <div class="kicker">Trabalho final &middot; Business Intelligence</div>
  <h1>Desempenho dos Times<br>Brasileir&atilde;o S&eacute;rie A</h1>
  <p class="sub">Relat&oacute;rio t&eacute;cnico &middot; Painel de BI interativo (2003&ndash;2024) &middot; dados p&uacute;blicos</p>
  <div class="meta">
    <b>Disciplina:</b> Business Intelligence &nbsp;&middot;&nbsp;
    <b>Professor:</b> Alan Carlos<br>
    <b>Equipe:</b> ______________________________________________ &nbsp;&middot;&nbsp;
    <b>Data:</b> ____ / ____ / 2026
  </div>
</div>
"""

html = f"""<!DOCTYPE html>
<html lang="pt-BR"><head><meta charset="utf-8">
<title>Relat&oacute;rio T&eacute;cnico &mdash; Brasileir&atilde;o S&eacute;rie A</title>
<style>{CSS}</style></head>
<body>
{capa}
{body}
<div class="rodape">Desempenho dos Times &mdash; Brasileir&atilde;o S&eacute;rie A &middot; Painel de BI (2003&ndash;2024) &middot; Prof. Alan Carlos</div>
</body></html>"""

io.open(HTML, "w", encoding="utf-8").write(html)

edge = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
if not os.path.exists(edge):
    edge = shutil.which("msedge")
url = "file:///" + HTML.replace("\\", "/").replace(" ", "%20")
cmd = [edge, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
       f"--print-to-pdf={PDF}", url]
subprocess.run(cmd, check=True, timeout=180)
print("pdf:", PDF, os.path.getsize(PDF) if os.path.exists(PDF) else "FALHOU")
