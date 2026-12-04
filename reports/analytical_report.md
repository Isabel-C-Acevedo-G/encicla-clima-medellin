# Informe analítico — Demanda horaria de bicicletas compartidas y clima

**Proyecto:** Relación entre clima y demanda de Capital Bikeshare (Washington D.C.)  
**Aprendiz:** Isabel Cristina Acevedo Guirales  
**Ficha:** 3169901  
**Programa:** Tecnólogo en Análisis y Desarrollo de Software — SENA  
**Instructor:** Carlos Enrique Navia Torres  
**Código de evidencia:** GA1-220501094-01-AA1-EV09  
**Fecha:** 3 de diciembre de 2026

---

## 1. Resumen ejecutivo

Este informe responde, con datos reales de Capital Bikeshare (2011–2012), cómo la temperatura, la humedad y la situación climática se asocian a la demanda horaria de bicicletas, y en qué franjas y tipos de día esa relación es más visible.

**Respuesta breve:** la demanda crece con la temperatura (correlación 0,405) y baja con la humedad (−0,323) y con clima adverso (hasta −45,5 % frente a cielo despejado). El patrón horario es distinto en días laborales (picos en 8 h y 17–18 h) y en fines de semana (curva diurna). En horas pico laborales la media es 386,8 bicicletas/hora.

**Hallazgos principales:** (1) picos laborales claros; (2) clima adverso reduce fuerte la demanda; (3) temperatura positiva y humedad negativa; (4) la asociación temperatura–demanda es aún más marcada en fin de semana (0,515).

**Recomendaciones:** reforzar redistribución en picos laborales; plan de contingencia en lluvia; comunicar y promover uso en franjas templadas; monitorear humedad alta junto con clima.

---

## 2. Contexto y pregunta analítica

El proyecto inició con EnCicla (Medellín) y datos simulados. El instructor indicó que la EV09 requiere datos reales y autorizó el cambio de ciudad. Se adoptó el **Bike Sharing Dataset** de UCI (Capital Bikeshare, Washington D.C.), con clima por hora y licencia CC BY 4.0.

**Pregunta analítica:**  
¿Cómo se relacionan la temperatura, la humedad y las condiciones climáticas con la demanda horaria de bicicletas compartidas en Washington D.C. (2011–2012), y en qué franjas horarias y tipos de día (laboral vs fin de semana) esa relación es más fuerte?

**Tipo de análisis:** descriptivo y diagnóstico.

**Subpreguntas:**

1. ¿Cómo se distribuye la demanda horaria (`alquileres_totales`)?
2. ¿Cómo cambia el perfil horario entre día laboral y fin de semana/festivo?
3. ¿Qué relación hay entre temperatura y demanda?
4. ¿Cómo varía la demanda según humedad y situación climática?
5. ¿En qué segmentos (pico laboral vs resto) se observa con más fuerza el efecto del clima?

---

## 3. Datos

### Fuentes y confiabilidad

| Fuente | Contenido | Confiabilidad |
| --- | --- | --- |
| UCI Machine Learning Repository — Bike Sharing Dataset (Fanaee-T & Gama) | 17.379 horas (2011-01-01 a 2012-12-31) de alquileres + clima | Fuente académica abierta, CC BY 4.0; sin valores faltantes en `hour.csv` |
| Capital Bikeshare / Freemeteo (vía dataset UCI) | Conteos de alquiler y variables meteorológicas agregadas | Secundaria agregada; no es viaje a viaje de EnCicla |

Archivo crudo: `data/raw/hour.csv` (~1,1 MB).  
Archivo analizado: `data/processed/bike_sharing_hourly.csv` (17.379 × 19), con nombres de columnas en español.

### Diccionario de datos (variables usadas)

| Variable | Descripción | Tipo Pandas | Tipo estadístico | Unidad |
| --- | --- | --- | --- | --- |
| fecha_hora | Fecha y hora del registro | datetime64 | — (índice temporal) | — |
| hora | Hora del día | int64 | Cuantitativa discreta | 0–23 |
| tipo_dia | Día laboral o fin de semana/festivo | object | Cualitativa nominal | categoría |
| clima | Situación climática | object | Cualitativa ordinal* | categoría |
| temperatura_c | Temperatura | float64 | Cuantitativa continua | °C |
| humedad_pct | Humedad relativa | float64 | Cuantitativa continua | % |
| velocidad_viento | Velocidad del viento | float64 | Cuantitativa continua | unidades del dataset |
| alquileres_totales | Alquileres en la hora | int64 | Cuantitativa discreta | bicicletas/hora |
| es_hora_pico | Marca de hora pico (7–9, 16–18) | int64 | Cualitativa nominal (binaria) | 0/1 |
| es_dia_laboral | Día laboral | int64 | Cualitativa nominal (binaria) | 0/1 |

\*Ordinal porque 1→4 implica empeoramiento del clima en el codebook UCI.

### Preparación y limpieza (EV05–EV07 y ajuste EV09)

En evidencias previas se trabajó con datos simulados de EnCicla. Para EV09 se reemplazó la fuente por UCI: se desnormalizaron temperatura, sensación térmica, humedad y viento según el Readme del dataset, se mapearon etiquetas de clima/temporada/día al español y se creó `bike_sharing_hourly.csv`. Validación: 17.379 filas, 0 nulos en `alquileres_totales`.

---

## 4. Metodología

- **Herramientas:** Python 3, Pandas, Matplotlib, Seaborn, Jupyter.
- **Univariado:** `describe()`, `value_counts()`, histograma y frecuencias.
- **Bivariado / segmentos:** `groupby()`, correlaciones de Pearson, líneas por hora×tipo de día, barras por clima, dispersión temperatura–demanda, boxplot por rangos de humedad.
- **IA:** Cursor (Composer) apoyó prompts, estructura del notebook e informe; todas las cifras se calcularon y verificaron en código (`scripts/run_analytical_report.py` y `notebooks/analytical_report.ipynb`). Bitácora: `prompts.md`.

---

## 5. Resultados

### 5.1 Análisis univariado

| Variable | Media | Mediana | Desv. est. | Mín | Máx |
| --- | --- | --- | --- | --- | --- |
| alquileres_totales | 189,46 | 142,00 | 181,39 | 1 | 977 |
| temperatura_c | 20,38 | 20,50 | 7,89 | 0,82 | 41,00 |
| humedad_pct | 62,72 | 63,00 | 19,29 | 0,00 | 100,00 |

- El total de alquileres en el período es **3.292.679**.
- Clima: despejado/parcialmente nublado **65,67 %**; niebla/nublado **26,15 %**; lluvia/nieve ligera **8,17 %**; adversa fuerte **0,02 %** (solo 3 horas).
- Tipo de día: **11.865** horas laborales y **5.514** de fin de semana/festivo.

**Figura 1.** Distribución de alquileres horarios.

![Figura 1. Histograma de alquileres](figures/rentals_histogram.png)

*Interpretación:* la distribución está sesgada a la derecha (media > mediana): la mayoría de horas tiene demanda moderada, con colas de horas de alta demanda.

### 5.2 Análisis bivariado y por segmentos

**Perfil horario.** Las horas con mayor promedio son 17 h (461,45), 18 h (425,51) y 8 h (359,01). En días laborales aparecen dos picos (mañana y tarde); en fin de semana la curva es más suave y centrada en el día.

**Figura 2.** Alquileres promedio por hora y tipo de día.

![Figura 2. Líneas por hora y tipo de día](figures/rentals_by_hour_daytype.png)

**Clima.** Media de alquileres: despejado 204,87; niebla 175,17; lluvia/nieve ligera 111,58 (−45,5 % vs despejado); clima adverso fuerte 74,33 (n=3, interpretar con cautela).

**Figura 3.** Alquileres promedio según situación climática.

![Figura 3. Barras por clima](figures/rentals_by_weather.png)

**Temperatura.** Correlación Pearson temp–demanda = **0,405**. Por rangos: ≤10 °C → 70,0; 10–20 °C → 144,17; 20–30 °C → 223,05; >30 °C → 328,32.

**Figura 4.** Dispersión temperatura vs alquileres.

![Figura 4. Dispersión temperatura-demanda](figures/temp_vs_rentals_scatter.png)

**Humedad.** Correlación humedad–demanda = **−0,323**. El boxplot por rangos muestra menor demanda cuando la humedad es muy alta.

**Figura 5.** Boxplot de alquileres por rango de humedad.

![Figura 5. Boxplot humedad](figures/rentals_by_humidity_boxplot.png)

**Segmentos.** Media en horas pico: 331,65 vs 141,71 fuera de pico. Pico laboral: 386,75. Fin de semana (todas las horas): 181,41. Correlación temp–demanda en pico laboral: 0,461; en fin de semana: 0,515.

---

## 6. Respuesta a la pregunta analítica y hallazgos clave

La evidencia indica que **mejor temperatura y mejor clima se asocian a más alquileres**, mientras que **mayor humedad y lluvia se asocian a menos demanda**. Esa relación convive con un fuerte patrón temporal: en días laborales la demanda se concentra en horas de desplazamiento (aprox. 8 h y 17–18 h); en fin de semana el uso se reparte en el día. La asociación temperatura–demanda es positiva en ambos contextos y algo más marcada en fin de semana (0,515), cuando el viaje es más discrecional.

1. **Patrón laboral de doble pico.** Evidencia: medias 461,45 (17 h), 425,51 (18 h) y 359,01 (8 h); figura 2. Implica necesidad de redistribución antes de esos bloques.
2. **Clima adverso reduce la demanda.** Evidencia: −45,5 % en lluvia/nieve ligera vs despejado. Implica menor presión de flota, pero también menor servicio efectivo.
3. **Temperatura estimula el uso.** Evidencia: correlación 0,405 y medias crecientes por bin de temperatura. Implica planificar más disponibilidad en jornadas templadas/cálidas.
4. **Humedad alta desalienta el uso.** Evidencia: correlación −0,323 y figura 5. Implica leer humedad junto con `weather`, no sola.

---

## 7. Recomendaciones

1. **Operación en picos laborales (7–9 y 16–18):** anticipar rebalanceo de bicicletas hacia estaciones de alta rotación.
2. **Protocolo de clima adverso:** comunicar estado del servicio y ajustar personal de patio cuando el pronóstico indique lluvia; no sobreaprovisionar flota en esas horas.
3. **Aprovechar ventanas de buen clima y temperatura >20 °C:** campañas de uso y revisión de capacidad en estaciones saturadas.
4. **Tablero operativo horario × clima:** monitorear `hora`, `tipo_dia`, `temperatura_c`, `humedad_pct` y `clima` para alertas tempranas.

---

## 8. Limitaciones y próximos pasos

- El dataset es de **Washington D.C.**, no de Medellín; las conclusiones no se extrapolan directamente a EnCicla.
- Agregación **horaria** (no viaje a viaje ni por estación en este archivo).
- La categoría `Lluvia / nieve fuerte` tiene solo **3** horas: la media 74,33 es frágil.
- Temperatura y humedad vienen **normalizadas** en el crudo; se desnormalizaron con los factores del Readme UCI.
- No se modeló causalidad ni se hizo prueba de hipótesis formal (opcional en la guía).

**Próximos pasos:** análisis por estación (si se integra el feed de estaciones), modelo predictivo de demanda horaria y, si aparecen datos reales de EnCicla, replicar el mismo diseño analítico en Medellín.

---

## 9. Referencias (APA 7.ª)

Fanaee-T, H., & Gama, J. (2013). *Bike Sharing Dataset* [Data set]. UCI Machine Learning Repository. https://doi.org/10.24432/C5W894

Hunter, J. D. (2007). Matplotlib: A 2D graphics environment. *Computing in Science & Engineering, 9*(3), 90–95. https://doi.org/10.1109/MCSE.2007.55

McKinney, W. (2022). *Python for data analysis* (3rd ed.). O’Reilly Media.

OpenAI / Cursor. (2026). *Cursor (Composer)* [Large language model]. https://cursor.com (asistencia en prompts, estructura de código e informe; cifras verificadas por la autora)

Waskom, M. L. (2021). seaborn: Statistical data visualization. *Journal of Open Source Software, 6*(60), 3021. https://doi.org/10.21105/joss.03021
