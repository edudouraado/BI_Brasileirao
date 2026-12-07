# COMO MONTAR O BI NO POWER BI — Passo a passo

Esta pasta já tem **tudo pronto**: dados tratados, scripts de Power Query, medidas DAX, relatório e slides. Siga os passos abaixo para construir o `.pbix` em ~20 minutos.

---

## PRONTO — o BI já está montado (`.pbip`)

O arquivo do Power BI já foi gerado e testado:

```
PBIP\BI_Brasileirao.pbix   ← versão final, com dados embutidos (abre pronto)
PBIP\BI_Brasileirao.pbip   ← projeto editável
```

1. Dê **duplo clique** em `PBIP\BI_Brasileirao.pbix` — o painel abre já com os números.
2. Se abrir o `.pbip`, clique em **Atualizar** uma única vez para carregar os dados dos CSVs.
3. O painel tem 5 cards, 4 gráficos e 4 segmentações (Time, Estado, Mando, Temporada).

> Para editar a estrutura, use o `.pbip` e depois
> **Arquivo → Salvar como → Procurar este dispositivo**, com **Tipo** em
> **"Arquivo do Power BI (*.pbix)"**.

Os passos abaixo ficam como referência de **como o BI foi construído** (útil para explicar na apresentação).

---

## 0. Conteúdo da pasta

| Arquivo | Para que serve |
|---|---|
| `dados\bruto.csv` | Base original (8.785 partidas, 2003–2024) |
| `dados\fato_jogos.csv` | Tabela fato por partida (alternativa pronta) |
| `dados\dim_times.csv` | Dimensão de times (45 clubes) |
| `dados\dim_calendario.csv` | Dimensão calendário pronta |
| `PowerQuery_fato_time.txt` | Script M que cria a tabela fato **a partir do CSV bruto** |
| `PowerQuery_dim_times.txt` | Script M da dimensão times |
| `DAX_Medidas.txt` | Tabela calendário + todas as medidas |
| `RELATORIO_TECNICO.md` / `.pdf` | Relatório completo (PDF pronto para entregar) |
| `SLIDES_Brasileirao.pptx` / `.pdf` | Apresentação de 10 slides pronta |
| `SLIDES.md` | Roteiro/notas de fala dos slides |
| `assets\` | Imagens usadas nos slides (dashboard real, metadados, etapas do Power Query) |
| `dashboard_preview.html` | Prévia interativa do painel (abrir no navegador) |
| `build_dados.py` / `build_html.py` | Scripts usados para gerar tudo |

> **Atalho:** abra `dashboard_preview.html` no navegador para ver o painel funcionando antes de montar no Power BI.

---

## 1. Importar os dados (com Power Query — recomendado para a nota)

1. Power BI Desktop → **Página Inicial → Obter Dados → Consulta em Branco**.
2. **Página Inicial → Editor Avançado**, apague o conteúdo e cole o script de `PowerQuery_fato_time.txt`.
3. Confirme o caminho do CSV na primeira linha (`Caminho = "C:\Users\Gestor Estoque\BI_Brasileirao\dados\bruto.csv"`). Clique em **Concluído**.
4. Renomeie a consulta para **`fato_time`**.
5. Crie outra **Consulta em Branco** → Editor Avançado → cole `PowerQuery_dim_times.txt` → renomeie para **`dim_times`**.
6. **Fechar e Aplicar**.

> Alternativa mais rápida: **Obter Dados → Texto/CSV** e importe `fato_jogos.csv`, `dim_times.csv` e `dim_calendario.csv`. (O relatório já descreve o pré-processamento realizado.)

## 2. Criar a tabela calendário e as medidas

1. **Modelagem → Nova Tabela** → cole o bloco `dim_calendario` do arquivo `DAX_Medidas.txt`.
2. **Modelagem → Nova Medida** e cole cada medida do mesmo arquivo (uma por vez).

## 3. Relacionamentos (Modelagem → Gerenciar relações)

| De | Para | Cardinalidade |
|---|---|---|
| `dim_times[Time]` | `fato_time[Time]` | 1 para muitos |
| `dim_calendario[Date]` | `fato_time[Data]` | 1 para muitos |

Marque `dim_times[Time]` e `dim_calendario[Date]` como **Classificar por** / tabela de datas quando solicitado.

## 4. Layout do painel (arraste os campos)

**Topo — título** (Caixa de texto): "Desempenho dos Times — Brasileirão Série A".

**Barra de filtros (esquerda ou topo):** 4 segmentações:
- `dim_calendario[Ano]` (ou `fato_time[Temporada]`) → lista suspensa
- `dim_times[Time]` → lista suspensa
- `dim_times[Estado]` → lista suspensa
- `fato_time[Mando]` → botões (Casa/Fora)

**Linha de KPIs (5 cartões):** `Total Partidas`, `Total Gols`, `Média Gols por Partida`, `Aproveitamento %`, `% Vitórias`.

**Grade 2×2:**
1. **Barras horizontais** — Eixo: `dim_times[Time]` · Valor: `Aproveitamento %` · filtro Top N = 12.
2. **Linha** — Eixo: `dim_calendario[Ano]` · Valor: `Média Gols por Partida`.
3. **Donut** — Legenda: `fato_time[ResultadoEquipe]` · Valor: contagem de `fato_time[ID]`.
4. **Barras** — Eixo: `dim_times[Time]` · Valores: `Aproveitamento Casa %` e `Aproveitamento Fora %` · Top N = 8 (por `Gap Casa-Fora (p.p.)`).

**Rodapé (opcional) — tabela:** `fato_time[Data]`, `dim_times[Time]`, `fato_time[Adversario]`, `GolsPro`, `GolsContra`, `TotalGols` — ordenar por `TotalGols` desc, Top N = 8.

## 5. Interatividade obrigatória (vale 0,5)

1. Clique no gráfico de barras → **Formatar visual → Editar interações**.
2. Garanta que os demais visuais estejam em **Filtrar** (não "Nenhum").
3. Teste: selecione **2024** no filtro e clique em **Fortaleza** → linha, donut e gap casa×fora devem reagir.
4. Nas segmentações, ative **Seleção múltipla** (Ctrl) para combinar filtros.

## 6. Design e cores (vale 0,25)

- Fundo da página: `#F4F7F5`
- Título/cabeçalho: `#0B3D2E`
- Barras principais: `#12805C`
- Destaque/empate: `#E8B04B`
- Negativo/derrota: `#C0392B`
- Fonte: **Segoe UI**, títulos 16–18, rótulos ≥ 10.
- Alinhar os cartões, manter margens iguais e evitar excesso de cores.

## 7. Salvar e apresentar

1. **Arquivo → Salvar como** → `BI_Brasileirao.pbix`.
2. Teste a demo: filtro 2024 → clique em Fortaleza → narre o diagnóstico.
3. Opcional: **Publicar** no Power BI Service e gerar link.

---

## Checklist de avaliação

- [ ] Múltiplos filtros combinados (Temporada, Time, Estado, Mando)
- [ ] Gráficos se filtram entre si (Editar interações)
- [ ] KPIs + 4 tipos de gráfico com justificativa
- [ ] Cores harmônicas e fontes legíveis
- [ ] Relatório com as 6 seções + frase de Einstein + elogio ao professor Alan Carlos
- [ ] Diagnóstico com anomalia real (Fortaleza 2024) e plano de ação
- [ ] Slides profissionais e backup em PDF
