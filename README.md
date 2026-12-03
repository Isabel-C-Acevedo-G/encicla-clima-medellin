# Demanda horaria de bicicletas y clima (Capital Bikeshare)

**Aprendiz:** Isabel Cristina Acevedo Guirales · **Ficha:** 3169901  
**Programa:** Tecnólogo en Análisis y Desarrollo de Software · SENA  
**Instructor:** Carlos Enrique Navia Torres  
**Evidencia final:** GA1-220501094-01-AA1-EV09 · etiqueta `v1.0.0`

## Descripción

Proyecto de ciencia de datos que analiza cómo la **temperatura**, la **humedad** y la **situación climática** se relacionan con la **demanda horaria** de bicicletas compartidas en Washington D.C. (Capital Bikeshare, 2011–2012), usando el [Bike Sharing Dataset de UCI](https://archive.ics.uci.edu/dataset/275/bike+sharing+dataset) (licencia CC BY 4.0).

> **Cambio de ciudad autorizado por el instructor.** El proyecto inició con EnCicla Medellín (datos simulados en EV05/EV07). Para la EV09 se adoptaron datos reales de UCI porque no hay viajes horarios abiertos de EnCicla.

## Pregunta analítica

¿Cómo se relacionan la temperatura, la humedad y las condiciones climáticas con la demanda horaria de bicicletas compartidas en Washington D.C. (2011–2012), y en qué franjas horarias y tipos de día (laboral vs fin de semana) esa relación es más fuerte?

**Tipo de análisis:** descriptivo y diagnóstico.

## Resultados (resumen)

- Correlación temperatura–demanda: **0,405**; humedad–demanda: **−0,323**.
- Lluvia/nieve ligera: **−45,5 %** de alquileres vs clima despejado.
- Horas pico laborales: media **386,8** bicicletas/hora (vs **141,7** fuera de pico).
- Perfil laboral con picos en **8 h** y **17–18 h**; fin de semana con curva diurna.

![Alquileres por hora y tipo de día](reports/figures/rentals_by_hour_daytype.png)

![Temperatura vs alquileres](reports/figures/temp_vs_rentals_scatter.png)

Informe completo: [`reports/analytical_report.md`](reports/analytical_report.md) · PDF: [`reports/analytical_report.pdf`](reports/analytical_report.pdf)  
Bitácora de prompts (IA): [`prompts.md`](prompts.md)

## Estructura del repositorio

```text
encicla-clima-medellin/
├── README.md
├── prompts.md
├── .gitignore
├── requirements.txt
├── data/
│   ├── raw/                         # hour.csv (UCI; ver instrucciones)
│   └── processed/
│       └── bike_sharing_hourly.csv  # dataset analizado en EV09
├── notebooks/
│   ├── data_quality.ipynb           # EV05 (histórico EnCicla simulado)
│   ├── data_preparation.ipynb       # EV07 (histórico EnCicla simulado)
│   └── analytical_report.ipynb      # EV09
├── reports/
│   ├── analytical_report.md
│   ├── analytical_report.pdf
│   ├── figures/                     # 5 visualizaciones EV09
│   └── data_quality.md
└── scripts/
    ├── prepare_bike_sharing.py
    ├── run_analytical_report.py
    └── export_report_pdf.py
```

## Datos

1. Descarga el zip desde UCI: https://archive.ics.uci.edu/static/public/275/bike+sharing+dataset.zip  
2. Extrae `hour.csv` (~1,1 MB) en `data/raw/hour.csv`  
   (también disponible en `C:\kit-ev09\hour.csv` si ya lo descargaste en clase).
3. Genera el procesado:

```bash
python scripts/prepare_bike_sharing.py
```

## Cómo reproducir el análisis EV09

```bash
git clone https://github.com/Isabel-C-Acevedo-G/encicla-clima-medellin.git
cd encicla-clima-medellin
git checkout v1.0.0

python -m venv .venv
# Windows PowerShell:
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt

# Colocar hour.csv en data/raw/ y luego:
python scripts/prepare_bike_sharing.py
python scripts/run_analytical_report.py
```

Abre `notebooks/analytical_report.ipynb`, selecciona el kernel `.venv` y ejecuta **Restart & Run All**.

## Actividades previas (conservadas)

- **EV05/EV06:** diagnóstico de calidad con datos simulados EnCicla.
- **EV07:** preparación de datos EnCicla en `feature/project-data-preparation`.
- Los notebooks y reportes históricos se mantienen para trazabilidad del proceso formativo.
