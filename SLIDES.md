 # ROTEIRO DE SLIDES — Apresentação (PowerPoint / Canva)

> Duração sugerida: 8–12 minutos. Abra o painel ao vivo após o slide 6.
> Paleta: verde `#0B3D2E`, verde claro `#12805C`, dourado `#E8B04B`, cinza `#1F2937`.
> Fonte: Segoe UI ou Calibri. Títulos 32–40 pt, texto 20–24 pt. Uma ideia por slide.

---

## Slide 1 — Capa
- Título: **Desempenho dos Times — Brasileirão Série A**
- Subtítulo: Painel de BI Interativo (2003–2024)
- Curso · Disciplina · Professor **Alan Carlos** · Equipe
- Frase de Einstein: *"A mente que se abre a uma nova ideia jamais voltará ao seu tamanho original."*

## Slide 2 — Equipe
- Nomes e papéis: quem fez Power Query · quem fez DAX/modelo · quem fez design · quem fez análise · quem apresenta
- 1 foto ou avatar por integrante (opcional)

## Slide 3 — O Problema
- Dados de 8.785 partidas dispersos e sem visão consolidada
- Perguntas de negócio: quem rende mais? casa ou fora? mais gols ou mais empates?
- Objetivo: transformar dados em decisão (dados → informação → decisão → ação)

## Slide 4 — Fonte e Metadados
- Fonte pública (GitHub), dataset de partidas do Brasileirão
- Tabela bruta: 16 colunas (data, times, placares, arena, UF…)
- Modelo estrela: `fato_time` + `dim_times` + `dim_calendario`
- Print da tabela de metadados

## Slide 5 — Pré-processamento (Power Query)
- Limpeza: 0 duplicatas, padronização de nomes, arenas vazias → "Não informado"
- Transformação: data → tipo Data, TotalGols, Resultado, Pontos
- Redução: somente Série A, recorte 2003–2024
- Print das etapas do Power Query (mostre a "Etapas Aplicadas")

## Slide 6 — O Dashboard (print do painel)
- KPIs: partidas, gols, média, aproveitamento, % vitórias
- 5 visuais: barras, linha, donut, gap casa×fora, KPIs
- **A partir daqui, abra o Power BI ao vivo**

## Slide 7 — Interatividade (demonstração ao vivo)
- Aplique Temporada 2024 → depois clique em **Fortaleza** nas barras
- Mostre que linha, donut e gap casa×fora mudam juntos
- Frase-chave: "os gráficos conversam entre si; não é um painel estático"

## Slide 8 — Justificativa Visual
- Barra = comparação · Linha = tendência · Donut = proporção
- Agrupado = diferença casa×fora · KPI = leitura executiva
- Cores com significado (vermelho = negativo)

## Slide 9 — Diagnóstico e Plano de Ação
- **Anomalia:** Fortaleza 2024 — 82,5% em casa vs 36,8% fora (gap de 45,6 p.p.), invicto em casa, 31 gols sofridos fora
- **Por que importa:** ficou 11 pontos atrás do campeão Botafogo (79)
- **Prescrição:** esquema mais defensivo fora, logística de viagem, campanha comercial nos jogos em casa
- Achado extra: média de gols caiu de 3,13 (2005) para ~2,44 (2024)

## Slide 10 — Valor e Conclusão
- De planilhas para decisão em segundos
- Quem usa: comissão técnica, patrocinadores, gestão do campeonato
- Aprendizados da disciplina e agradecimento ao professor **Alan Carlos**
- Encerramento + perguntas

---

### Dicas de apresentação
- Não leia os slides: use-os como apoio e fale olhando para a banca.
- Na demo ao vivo, **narre cada filtro**: "agora filtrando 2024… agora clicando no Fortaleza…".
- Tenha o arquivo `.pbix` aberto e testado *antes* de entrar na sala (sem depender de internet).
- Leve um backup em PDF dos slides e um print do painel caso o Power BI falhe.
