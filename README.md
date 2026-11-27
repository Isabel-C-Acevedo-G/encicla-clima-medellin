# Preparación de datos · EnCicla Medellín

**Aprendiz:** Isabel Cristina Acevedo Guirales · **Ficha:** 3169901
**Programa:** Tecnólogo en Análisis y Desarrollo de Software · SENA
**Instructor:** Carlos Enrique Navia Torres
**Actividades:** GA1-220501094-01-AA1-EV05 (diagnóstico de calidad de datos) y GA1-220501094-01-AA1-EV07 (preparación, limpieza y estructuración de datos)

## Descripción

Proyecto de ciencia de datos sobre el uso de las bicicletas públicas **EnCicla** en Medellín y su relación con las condiciones climáticas y las horas pico. El repositorio contiene el **diagnóstico de calidad** de los datos y la **preparación, limpieza y estructuración** de los datasets con Python y Pandas.

> **Los datos son simulados.** No se encontraron datos públicos de EnCicla viaje por viaje, así que se generan con un script que además introduce problemas de calidad a propósito para practicar. Los resultados no describen el comportamiento real del sistema.

## Propósito

Identificar en qué momentos y bajo qué condiciones el sistema se satura o se queda sin bicicletas disponibles, para que la unidad de movilidad pueda planificar mejor la distribución de las bicicletas antes de las horas pico.

## Pregunta analítica

¿Cómo nos afectan las condiciones climáticas los días de la semana durante las horas pico en la ciudad de Medellín?

**Tipo de análisis:** descriptivo y diagnóstico.

## Fuentes de datos

| Dataset | Archivo en `data/raw/` | Fuente | Descripción |
| --- | --- | --- | --- |
| viajes | `viajes_encicla_simulado.csv` | Simulado con `scripts/generar_datos_simulados.py` | 21.806 viajes del 1 de agosto al 31 de octubre de 2026: ID, estación de origen y destino, hora de inicio y duración |
| clima | `clima_medellin_simulado.csv` | Simulado con `scripts/generar_datos_simulados.py` | 2.160 registros por hora: tipo de clima y temperatura |

Los archivos originales de `data/raw/` **no se publican ni se modifican**. Para crearlos:

```bash
python scripts/generar_datos_simulados.py
```

El script usa una semilla fija, así que siempre genera los mismos archivos.

## Estructura del repositorio

```text
encicla-clima-medellin/
├── README.md
├── .gitignore
├── requirements.txt
├── data/
│   ├── raw/                      # datasets originales (no versionados)
│   └── processed/                # datasets limpios y estructurados
│       ├── trips_clean.csv
│       ├── weather_clean.csv
│       └── trips_weather.csv
├── notebooks/
│   ├── data_quality.ipynb        # diagnóstico de calidad
│   └── data_preparation.ipynb    # limpieza, análisis y estructuración
├── reports/
│   ├── data_quality.md
│   └── hallazgos_calidad.csv
└── scripts/
    └── generar_datos_simulados.py
```

## Transformaciones realizadas (`notebooks/data_preparation.ipynb`)

### Limpieza y estandarización

Se construyó un pipeline con funciones reutilizables y `pipe()`, con una bitácora de cada paso y validaciones con `assert`.

| Dataset | Problema | Tratamiento | Resultado |
| --- | --- | --- | --- |
| viajes | 40 filas duplicadas | Eliminarlas | 0 duplicados |
| viajes | 15 valores "sin dato" en `Hora_Inicio` | Pasarlos a nulo y eliminar esos viajes | 21.806 filas quedaron en 21.751 |
| viajes | `Hora_Inicio` como texto | Convertir a fecha | Tipo fecha, sin nulos |
| viajes | 60 estaciones de origen vacías | Rellenar con "Sin dato" | 0 nulas |
| viajes | 45 duraciones fuera de 1–180 min | Dejar la duración en nulo y conservar el viaje | 0 fuera de rango |
| clima | `Tipo_Clima` escrito de 7 formas | Unificar en Soleado, Nublado y Lluvioso | 3 climas más "Sin dato" |
| clima | 62 `Tipo_Clima` vacíos | Marcar como "Sin dato" | 0 nulos |
| clima | 20 temperaturas fuera de 5–40 °C (99,9) | Dejarlas en nulo | 169 temperaturas nulas en total |
| clima | `Fecha_Hora` como texto | Convertir a fecha | Tipo fecha, una fila por hora |

Las 48 horas sin registro de clima y las temperaturas nulas **no se imputan**, para no inventar datos.

### Filtrado, ordenamiento y agrupación

Filtros con condiciones booleanas, `isin()`, `between()` y `query()`; ordenamiento con `sort_values()` y `nlargest()`; y cuatro indicadores con `groupby()`, `agg()`, tablas dinámicas y `crosstab()`:

1. Viajes por día de la semana.
2. Viajes por hora del día y concentración en horas pico (las 6 horas pico concentran el 53,7 % de los viajes).
3. Viajes en hora pico según el tipo de día.
4. Distribución del clima en las horas pico.

### Combinación y estructuración

Se unieron viajes y clima con `merge()` (`left`, `many_to_one`) por la hora del viaje, porque la pregunta analítica cruza ambos datasets. Se validaron las claves, las cantidades (21.751 viajes antes y después, ninguno perdido) y la consistencia del clima unido. Hay 317 viajes sin registro de clima, que corresponden a las 48 horas faltantes.

| Archivo en `data/processed/` | Filas × columnas | Contenido |
| --- | --- | --- |
| `trips_clean.csv` | 21.751 × 11 | Viajes limpios, con hora, día de la semana, tipo de día y marca de hora pico |
| `weather_clean.csv` | 2.160 × 3 | Clima por hora limpio y estandarizado |
| `trips_weather.csv` | 21.751 × 14 | Dataset consolidado: cada viaje con el clima de su hora |

## Cómo reproducir

Requiere Python 3.11 o superior y Git. Los comandos son para Git Bash (en macOS o Linux, la terminal normal).

```bash
git clone https://github.com/Isabel-C-Acevedo-G/encicla-clima-medellin.git
cd encicla-clima-medellin

python -m venv .venv
source .venv/Scripts/activate     # macOS/Linux: source .venv/bin/activate
python -m pip install -r requirements.txt

python scripts/generar_datos_simulados.py
```

1. Abre `notebooks/data_quality.ipynb` en VS Code, elige el kernel **.venv** y ejecuta **Run All** (diagnóstico de calidad).
2. Abre `notebooks/data_preparation.ipynb` y ejecuta **Run All**. Genera los archivos de `data/processed/`.

## Informes

- Diagnóstico de calidad: [`reports/data_quality.md`](reports/data_quality.md)
- Tabla de hallazgos: [`reports/hallazgos_calidad.csv`](reports/hallazgos_calidad.csv)
