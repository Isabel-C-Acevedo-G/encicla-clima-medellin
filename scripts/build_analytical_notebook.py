"""Construye notebooks/analytical_report.ipynb (EV09) en espanol."""
from pathlib import Path

import nbformat as nbf

nb = nbf.v4.new_notebook()
cells = []


def md(text: str) -> None:
    cells.append(nbf.v4.new_markdown_cell(text))


def code(text: str) -> None:
    cells.append(nbf.v4.new_code_cell(text))


md(
    """# Informe analitico — Demanda de bicicletas compartidas y clima (EV09)

**Proyecto:** Demanda horaria de Capital Bikeshare frente al clima (Washington D.C., 2011-2012)  
**Aprendiz:** Isabel Cristina Acevedo Guirales · **Ficha:** 3169901  
**Evidencia:** GA1-220501094-01-AA1-EV09  

**Pregunta analitica:** ¿Como se relacionan la temperatura, la humedad y las condiciones climaticas con la demanda horaria de bicicletas compartidas en Washington D.C. (2011-2012), y en que franjas horarias y tipos de dia (laboral vs fin de semana/festivo) esa relacion es mas fuerte?

**Tipo de analisis:** descriptivo y diagnostico.

**Subpreguntas**
1. ¿Como se distribuye la demanda horaria?
2. ¿Como cambia el perfil horario segun el tipo de dia?
3. ¿Que relacion hay entre la temperatura y la demanda?
4. ¿Como varia la demanda segun la humedad y la situacion climatica?
5. ¿En que segmentos se observa con mas fuerza el efecto del clima?
"""
)

md("## Momento 3 — Cargar y validar los datos procesados")

code(
    """from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

sns.set_theme(style='whitegrid', context='notebook')
plt.rcParams['figure.figsize'] = (10, 5)

ROOT = Path('..').resolve()
DATA = ROOT / 'data' / 'processed' / 'bike_sharing_hourly.csv'
FIG = ROOT / 'reports' / 'figures'
FIG.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(DATA, parse_dates=['datetime', 'date'])
print('Dimensiones (filas, columnas):', df.shape)
print(df.dtypes)
df.info()
assert df.shape[0] == 17379
assert df['total_rentals'].isna().sum() == 0
df.head()
"""
)

md(
    """### Diccionario de datos

| Variable | Descripcion | Tipo Pandas | Tipo estadistico | Unidad |
| --- | --- | --- | --- | --- |
| datetime | Fecha y hora del registro | datetime64 | temporal | — |
| hour | Hora del dia | int64 | cuantitativa discreta | 0-23 |
| day_type | Dia laboral o fin de semana/festivo | object | cualitativa nominal | categoria |
| weather | Situacion climatica | object | cualitativa ordinal | categoria |
| temp_c | Temperatura | float64 | cuantitativa continua | °C |
| humidity_pct | Humedad relativa | float64 | cuantitativa continua | % |
| windspeed | Velocidad del viento | float64 | cuantitativa continua | unidades del dataset |
| total_rentals | Alquileres en la hora | int64 | cuantitativa discreta | bicicletas/hora |
| is_peak_hour | Marca de hora pico (7-9, 16-18) | int64 | cualitativa nominal (binaria) | 0/1 |
| is_workingday | Marca de dia laboral | int64 | cualitativa nominal (binaria) | 0/1 |
"""
)

md("## Momento 4 — Analisis univariado")

code(
    """numeric_cols = ['total_rentals', 'temp_c', 'humidity_pct', 'windspeed']
uni = df[numeric_cols].describe().T
display(uni)

print('\\nFrecuencias de clima:')
display(df['weather'].value_counts())
display(df['weather'].value_counts(normalize=True).mul(100).round(2))

print('\\nFrecuencias de tipo de dia:')
display(df['day_type'].value_counts())
"""
)

md(
    "Interpretacion: la media de alquileres (189.46) supera la mediana (142), asi que la demanda esta sesgada a la derecha. Predomina el clima despejado (65.67%). Las horas de dia laboral son mayoria (11.865 frente a 5.514)."
)

code(
    """fig, ax = plt.subplots()
ax.hist(df['total_rentals'], bins=40, color='#1f77b4', edgecolor='white')
ax.set_title('Distribucion de alquileres horarios de bicicletas')
ax.set_xlabel('Alquileres totales por hora (bicicletas)')
ax.set_ylabel('Frecuencia (horas)')
fig.tight_layout()
fig.savefig(FIG / 'rentals_histogram.png', dpi=150)
plt.show()
"""
)

md("## Momento 5 — Analisis bivariado y por segmentos")

code(
    """corr_temp = df['temp_c'].corr(df['total_rentals'])
corr_hum = df['humidity_pct'].corr(df['total_rentals'])
corr_wind = df['windspeed'].corr(df['total_rentals'])
print(f'corr(temp_c, total_rentals) = {corr_temp:.3f}')
print(f'corr(humidity_pct, total_rentals) = {corr_hum:.3f}')
print(f'corr(windspeed, total_rentals) = {corr_wind:.3f}')

by_weather = (
    df.groupby('weather')['total_rentals']
      .agg(mean='mean', median='median', n='count')
      .sort_values('mean', ascending=False)
)
display(by_weather.round(2))

by_hour_day = df.groupby(['hour', 'day_type'], as_index=False)['total_rentals'].mean()
peak = df[df['is_peak_hour'] == 1]['total_rentals'].mean()
off = df[df['is_peak_hour'] == 0]['total_rentals'].mean()
working_peak = df[(df['is_workingday'] == 1) & (df['is_peak_hour'] == 1)]['total_rentals'].mean()
print(f'media en pico={peak:.2f} | media fuera de pico={off:.2f} | media pico laboral={working_peak:.2f}')

top_hours = df.groupby('hour')['total_rentals'].mean().sort_values(ascending=False).head(3)
print('Horas con mayor demanda promedio:')
display(top_hours.round(2))
"""
)

code(
    """fig, ax = plt.subplots()
for label, g in by_hour_day.groupby('day_type'):
    ax.plot(g['hour'], g['total_rentals'], marker='o', label=label)
ax.set_title('Alquileres promedio por hora y tipo de dia')
ax.set_xlabel('Hora del dia (0-23)')
ax.set_ylabel('Alquileres promedio (bicicletas/hora)')
ax.set_xticks(range(0, 24, 2))
ax.legend(title='Tipo de dia')
fig.tight_layout()
fig.savefig(FIG / 'rentals_by_hour_daytype.png', dpi=150)
plt.show()
"""
)

md(
    "Interpretacion: en dias laborales aparecen picos de desplazamiento (manana y tarde); en fin de semana la curva es mas suave y se concentra en el dia. Esto responde las subpreguntas 2 y 5."
)

code(
    """order = ['Despejado / Parcialmente nublado', 'Niebla / Nublado', 'Lluvia / nieve ligera', 'Lluvia / nieve fuerte']
means = df.groupby('weather')['total_rentals'].mean().reindex(order)
fig, ax = plt.subplots()
ax.bar(range(len(means)), means.values, color='#2ca02c')
ax.set_xticks(range(len(means)))
ax.set_xticklabels(['Despejado', 'Niebla/nublado', 'Lluvia/nieve ligera', 'Lluvia/nieve fuerte'])
ax.set_title('Alquileres promedio por situacion climatica')
ax.set_xlabel('Situacion climatica')
ax.set_ylabel('Alquileres promedio (bicicletas/hora)')
fig.tight_layout()
fig.savefig(FIG / 'rentals_by_weather.png', dpi=150)
plt.show()
print(means.round(2))
"""
)

code(
    """sample = df.sample(n=3000, random_state=42)
fig, ax = plt.subplots()
ax.scatter(sample['temp_c'], sample['total_rentals'], alpha=0.25, s=12, c='#ff7f0e')
ax.set_title('Temperatura vs alquileres horarios (muestra de 3.000 horas)')
ax.set_xlabel('Temperatura (°C)')
ax.set_ylabel('Alquileres totales (bicicletas/hora)')
fig.tight_layout()
fig.savefig(FIG / 'temp_vs_rentals_scatter.png', dpi=150)
plt.show()
"""
)

code(
    """plot_df = df.copy()
plot_df['humidity_bin'] = pd.cut(
    plot_df['humidity_pct'],
    bins=[-0.1, 40, 60, 80, 100],
    labels=['Baja (<=40%)', 'Media (40-60%)', 'Alta (60-80%)', 'Muy alta (>80%)']
)
fig, ax = plt.subplots()
sns.boxplot(data=plot_df, x='humidity_bin', y='total_rentals', ax=ax, color='#9467bd')
ax.set_title('Alquileres horarios segun rango de humedad')
ax.set_xlabel('Rango de humedad (%)')
ax.set_ylabel('Alquileres totales (bicicletas/hora)')
plt.xticks(rotation=15)
fig.tight_layout()
fig.savefig(FIG / 'rentals_by_humidity_boxplot.png', dpi=150)
plt.show()
"""
)

md(
    """## Momento 6 — Hallazgos (resumen)

- La temperatura se asocia de forma positiva con la demanda (corr ≈ 0.405); la humedad, de forma negativa (≈ -0.323).
- Con lluvia/nieve ligera hay aproximadamente 45.5% menos alquileres que con clima despejado.
- En horas pico laborales el promedio es ≈ 386.8 bicicletas/hora frente a ≈ 141.7 fuera de pico.
- La correlacion temperatura-demanda en fin de semana (≈ 0.515) es mas fuerte que en pico laboral (≈ 0.461), coherente con viajes mas discrecionales.

Narrativa completa, recomendaciones y referencias APA: `../reports/analytical_report.md`. Bitacora de prompts: `../prompts.md`.
"""
)

nb["cells"] = cells
nb["metadata"] = {
    "kernelspec": {
        "display_name": "Python 3",
        "language": "python",
        "name": "python3",
    },
    "language_info": {"name": "python", "pygments_lexer": "ipython3"},
}

out = Path(__file__).resolve().parents[1] / "notebooks" / "analytical_report.ipynb"
nbf.write(nb, out)
print(f"wrote {out}")
