"""Construye notebooks/analytical_report.ipynb (EV09) completamente en espanol."""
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

df = pd.read_csv(DATA, parse_dates=['fecha_hora', 'fecha'])
print('Dimensiones (filas, columnas):', df.shape)
print('Tipos de datos:')
print(df.dtypes)
print('\\nResumen de la estructura:')
df.info()
assert df.shape[0] == 17379
assert df['alquileres_totales'].isna().sum() == 0
print('\\nPrimeras filas:')
df.head()
"""
)

md(
    """### Diccionario de datos

| Variable | Descripcion | Tipo Pandas | Tipo estadistico | Unidad |
| --- | --- | --- | --- | --- |
| fecha_hora | Fecha y hora del registro | datetime64 | temporal | — |
| hora | Hora del dia | int64 | cuantitativa discreta | 0-23 |
| tipo_dia | Dia laboral o fin de semana/festivo | object | cualitativa nominal | categoria |
| clima | Situacion climatica | object | cualitativa ordinal | categoria |
| temperatura_c | Temperatura | float64 | cuantitativa continua | °C |
| humedad_pct | Humedad relativa | float64 | cuantitativa continua | % |
| velocidad_viento | Velocidad del viento | float64 | cuantitativa continua | unidades del dataset |
| alquileres_totales | Alquileres en la hora | int64 | cuantitativa discreta | bicicletas/hora |
| es_hora_pico | Marca de hora pico (7-9, 16-18) | int64 | cualitativa nominal (binaria) | 0/1 |
| es_dia_laboral | Marca de dia laboral | int64 | cualitativa nominal (binaria) | 0/1 |
"""
)

md("## Momento 4 — Analisis univariado")

code(
    """cols_numericas = ['alquileres_totales', 'temperatura_c', 'humedad_pct', 'velocidad_viento']
uni = df[cols_numericas].describe().T.rename(columns={
    'count': 'conteo',
    'mean': 'media',
    'std': 'desv_est',
    'min': 'minimo',
    '25%': 'percentil_25',
    '50%': 'mediana',
    '75%': 'percentil_75',
    'max': 'maximo'
})
display(uni)

print('\\nFrecuencias de clima:')
display(df['clima'].value_counts().rename('conteo'))
display(df['clima'].value_counts(normalize=True).mul(100).round(2).rename('porcentaje'))

print('\\nFrecuencias de tipo de dia:')
display(df['tipo_dia'].value_counts().rename('conteo'))
"""
)

md(
    "Interpretacion: la media de alquileres (189.46) supera la mediana (142), asi que la demanda esta sesgada a la derecha. Predomina el clima despejado (65.67%). Las horas de dia laboral son mayoria (11.865 frente a 5.514)."
)

code(
    """fig, ax = plt.subplots()
ax.hist(df['alquileres_totales'], bins=40, color='#1f77b4', edgecolor='white')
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
    """corr_temp = df['temperatura_c'].corr(df['alquileres_totales'])
corr_hum = df['humedad_pct'].corr(df['alquileres_totales'])
corr_viento = df['velocidad_viento'].corr(df['alquileres_totales'])
print(f'Correlacion temperatura vs alquileres = {corr_temp:.3f}')
print(f'Correlacion humedad vs alquileres = {corr_hum:.3f}')
print(f'Correlacion viento vs alquileres = {corr_viento:.3f}')

por_clima = (
    df.groupby('clima')['alquileres_totales']
      .agg(media='mean', mediana='median', conteo='count')
      .sort_values('media', ascending=False)
)
display(por_clima.round(2))

por_hora_tipo = df.groupby(['hora', 'tipo_dia'], as_index=False)['alquileres_totales'].mean()
media_pico = df[df['es_hora_pico'] == 1]['alquileres_totales'].mean()
media_fuera = df[df['es_hora_pico'] == 0]['alquileres_totales'].mean()
media_pico_laboral = df[(df['es_dia_laboral'] == 1) & (df['es_hora_pico'] == 1)]['alquileres_totales'].mean()
print(f'Media en hora pico = {media_pico:.2f}')
print(f'Media fuera de pico = {media_fuera:.2f}')
print(f'Media en pico laboral = {media_pico_laboral:.2f}')

horas_top = df.groupby('hora')['alquileres_totales'].mean().sort_values(ascending=False).head(3)
print('Horas con mayor demanda promedio:')
display(horas_top.round(2).rename('media_alquileres'))
"""
)

code(
    """fig, ax = plt.subplots()
for etiqueta, g in por_hora_tipo.groupby('tipo_dia'):
    ax.plot(g['hora'], g['alquileres_totales'], marker='o', label=etiqueta)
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
    """orden = ['Despejado / Parcialmente nublado', 'Niebla / Nublado', 'Lluvia / nieve ligera', 'Lluvia / nieve fuerte']
medias = df.groupby('clima')['alquileres_totales'].mean().reindex(orden)
fig, ax = plt.subplots()
ax.bar(range(len(medias)), medias.values, color='#2ca02c')
ax.set_xticks(range(len(medias)))
ax.set_xticklabels(['Despejado', 'Niebla/nublado', 'Lluvia/nieve ligera', 'Lluvia/nieve fuerte'])
ax.set_title('Alquileres promedio por situacion climatica')
ax.set_xlabel('Situacion climatica')
ax.set_ylabel('Alquileres promedio (bicicletas/hora)')
fig.tight_layout()
fig.savefig(FIG / 'rentals_by_weather.png', dpi=150)
plt.show()
print(medias.round(2))
"""
)

code(
    """muestra = df.sample(n=3000, random_state=42)
fig, ax = plt.subplots()
ax.scatter(muestra['temperatura_c'], muestra['alquileres_totales'], alpha=0.25, s=12, c='#ff7f0e')
ax.set_title('Temperatura vs alquileres horarios (muestra de 3.000 horas)')
ax.set_xlabel('Temperatura (°C)')
ax.set_ylabel('Alquileres totales (bicicletas/hora)')
fig.tight_layout()
fig.savefig(FIG / 'temp_vs_rentals_scatter.png', dpi=150)
plt.show()
"""
)

code(
    """df_plot = df.copy()
df_plot['rango_humedad'] = pd.cut(
    df_plot['humedad_pct'],
    bins=[-0.1, 40, 60, 80, 100],
    labels=['Baja (<=40%)', 'Media (40-60%)', 'Alta (60-80%)', 'Muy alta (>80%)']
)
fig, ax = plt.subplots()
sns.boxplot(data=df_plot, x='rango_humedad', y='alquileres_totales', ax=ax, color='#9467bd')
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

- La temperatura se asocia de forma positiva con la demanda (correlacion ≈ 0.405); la humedad, de forma negativa (≈ -0.323).
- Con lluvia/nieve ligera hay aproximadamente 45.5% menos alquileres que con clima despejado.
- En horas pico laborales el promedio es ≈ 386.8 bicicletas/hora frente a ≈ 141.7 fuera de pico.
- La correlacion temperatura-demanda en fin de semana (≈ 0.515) es mas fuerte que en pico laboral (≈ 0.461), coherente con viajes mas discrecionales.

**Donde estan los entregables (carpeta reports del proyecto):**

1. Informe en Markdown: reports/analytical_report.md
2. Informe en PDF: reports/analytical_report.pdf
3. Bitacora de prompts: prompts.md
4. Figuras: reports/figures/

Si el visor no abre el enlace, usa el explorador izquierdo de Cursor:
carpeta **reports** -> archivos **analytical_report.md** y **analytical_report.pdf**.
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
print(f"Escrito {out}")
