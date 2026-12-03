# Bitácora de prompts — EV09

## Ficha del proyecto

| Campo | Valor |
| --- | --- |
| Proyecto | Demanda horaria de bicicletas compartidas y clima (Capital Bikeshare, Washington D.C.) |
| Aprendiz | Isabel Cristina Acevedo Guirales |
| Ficha | 3169901 |
| Código de evidencia | GA1-220501094-01-AA1-EV09 |
| Instructor | Carlos Enrique Navia Torres |
| Asistente(s) de IA | Cursor (Composer) |
| Dataset | UCI Bike Sharing Dataset (`hour.csv`), licencia CC BY 4.0 |
| Pregunta analítica | ¿Cómo se relacionan la temperatura, la humedad y las condiciones climáticas con la demanda horaria de bicicletas compartidas en Washington D.C. (2011–2012), y en qué franjas horarias y tipos de día (laboral vs fin de semana) esa relación es más fuerte? |
| Tipo de análisis | Descriptivo y diagnóstico |

### Catálogo de técnicas usadas en esta bitácora

1. Rol
2. Contexto estructurado
3. Formato de salida
4. Restricciones
5. Paso a paso
6. Refinamiento iterativo
7. Autoverificación
8. Encadenamiento de prompts

---

## 1. Planteamiento

### Prompt 1.1

- **Herramienta / modelo:** Cursor (Composer)
- **Técnicas:** Rol; Contexto estructurado; Formato de salida
- **Objetivo:** Reformular la pregunta analítica tras el cambio autorizado de ciudad (de Medellín simulado a Washington D.C. con datos reales).
- **Prompt completo:**
  > Actúa como profesor de ciencia de datos del SENA. Soy aprendiz principiante. Contexto: el profesor autorizó cambiar de EnCicla Medellín (datos simulados) al Bike Sharing Dataset de UCI (Washington D.C., 2011–2012). Entrega: 1) una pregunta analítica medible alineada con EV09; 2) 4 subpreguntas; 3) tipo de análisis. Formato: tabla Markdown.
- **Evidencia:** sección «Pregunta analítica» de `reports/analytical_report.md` y este archivo.
- **Verificación:** comprobé que la pregunta usa variables presentes en `hour.csv` (`temp`, `hum`, `weathersit`, `hr`, `workingday`, `cnt`).

---

## 2. Diccionario de datos

### Prompt 2.1

- **Herramienta / modelo:** Cursor (Composer)
- **Técnicas:** Contexto estructurado; Restricciones; Formato de salida
- **Objetivo:** Construir el diccionario de datos con tipo Pandas y tipo estadístico.
- **Prompt completo:**
  > Con las columnas del dataset procesado `bike_sharing_hourly.csv`, elabora un diccionario con columnas: variable, descripción, tipo Pandas, tipo estadístico (nominal/ordinal/discreta/continua) y unidad. Restricción: no inventes columnas; usa solo las del CSV. Formato: tabla Markdown lista para el informe.
- **Evidencia:** celda «Diccionario de datos» en `notebooks/analytical_report.ipynb` y sección 4 del informe.
- **Verificación:** contrasté nombres y `dtypes` con `df.info()` tras la carga.

---

## 3. Carga y validación

### Prompt 3.1

- **Herramienta / modelo:** Cursor (Composer)
- **Técnicas:** Rol; Paso a paso; Autoverificación
- **Objetivo:** Código reproducible para cargar el dataset procesado y validar forma, tipos y nulos.
- **Prompt completo:**
  > Eres analista de datos. Paso a paso: 1) importa pandas/matplotlib/seaborn; 2) carga `../data/processed/bike_sharing_hourly.csv` con rutas relativas; 3) valida con shape, dtypes e info(); 4) assert de 17379 filas y cero nulos en total_rentals. Incluye celdas Markdown de interpretación.
- **Evidencia:** primeras celdas de `notebooks/analytical_report.ipynb`; commit `feat: add data dictionary and load processed data`.
- **Verificación:** ejecuté el notebook/script y confirmé 17.379 filas, 19 columnas y 0 nulos en la variable objetivo.

---

## 4. Análisis univariado

### Prompt 4.1

- **Herramienta / modelo:** Cursor (Composer)
- **Técnicas:** Contexto estructurado; Formato de salida; Restricciones
- **Objetivo:** Calcular media, mediana, desviación y frecuencias para variables clave.
- **Prompt completo:**
  > Dataset: bike sharing horario D.C. Variables cuantitativas: total_rentals, temp_c, humidity_pct. Cualitativas: weather, day_type. Calcula describe()/value_counts() y escribe una interpretación breve por variable relacionada con la pregunta. No inventes cifras: imprímelas desde Pandas.
- **Evidencia:** sección univariada del notebook; Figuras 1 y métricas en `reports/analysis_metrics.json`.
- **Verificación:** contrasté media/mediana/std del informe con la salida de `describe()`.

---

## 5. Análisis bivariado

### Prompt 5.1

- **Herramienta / modelo:** Cursor (Composer)
- **Técnicas:** Paso a paso; Encadenamiento de prompts; Autoverificación
- **Objetivo:** Responder subpreguntas con groupby, correlaciones y segmentación hora × tipo de día.
- **Prompt completo:**
  > Paso los resultados univariados, ahora: 1) correlación temp_c/humidity_pct vs total_rentals; 2) media de rentals por weather; 3) perfil horario por day_type; 4) comparación peak vs off-peak y working-day peak. Devuelve código Pandas y un resumen en viñetas con las cifras calculadas.
- **Evidencia:** sección bivariada del notebook; Figuras 2–5.
- **Verificación:** recalculé correlaciones y medias por clima en el script `scripts/run_analytical_report.py` y coinciden con el informe.

---

## 6. Visualización

### Prompt 6.1

- **Herramienta / modelo:** Cursor (Composer)
- **Técnicas:** Rol; Restricciones; Formato de salida
- **Objetivo:** Generar mínimo 5 figuras de al menos 3 tipos, con título, ejes y savefig.
- **Prompt completo:**
  > Actúa como analista que sigue EV08 (relación variable–gráfica). Crea exactamente 5 visualizaciones: histograma, líneas, barras, dispersión y boxplot. Cada una con título, ejes con unidades y plt.savefig() en reports/figures/ con nombres en inglés. No uses pastel.
- **Evidencia:** `reports/figures/*.png`; commit `feat: export report figures`.
- **Verificación:** confirmé 5 archivos PNG y que los tipos son histograma, líneas, barras, dispersión y boxplot.

---

## 7. Hallazgos

### Prompt 7.1

- **Herramienta / modelo:** Cursor (Composer)
- **Técnicas:** Contexto estructurado; Restricciones; Autoverificación
- **Objetivo:** Redactar hallazgos y recomendaciones solo con cifras reales del análisis.
- **Prompt completo:**
  > Te entrego las métricas JSON reales del análisis (correlaciones, medias por clima, horas pico). Redacta: respuesta a la pregunta en un párrafo, 4 hallazgos con evidencia, 3 recomendaciones accionables y limitaciones. Restricción: está prohibido inventar números; cita solo los del JSON.
- **Evidencia:** secciones 7–9 de `reports/analytical_report.md`.
- **Verificación:** cada cifra del informe aparece en `reports/analysis_metrics.json` o en salidas del notebook.

---

## 8. Informe analítico

### Prompt 8.1

- **Herramienta / modelo:** Cursor (Composer)
- **Técnicas:** Formato de salida; Paso a paso; Refinamiento iterativo
- **Objetivo:** Estructurar el informe con los 10 apartados de la guía EV09 y normas APA 7.ª.
- **Prompt completo:**
  > Redacta reports/analytical_report.md con esta estructura obligatoria: portada, resumen ejecutivo, contexto, datos, metodología, resultados, respuesta/hallazgos, recomendaciones, limitaciones, referencias APA 7. Incluye las figuras numeradas. Luego indica cómo exportar a PDF.
- **Evidencia:** `reports/analytical_report.md` y `reports/analytical_report.pdf`.
- **Verificación:** revisé que los 10 apartados existan y que las figuras referenciadas estén en `reports/figures/`.

---

## 9. Versionamiento y documentación

### Prompt 9.1

- **Herramienta / modelo:** Cursor (Composer)
- **Técnicas:** Restricciones; Paso a paso
- **Objetivo:** Cumplir los 8 commits mínimos, merge a develop/main y etiqueta v1.0.0.
- **Prompt completo:**
  > En la rama feature/analytical-report, realiza exactamente estos commits en orden: docs: add prompt log template; feat: add data dictionary and load processed data; feat: add univariate analysis; feat: add bivariate and segment analysis; feat: export report figures; docs: add analytical report; docs: complete prompt log and AI reflection; docs: update README with results and run instructions. Luego fusiona a develop y main y crea tag v1.0.0. No uses --force.
- **Evidencia:** historial Git del repositorio; etiqueta `v1.0.0`.
- **Verificación:** `git log` muestra los mensajes pedidos; `git tag` muestra `v1.0.0`.

---

## 10. Sustentación

### Prompt 10.1

- **Herramienta / modelo:** Cursor (Composer)
- **Técnicas:** Rol; Formato de salida
- **Objetivo:** Guion breve de sustentación (8–10 min) con ejemplo de prompt refinado.
- **Prompt completo:**
  > Prepara un guion de sustentación de 8 minutos: problema, datos, 3 figuras clave, respuesta, recomendaciones, limitaciones y un ejemplo de prompt inicial vs refinado de esta bitácora.
- **Evidencia:** este apartado; usado para la sustentación oral.
- **Verificación:** el guion solo menciona cifras verificadas en el informe.

---

## 11. Depuración

### Prompt 11.1

- **Herramienta / modelo:** Cursor (Composer)
- **Técnicas:** Refinamiento iterativo; Autoverificación
- **Objetivo:** Corregir dependencias faltantes (matplotlib/seaborn) y rutas de figuras.
- **Prompt completo:**
  > El requirements.txt no tenía matplotlib ni seaborn aunque la EV09 los exige. Agrega versiones instaladas, verifica imports y vuelve a ejecutar el script de figuras. Confirma que reports/figures tenga 5 PNG.
- **Evidencia:** `requirements.txt` actualizado; carpeta `reports/figures/`.
- **Verificación:** `import matplotlib, seaborn` OK; 5 PNG generados.

---

## 12. Cierre de la bitácora

### Matriz de técnicas por apartado

| Apartado | Técnicas |
| --- | --- |
| 1 Planteamiento | Rol; Contexto estructurado; Formato de salida |
| 2 Diccionario | Contexto estructurado; Restricciones; Formato de salida |
| 3 Carga | Rol; Paso a paso; Autoverificación |
| 4 Univariado | Contexto estructurado; Formato de salida; Restricciones |
| 5 Bivariado | Paso a paso; Encadenamiento; Autoverificación |
| 6 Visualización | Rol; Restricciones; Formato de salida |
| 7 Hallazgos | Contexto estructurado; Restricciones; Autoverificación |
| 8 Informe | Formato de salida; Paso a paso; Refinamiento iterativo |
| 9 Versionamiento | Restricciones; Paso a paso |
| 10 Sustentación | Rol; Formato de salida |
| 11 Depuración | Refinamiento iterativo; Autoverificación |

**Técnicas distintas usadas:** 8 (≥ 6 requeridas).

### Errores de la IA detectados

1. Riesgo de mantener el relato de Medellín/EnCicla con datos simulados: se corrigió migrando a UCI Bike Sharing (datos reales) con autorización del instructor.
2. `requirements.txt` inicial no listaba matplotlib/seaborn: se instalaron y documentaron.
3. Posible invención de cifras si no se pasan resultados reales: se obligó a usar métricas calculadas en Pandas.

### Reflexión final

La IA aceleró la estructura del notebook, las figuras y el informe, pero cada número se verificó ejecutando código. El valor estuvo en prompts con rol, restricciones y autoverificación; los prompts vagos habrían producido texto genérico no evaluable.

### Declaración de uso responsable

Declaro que utilicé asistentes de IA solo como apoyo. No compartí datos personales ni sensibles. Soy responsable del código ejecutado, de las cifras reportadas y de las conclusiones. En la sustentación puedo explicar cualquier fragmento generado con IA.


## Verificacion final de entrega

Bitacora cerrada tras ejecutar el notebook de punta a punta y contrastar cifras con reports/analysis_metrics.json (3 dic 2026).

