# RELATÓRIO TÉCNICO — PAINEL DE BI INTERATIVO
## Desempenho dos Times do Campeonato Brasileiro Série A (2003–2024)

---

### CAPA

- **Curso:** [preencher]
- **Disciplina:** [preencher]
- **Professor:** Alan Carlos
- **Equipe:** [nome 1] · [nome 2] · [nome 3] · [nome 4] · [nome 5]
- **Data:** [preencher]
- **Frase de Einstein:** *"A mente que se abre a uma nova ideia jamais voltará ao seu tamanho original."*

> **Agradecimento especial:** registramos nosso reconhecimento ao professor **Alan Carlos**, pela condução clara e inspiradora da disciplina, pelo domínio do conteúdo de BI e pela forma acessível com que transformou conceitos complexos de modelagem, pré-processamento e análise descritiva em prática aplicada. As aulas foram decisivas para a qualidade deste trabalho. É um privilégio aprender com um professor tão dedicado, didático e comprometido com o aprendizado dos alunos.

---

### 1. DEFINIÇÃO DO PROBLEMA

O Campeonato Brasileiro Série A reúne 20 clubes ao longo de 38 rodadas, gerando milhares de partidas e uma enorme quantidade de dados dispersos. A **dor de negócio** é a ausência de uma visão consolidada e interativa sobre o desempenho dos clubes: gestores, comissões técnicas, patrocinadores e torcedores não conseguem responder rapidamente perguntas como:

- Qual clube realmente tem o melhor aproveitamento e em qual contexto (casa ou fora)?
- O campeonato está ficando mais ofensivo ou mais defensivo ao longo dos anos?
- Quais clubes dependem demais do fator casa e sofrem como visitantes?
- Em que período da temporada há mais gols ou mais empates?

O dashboard deve apoiar as seguintes **decisões**:

| Gráfico / Indicador | Informação produzida | Decisão apoiada |
|---|---|---|
| KPI de aproveitamento e % vitórias | Desempenho consolidado do recorte | Definir metas de pontuação e avaliar campanha |
| Barras de aproveitamento por time | Ranking comparativo entre clubes | Priorizar investimento/patrocínio em clubes consistentes |
| Linha de média de gols por temporada | Tendência ofensiva do campeonato | Planejar campanhas e expectativa de público |
| Donut de resultados | Proporção de vitórias, empates e derrotas | Dimensionar risco de empate em campanhas de marketing |
| Gap Casa × Fora | Diferença de rendimento por mando | Ajustar esquema tático e preparação para jogos fora |

---

### 2. METADADOS E ESTRUTURA

**Fonte:** base pública de partidas do Campeonato Brasileiro Série A, disponibilizada em repositório aberto no GitHub (dataset `campeonato-brasileiro-full.csv`), com 8.785 partidas de 2003 a 2024.

**Tabela bruta (16 colunas):**

| Coluna | Significado | Tipo |
|---|---|---|
| ID | Identificador único da partida | Inteiro |
| rodata | Número da rodada | Inteiro |
| data | Data da partida (dd/mm/aaaa) | Data |
| hora | Horário de início | Texto |
| mandante | Clube que joga em casa | Texto |
| visitante | Clube visitante | Texto |
| formacao_mandante | Formação tática do mandante | Texto |
| formacao_visitante | Formação tática do visitante | Texto |
| tecnico_mandante | Técnico do mandante | Texto |
| tecnico_visitante | Técnico do visitante | Texto |
| vencedor | Vencedor da partida ("-" em empates) | Texto |
| arena | Estádio da partida | Texto |
| mandante_Placar | Gols do mandante | Inteiro |
| visitante_Placar | Gols do visitante | Inteiro |
| mandante_Estado | UF do clube mandante | Texto |
| visitante_Estado | UF do clube visitante | Texto |

**Modelo estrela construído no Power BI:**

- **`fato_time`** (grão: clube × partida): `ID`, `Data`, `Rodada`, `Temporada`, `Time`, `Adversario`, `Mando` (Casa/Fora), `GolsPro`, `GolsContra`, `TotalGols`, `ResultadoEquipe` (Vitória/Empate/Derrota), `Pontos`, `Arena`, `Estado`.
- **`dim_times`**: `Time`, `Estado` (45 clubes).
- **`dim_calendario`**: `Date`, `Ano`, `Mes`, `NomeMes`, `AnoMes`, `Trimestre`, `DiaSemana`.

Cada partida gera **duas linhas** na tabela fato (uma por clube), o que permite filtrar qualquer clube como protagonista da análise sem relacionamentos duplicados.

---

### 3. PROCESSO DE PRÉ-PROCESSAMENTO

#### 3.1 Limpeza
- **Registros brutos:** 8.785 linhas. **Após limpeza:** 8.785 linhas (nenhuma partida inválida removida).
- **Duplicatas:** 0 registros duplicados (verificado com `Table.Distinct`).
- **Valores nulos:** as colunas `formacao_mandante`, `formacao_visitante` (4.975 nulos) e `tecnico_mandante`, `tecnico_visitante` (4.610 nulos) não são usadas nos visuais principais; nas colunas essenciais (`mandante`, `visitante`, placares e `data`) **não havia nulos**.
- **Padronização de nomes:** remoção de espaços, tratamento de acentos e unificação de grafias (ex.: `Grêmio` → `Gremio`, `São Paulo` → `Sao Paulo`, `Athletico-PR`/`Atletico-PR`).
- **Arenas:** valores vazios substituídos por "Não informado".

#### 3.2 Transformação
- **Datas:** convertidas de `dd/mm/aaaa` (texto) para tipo **Data**; criação de `Temporada` (ano da partida).
- **Placares:** convertidos para inteiro; `TotalGols` = gols mandante + gols visitante.
- **Resultado:** criação de `ResultadoEquipe` na perspectiva de cada clube (Vitória/Empate/Derrota) e de `Pontos` (3/1/0).
- **Unpivot (modelagem):** a tabela de partidas foi transformada em duas visões (casa e fora) e empilhada, gerando o grão "clube × partida".
- **Calendário:** tabela `dim_calendario` criada em DAX, com ano, mês, trimestre e dia da semana.

#### 3.3 Redução
- Filtro de relevância: apenas **Série A** (o arquivo já contém apenas a primeira divisão).
- Recorte temporal: **2003 a 2024** (toda a base disponível), com filtro de temporada no próprio painel para o usuário reduzir o escopo.
- Colunas não utilizadas na análise (formações e técnicos) foram mantidas apenas na base bruta, não no modelo final.

---

### 4. DASHBOARD INTERATIVO

O painel possui **quatro filtros combináveis** (Temporada, Time, Estado e Mando de Campo), que se aplicam simultaneamente a todos os visuais. Além disso, os gráficos se filtram entre si (ex.: clicar na barra de um clube no ranking filtra a linha de gols, o donut e as barras Casa × Fora).

**Indicadores (KPIs):**
- Partidas disputadas no recorte
- Total de gols
- Média de gols por partida
- Aproveitamento (%)
- % de vitórias

**Visuais:**
1. **Barras horizontais** — aproveitamento (%) por time (Top 12).
2. **Linha** — média de gols por temporada.
3. **Donut** — distribuição de vitórias, empates e derrotas.
4. **Barras agrupadas** — aproveitamento Casa × Fora por time (Top 8), evidenciando o gap de mando.

---

### 5. JUSTIFICATIVA VISUAL

- **Barras horizontais:** ideais para **comparação** de valores entre muitos clubes, pois os nomes ficam legíveis no eixo vertical. Usado para o ranking de aproveitamento.
- **Gráfico de linha:** melhor escolha para **tendência temporal** (evolução da média de gols ao longo dos anos), evidenciando crescimento ou queda.
- **Donut:** adequado para **participação/proporção** de poucas categorias (3 resultados), com leitura rápida da fatia de empates.
- **Barras agrupadas (Casa × Fora):** comparam lado a lado dois contextos do mesmo clube, deixando explícito quem mais depende do mando.
- **Cartões KPI:** entregam leitura executiva imediata dos números-chave.
- **Cores:** paleta institucional verde/dourado (identidade esportiva), com vermelho apenas para indicadores negativos (derrota/gap desfavorável); fundo claro e fontes sem serifa para legibilidade.

---

### 6. ANÁLISE DE DIAGNÓSTICO E PLANO DE AÇÃO

#### 6.1 Diagnóstico (anomalia identificada com os dados reais)

Na temporada **2024**, o **Fortaleza** terminou em 4º lugar com 68 pontos, mas apresentou uma **discrepância gritante entre casa e fora**:

| Contexto | Jogos | V | E | D | Gols pró | Gols contra | Aproveitamento |
|---|---|---|---|---|---|---|---|
| **Casa** | 19 | 14 | 5 | 0 | 32 | 8 | **82,5%** |
| **Fora** | 19 | 5 | 6 | 8 | 21 | 31 | **36,8%** |
| **Gap** | — | — | — | — | — | — | **45,6 p.p.** |

O Fortaleza foi **invicto em casa** (14V, 5E, 0D) e sofreu 31 gols como visitante — mais do que o triplo dos 8 gols sofridos em casa. Esse desequilíbrio explica por que o clube, mesmo com campanha histórica, ficou 11 pontos atrás do campeão **Botafogo (79 pontos)**.

Outro achado: a **média de gols por partida caiu** de 3,13 em 2005 para 2,18 em 2018, estabilizando-se em torno de **2,44** em 2024 — o campeonato tornou-se mais defensivo. A taxa de empates, porém, subiu de 22,1% (2005) para 29,1% (2020/2021), indicando maior equilíbrio técnico.

#### 6.2 Prescrição (plano de ação)

1. **Ajuste tático fora de casa:** adotar esquema mais conservador e reforçar a linha defensiva nas partidas como visitante, priorizando solidez e transições, já que o time sofreu 31 gols fora contra apenas 8 em casa.
2. **Preparação logística:** otimizar viagens e recuperação física em sequências de jogos fora, principal fator de perda de pontos.
3. **Exploração comercial do fator casa:** com 82,5% de aproveitamento e invencibilidade em casa, criar campanhas de ingressos e ativações de patrocinadores nos jogos como mandante, maximizando receita no principal ativo esportivo do clube.
4. **Para a gestão do campeonato (CBF/clubes):** monitorar a tendência de queda de gols e o aumento de empates para ajustar calendário, arbitragem e políticas de incentivo ao espetáculo.

#### 6.3 Valor gerado para o negócio

O painel transforma dados brutos em **inteligência acionável**: permite que uma comissão técnica identifique rapidamente o ponto fraco da campanha (rendimento fora), que um patrocinador avalie consistência e exposição, e que a gestão do campeonato acompanhe tendências de espetáculo. Em vez de planilhas extensas, o gestor toma decisões em segundos, com filtros combinados e leitura visual clara — exatamente o ciclo **dados → informação → decisão → ação** estudado na disciplina.

---

### REFERÊNCIAS

- Base pública de partidas do Campeonato Brasileiro (GitHub — `campeonato-brasileiro-full.csv`).
- Microsoft Power BI — documentação oficial de Power Query e DAX.
- Material de aula da disciplina (pré-processamento e análise descritiva).
