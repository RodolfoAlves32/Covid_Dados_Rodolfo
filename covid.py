import mysql.connector
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# =============================
# Conexão com o banco MySQL
# =============================
conexao = mysql.connector.connect(
    host="localhost",       
    user="root",            
    password="R0d0lf0!@25X#",   
    database="covid"        
)

cursor = conexao.cursor(dictionary=True)

# =============================
# Queries - ignorando registros com campos nulos
# =============================

# População ajustada e mortes (Top 10)
query1 = """
SELECT city,
       MAX(estimated_population) AS estimated_population,
       MAX(estimated_population) - MAX(last_available_deaths) AS adjusted_population,
       MAX(last_available_deaths) AS total_deaths
FROM covid_filtrado
WHERE city IS NOT NULL AND estimated_population IS NOT NULL AND last_available_deaths IS NOT NULL
GROUP BY city
ORDER BY total_deaths DESC
"""
cursor.execute(query1)
df1 = pd.DataFrame(cursor.fetchall())

# Cidade com maior população
query2 = """
SELECT city,
       MAX(estimated_population) AS estimated_population,
       MAX(last_available_deaths) AS total_deaths
FROM covid_filtrado
WHERE city IS NOT NULL 
  AND estimated_population IS NOT NULL 
  AND last_available_deaths IS NOT NULL
GROUP BY city
ORDER BY estimated_population DESC
LIMIT 1 OFFSET 1;

"""
cursor.execute(query2)
df2 = pd.DataFrame(cursor.fetchall())

# Cidade com menor população
query3 = """
SELECT city,
       MAX(estimated_population) AS population,
       MAX(last_available_deaths) AS total_deaths
FROM covid_filtrado
WHERE city IS NOT NULL AND estimated_population IS NOT NULL AND last_available_deaths IS NOT NULL
GROUP BY city
ORDER BY population ASC
LIMIT 1
"""
cursor.execute(query3)
df3 = pd.DataFrame(cursor.fetchall())

cursor.close()
conexao.close()

# =============================
# Filtrar DataFrames para remover cidades inválidas (vazias ou apenas espaços)
# =============================
df1 = df1[df1['city'].str.strip() != '']
df2 = df2[df2['city'].str.strip() != '']
df3 = df3[df3['city'].str.strip() != '']

# =============================
# Gráficos simultâneos com informações adicionais
# =============================
sns.set(style="whitegrid")
fig, axes = plt.subplots(1, 2, figsize=(18,7))

# ----- Gráfico 1: Top 10 cidades com mais mortes -----
top10 = df1.head(10)
bars1 = axes[0].bar(top10["city"], top10["total_deaths"], color=sns.color_palette("viridis", 10))
for bar in bars1:
    yval = bar.get_height()
    axes[0].text(bar.get_x() + bar.get_width()/2, yval + max(top10["total_deaths"])*0.01, 
                 f'{yval:,}', ha='center', va='bottom', fontsize=10)

axes[0].set_title("Top 10 cidades com mais mortes", fontsize=14, weight='bold')
axes[0].set_ylabel("Total de Mortes")
axes[0].set_xticks(range(len(top10)))
axes[0].set_xticklabels(top10["city"], rotation=45, ha="right", fontsize=10)
axes[0].grid(axis='y', linestyle='--', alpha=0.7)

# ----- Gráfico 2: População estimada vs população ajustada -----
bars2_1 = axes[1].bar(top10["city"], top10["estimated_population"], label="População Estimada", alpha=0.7)
bars2_2 = axes[1].bar(top10["city"], top10["adjusted_population"], label="População Ajustada", alpha=0.7)
axes[1].set_title("População Estimada vs Ajustada (menos mortes)", fontsize=14, weight='bold')
axes[1].set_ylabel("População")
axes[1].set_xticks(range(len(top10)))
axes[1].set_xticklabels(top10["city"], rotation=45, ha="right", fontsize=10)
axes[1].legend()
axes[1].grid(axis='y', linestyle='--', alpha=0.7)

# ----- Informações de maior e menor cidade -----
if not df2.empty:
    maior_cidade = df2['city'].values[0]
    casos_maior = int(df2['estimated_population'].values[0])
else:
    maior_cidade = "N/D"
    casos_maior = 0

if not df3.empty:
    menor_cidade = df3['city'].values[0]
    casos_menor = int(df3['population'].values[0])
else:
    menor_cidade = "N/D"
    casos_menor = 0

# Mostrar os números no topo da figura
fig.text(0.5, 0.02, f"Maior cidade: {maior_cidade} - Casos: {casos_maior:,} | Menor cidade: {menor_cidade} - Casos: {casos_menor:,}",
         ha='center', fontsize=12, weight='bold', color='darkred')

plt.tight_layout(rect=[0,0.05,1,1])
plt.show()

# =============================
# Mostrar informações adicionais no console
# =============================
print("Cidade com maior população:")
print(f"{maior_cidade} - População: {casos_maior:,}" if maior_cidade != "N/D" else "N/D")

print("\nCidade com menor população:")
print(f"{menor_cidade} - População: {casos_menor:,}" if menor_cidade != "N/D" else "N/D")

print(f"\nQuantidade de casos na maior cidade ({maior_cidade}): {casos_maior:,}")
print(f"Quantidade de casos na menor cidade ({menor_cidade}): {casos_menor:,}")
