<div align="center">

# BI Brasileirão — Desempenho dos Times da Série A (2003–2024)

**Dashboard de Business Intelligence** que consolida 8.785 partidas do Campeonato Brasileiro Série A em um painel interativo de análise de desempenho, mando de campo e tendências do campeonato.

<img src="https://img.shields.io/badge/Power_BI-F2C811?style=for-the-badge&logo=powerbi&logoColor=black" alt="Power BI" />
<img src="https://img.shields.io/badge/Power_Query-217346?style=for-the-badge&logo=powerbi&logoColor=white" alt="Power Query" />
<img src="https://img.shields.io/badge/DAX-0B3D2E?style=for-the-badge&logo=powerbi&logoColor=white" alt="DAX" />
<img src="https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python" />
<img src="https://img.shields.io/badge/Pandas-150458?style=for-the-badge&logo=pandas&logoColor=white" alt="Pandas" />

</div>

---

## Visão geral

A base reúne milhares de partidas da Série A de 2003 a 2024, mas os dados ficam dispersos e sem uma visão consolidada. Este projeto transforma essa base em um **modelo estrela** e em um **painel interativo** capaz de responder rapidamente perguntas como:

- Qual clube tem o melhor aproveitamento e em qual contexto (casa ou fora)?
- O campeonato está ficando mais ofensivo ou mais defensivo ao longo dos anos?
- Quais clubes dependem demais do fator casa e sofrem como visitantes?
- Como evoluem os gols e os empates ao longo das temporadas?

<div align="center">
  <img src="assets/dash_canvas.png" alt="Prévia do dashboard" width="90%" />
</div>

---

## Indicadores e visuais

**KPIs:** partidas disputadas, total de gols, média de gols por partida, aproveitamento (%) e % de vitórias.

1. **Barras horizontais** — aproveitamento por time (Top 12).
2. **Linha** — média de gols por temporada.
3. **Donut** — distribuição de vitórias, empates e derrotas.
4. **Barras agrupadas** — aproveitamento Casa × Fora por time (Top 8), evidenciando o gap de mando.

O painel possui **quatro filtros combináveis** (Temporada, Time, Estado e Mando) e os gráficos se filtram entre si.

---

## Modelo de dados

Modelo estrela construído no Power BI:

- **`fato_time`** (grão clube × partida): `ID`, `Data`, `Rodada`, `Temporada`, `Time`, `Adversario`, `Mando`, `GolsPro`, `GolsContra`, `TotalGols`, `ResultadoEquipe`, `Pontos`, `Arena`, `Estado`.
- **`dim_times`**: `Time`, `Estado` (45 clubes).
- **`dim_calendario`**: `Date`, `Ano`, `Mes`, `NomeMes`, `AnoMes`, `Trimestre`, `DiaSemana`.

Cada partida gera **duas linhas** na tabela fato (uma por clube), permitindo filtrar qualquer clube como protagonista da análise sem relacionamentos duplicados.

---

## Principais insights

- **Fortaleza (2024):** 82,5% de aproveitamento em casa contra 36,8% fora — um gap de **45,6 p.p.**, mesmo tendo sido invicto como mandante (14V, 5E, 0D) e sofrido 31 gols fora contra apenas 8 em casa.
- **Queda ofensiva:** a média de gols por partida caiu de **3,13 (2005)** para cerca de **2,44 (2024)**.
- **Mais equilíbrio:** a taxa de empates subiu de **22,1% (2005)** para **29,1% (2020/2021)**.

---

## Tecnologias

- **Power BI Desktop** — modelagem, relatório e interatividade
- **Power Query (M)** — extração e transformação dos dados
- **DAX** — tabela calendário e medidas (KPIs, aproveitamento, ranking, Casa × Fora)
- **Python (Pandas)** — geração e tratamento do modelo estrela
- **HTML** — prévia interativa do painel no navegador

---

## Estrutura do repositório

```
BI_Brasileirao/
├── assets/                       # Imagens do dashboard e dos slides
├── dados/                        # Base bruta e modelo tratado (CSV)
│   ├── bruto.csv
│   ├── fato_jogos.csv
│   ├── fato_time.csv
│   ├── dim_times.csv
│   └── dim_calendario.csv
├── PBIP/                         # Projeto Power BI (.pbip)
├── build_dados.py                # Gera o modelo estrela
├── build_pbip.py                 # Gera o projeto PBIP
├── build_html.py                 # Gera a prévia em HTML
├── build_slides.py               # Gera os slides
├── build_pdf.py                  # Gera os PDFs
├── build_assets.py               # Gera as imagens
├── dashboard_preview.html        # Prévia interativa do painel
├── DAX_Medidas.txt               # Tabela calendário e medidas DAX
├── PowerQuery_fato_time.txt      # Script M da tabela fato
├── PowerQuery_dim_times.txt      # Script M da dimensão de times
├── RELATORIO_TECNICO.md / .pdf   # Relatório técnico completo
├── SLIDES_Brasileirao.pptx / .pdf
├── SLIDES.md                     # Roteiro de apresentação
└── README_COMO_MONTAR.md         # Passo a passo de como o BI foi montado
```

---

## Como visualizar

**Prévia rápida (sem instalar nada):**

Abra o arquivo `dashboard_preview.html` no navegador.

**No Power BI Desktop:**

1. Abra `PBIP/BI_Brasileirao.pbip`.
2. Se solicitado, clique em **Atualizar** para carregar os dados dos CSVs.
3. Os scripts de Power Query usam um caminho local; ajuste o parâmetro `Caminho` para a pasta `dados/` deste repositório, se necessário.

**Recriar os dados (opcional):**

```bash
pip install pandas
python build_dados.py
```

> Os scripts usam um caminho base local (`BASE`) no topo do arquivo. Ajuste-o para o caminho onde o projeto está na sua máquina.

---

## Documentação

- [Relatório técnico (Markdown)](RELATORIO_TECNICO.md) · [PDF](RELATORIO_TECNICO.pdf)
- [Slides da apresentação](SLIDES_Brasileirao.pdf) · [roteiro](SLIDES.md)
- [Passo a passo de montagem do BI](README_COMO_MONTAR.md)
- [Prévia interativa do painel](dashboard_preview.html)

---

## Fonte dos dados

Base pública de partidas do Campeonato Brasileiro Série A (dataset `campeonato-brasileiro-full.csv`), com 8.785 partidas de 2003 a 2024.

---

## Autor

**Eduardo Dourado** — [LinkedIn](https://linkedin.com/in/eduardodouradosdo) · [GitHub](https://github.com/edudouraado) · [Portfólio](https://eduardo-portfolio-alpha.vercel.app)
