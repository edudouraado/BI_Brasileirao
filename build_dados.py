# -*- coding: utf-8 -*-
"""Gera o modelo estrela (fato + dimensoes) do Brasileirao Serie A para o Power BI."""
import pandas as pd, unicodedata, os

BASE = r"C:\Users\Gestor Estoque\BI_Brasileirao"
DADOS = os.path.join(BASE, "dados")

# ---------- 1. Leitura ----------
df = pd.read_csv(os.path.join(DADOS, "bruto.csv"), encoding="latin-1")
df.columns = [c.strip() for c in df.columns]
total_bruto = len(df)

# ---------- 2. Limpeza ----------
df = df.drop_duplicates()
df = df.dropna(subset=["mandante", "visitante", "mandante_Placar", "visitante_Placar", "data"])
df = df[df["mandante"].str.strip() != ""]
df = df[df["visitante"].str.strip() != ""]

# padronizacao de nomes de times
mapa = {
    "Athletico-PR": "Athletico-PR", "Atletico-PR": "Athletico-PR",
    "Atletico-MG": "Atletico-MG", "Atlético-MG": "Atletico-MG",
    "Gremio": "Gremio", "Grêmio": "Gremio",
    "Sao Paulo": "Sao Paulo", "São Paulo": "Sao Paulo",
    "Goias": "Goias", "Goiás": "Goias",
    "Vitoria": "Vitoria", "Vitória": "Vitoria",
    "America-MG": "America-MG", "América-MG": "America-MG",
    "Ceara": "Ceara", "Ceará": "Ceara",
    "Botafogo": "Botafogo", "Bragantino": "Bragantino",
    "Red Bull Bragantino": "Bragantino",
}
for c in ["mandante", "visitante"]:
    df[c] = df[c].str.strip().replace(mapa)

df["data"] = pd.to_datetime(df["data"], dayfirst=True, errors="coerce")
df = df.dropna(subset=["data"])
df["mandante_Placar"] = pd.to_numeric(df["mandante_Placar"], errors="coerce")
df["visitante_Placar"] = pd.to_numeric(df["visitante_Placar"], errors="coerce")
df = df.dropna(subset=["mandante_Placar", "visitante_Placar"])
df["mandante_Placar"] = df["mandante_Placar"].astype(int)
df["visitante_Placar"] = df["visitante_Placar"].astype(int)

# ---------- 3. Transformacao ----------
df["Temporada"] = df["data"].dt.year
df["TotalGols"] = df["mandante_Placar"] + df["visitante_Placar"]

def resultado(r):
    if r["mandante_Placar"] > r["visitante_Placar"]:
        return "Vitória Mandante"
    if r["mandante_Placar"] < r["visitante_Placar"]:
        return "Vitória Visitante"
    return "Empate"
df["Resultado"] = df.apply(resultado, axis=1)

df["Arena"] = df["arena"].fillna("Não informado").str.strip()

# ---------- 4. Dimensao Times ----------
times = pd.concat([
    df[["mandante", "mandante_Estado"]].rename(columns={"mandante": "Time", "mandante_Estado": "Estado"}),
    df[["visitante", "visitante_Estado"]].rename(columns={"visitante": "Time", "visitante_Estado": "Estado"}),
])
dim_time = (times.groupby("Time")["Estado"]
            .agg(lambda s: s.mode().iloc[0] if len(s.mode()) else "ND")
            .reset_index())
dim_time.insert(0, "IdTime", range(1, len(dim_time) + 1))
dim_time = dim_time.sort_values("Time").reset_index(drop=True)
dim_time["IdTime"] = range(1, len(dim_time) + 1)

id_map = dict(zip(dim_time["Time"], dim_time["IdTime"]))
df["IdMandante"] = df["mandante"].map(id_map)
df["IdVisitante"] = df["visitante"].map(id_map)

# ---------- 5. Fato ----------
fato = pd.DataFrame({
    "IdJogo": df["ID"].values,
    "Data": df["data"].dt.strftime("%Y-%m-%d").values,
    "Hora": df["hora"].fillna("00:00").values,
    "Rodada": pd.to_numeric(df["rodata"], errors="coerce").fillna(0).astype(int).values,
    "Temporada": df["Temporada"].values,
    "IdMandante": df["IdMandante"].values,
    "IdVisitante": df["IdVisitante"].values,
    "GolsMandante": df["mandante_Placar"].values,
    "GolsVisitante": df["visitante_Placar"].values,
    "TotalGols": df["TotalGols"].values,
    "Resultado": df["Resultado"].values,
    "Arena": df["Arena"].values,
    "TecnicoMandante": df["tecnico_mandante"].fillna("Não informado").values,
    "TecnicoVisitante": df["tecnico_visitante"].fillna("Não informado").values,
})

# ---------- 6. Dimensao Calendario ----------
dias = pd.date_range(fato["Data"].min(), fato["Data"].max(), freq="D")
meses = {1: "Jan", 2: "Fev", 3: "Mar", 4: "Abr", 5: "Mai", 6: "Jun",
         7: "Jul", 8: "Ago", 9: "Set", 10: "Out", 11: "Nov", 12: "Dez"}
dias_sem = {0: "Segunda", 1: "Terça", 2: "Quarta", 3: "Quinta", 4: "Sexta", 5: "Sábado", 6: "Domingo"}
cal = pd.DataFrame({
    "Data": dias.strftime("%Y-%m-%d"),
    "Ano": dias.year,
    "Mes": dias.month,
    "NomeMes": [meses[m] for m in dias.month],
    "AnoMes": dias.strftime("%Y-%m"),
    "Trimestre": "T" + dias.quarter.astype(str),
    "DiaSemana": [dias_sem[d] for d in dias.dayofweek],
    "Dia": dias.day,
})

# ---------- 7. Exporta ----------
fato.to_csv(os.path.join(DADOS, "fato_jogos.csv"), index=False, encoding="utf-8-sig")
dim_time.to_csv(os.path.join(DADOS, "dim_times.csv"), index=False, encoding="utf-8-sig")
cal.to_csv(os.path.join(DADOS, "dim_calendario.csv"), index=False, encoding="utf-8-sig")

print("Linhas brutas:", total_bruto, "| Linhas apos limpeza:", len(fato))
print("Temporadas:", fato['Temporada'].min(), "a", fato['Temporada'].max())
print("Times:", len(dim_time))
print("Arquivos gerados em:", DADOS)

# ---------- 8. Insights para o relatorio ----------
print("\n=== INSIGHTS ===")
print("Total jogos:", len(fato))
print("Media gols/jogo:", round(fato['TotalGols'].mean(), 2))
res = fato['Resultado'].value_counts(normalize=True).mul(100).round(1)
print("Distribuicao resultado (%):"); print(res.to_string())

media_ano = fato.groupby('Temporada')['TotalGols'].mean().round(2)
print("\nMedia gols por temporada:"); print(media_ano.to_string())

# vantagem de casa por temporada
casa = fato.groupby('Temporada').apply(
    lambda g: pd.Series({
        'VitoriaCasa%': round((g['Resultado'] == 'Vitória Mandante').mean() * 100, 1),
        'Empate%': round((g['Resultado'] == 'Empate').mean() * 100, 1),
        'VitoriaFora%': round((g['Resultado'] == 'Vitória Visitante').mean() * 100, 1),
    }), include_groups=False)
print("\nResultados por temporada:"); print(casa.to_string())

# time com maior diferenca casa x fora (2024)
f24 = fato[fato['Temporada'] == 2024]
rows = []
for t, g in dim_time.set_index('IdTime').iterrows():
    casa_j = f24[(f24['IdMandante'] == t)]
    fora_j = f24[(f24['IdVisitante'] == t)]
    if len(casa_j) == 0 and len(fora_j) == 0:
        continue
    pts_casa = ((casa_j['GolsMandante'] > casa_j['GolsVisitante']).sum() * 3 + (casa_j['GolsMandante'] == casa_j['GolsVisitante']).sum())
    pts_fora = ((fora_j['GolsVisitante'] > fora_j['GolsMandante']).sum() * 3 + (fora_j['GolsVisitante'] == fora_j['GolsMandante']).sum())
    pc = pts_casa / max(len(casa_j) * 3, 1) * 100
    pf = pts_fora / max(len(fora_j) * 3, 1) * 100
    rows.append((g['Time'], round(pc, 1), round(pf, 1), round(pc - pf, 1), len(casa_j), len(fora_j)))
gap = pd.DataFrame(rows, columns=['Time', 'AprovCasa%', 'AprovFora%', 'Gap', 'JogosCasa', 'JogosFora'])
print("\nMaior gap casa-fora 2024:"); print(gap.sort_values('Gap', ascending=False).head(6).to_string(index=False))

# campeao por temporada (mais vitorias)
print("\nLider em vitorias por temporada:")
for ano, g in fato.groupby('Temporada'):
    casa_v = g[g['Resultado'] == 'Vitória Mandante'].groupby('IdMandante').size()
    fora_v = g[g['Resultado'] == 'Vitória Visitante'].groupby('IdVisitante').size()
    v = casa_v.add(fora_v, fill_value=0).sort_values(ascending=False)
    if len(v):
        nome = dim_time.loc[dim_time['IdTime'] == v.index[0], 'Time'].iloc[0]
        print(ano, nome, int(v.iloc[0]), 'vitorias')

# artilharia: jogos com mais gols
top = fato.sort_values('TotalGols', ascending=False).head(5)
print("\nJogos com mais gols:")
for _, r in top.iterrows():
    m = dim_time.loc[dim_time['IdTime'] == r['IdMandante'], 'Time'].iloc[0]
    v = dim_time.loc[dim_time['IdTime'] == r['IdVisitante'], 'Time'].iloc[0]
    print(f"{r['Data']} {m} {r['GolsMandante']} x {r['GolsVisitante']} {v}")
