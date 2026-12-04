"""Export a readable PDF summary of the analytical report."""
from pathlib import Path

from fpdf import FPDF

ROOT = Path(__file__).resolve().parents[1]
PDF = ROOT / "reports" / "analytical_report.pdf"


class ReportPDF(FPDF):
    def footer(self) -> None:
        self.set_y(-15)
        self.set_font("Helvetica", "I", 8)
        self.cell(0, 10, f"Page {self.page_no()}", align="C")


def clean(text: str) -> str:
    replacements = {
        "\u2014": "-",
        "\u2013": "-",
        "\u201c": '"',
        "\u201d": '"',
        "\u2018": "'",
        "\u2019": "'",
        "\u2248": "~",
        "\u00d7": "x",
        "\u2265": ">=",
        "\u2264": "<=",
        "\u00b0": " deg ",
        "\u00b7": "-",
        "\u00e1": "a",
        "\u00e9": "e",
        "\u00ed": "i",
        "\u00f3": "o",
        "\u00fa": "u",
        "\u00f1": "n",
        "\u00c1": "A",
        "\u00c9": "E",
        "\u00cd": "I",
        "\u00d3": "O",
        "\u00da": "U",
        "\u00d1": "N",
        "\u00fc": "u",
        "\u00bf": "",
        "\u00a1": "",
        "\u2212": "-",
    }
    for a, b in replacements.items():
        text = text.replace(a, b)
    return text


SECTIONS = [
    (
        "Informe analitico EV09",
        "Proyecto: Demanda horaria de bicicletas compartidas y clima (Capital Bikeshare, Washington D.C.)\n"
        "Aprendiz: Isabel Cristina Acevedo Guirales\n"
        "Ficha: 3169901\n"
        "Instructor: Carlos Enrique Navia Torres\n"
        "Codigo: GA1-220501094-01-AA1-EV09\n"
        "Fecha: 3 de diciembre de 2026",
    ),
    (
        "1. Resumen ejecutivo",
        "Pregunta: como se relacionan temperatura, humedad y clima con la demanda horaria, "
        "y en que franjas/tipos de dia esa relacion es mas fuerte.\n\n"
        "Respuesta: la demanda crece con la temperatura (corr 0.405) y baja con la humedad "
        "(-0.323) y con clima adverso (hasta -45.5% vs cielo despejado). En dias laborales "
        "hay picos a las 8h y 17-18h; en fin de semana la curva es diurna. Media en pico "
        "laboral: 386.75 bicicletas/hora.",
    ),
    (
        "2. Contexto y pregunta",
        "El proyecto inicio con EnCicla Medellin (datos simulados). El instructor autorizo "
        "cambiar a datos reales UCI Bike Sharing (Washington D.C., 2011-2012, CC BY 4.0).\n"
        "Tipo de analisis: descriptivo y diagnostico.\n"
        "Subpreguntas: distribucion de demanda; perfil por tipo de dia; relacion temperatura; "
        "humedad/clima; segmentos pico vs resto.",
    ),
    (
        "3. Datos",
        "Fuente: UCI Bike Sharing Dataset (hour.csv), 17379 horas, 2011-01-01 a 2012-12-31, "
        "sin faltantes.\n"
        "Procesado: data/processed/bike_sharing_hourly.csv (17379 x 19).\n"
        "Variables clave: hour, day_type, weather, temp_c, humidity_pct, total_rentals, "
        "is_peak_hour, is_workingday.",
    ),
    (
        "4. Metodologia",
        "Python, Pandas, Matplotlib y Seaborn. Univariado con describe/value_counts; "
        "bivariado con groupby, correlaciones y 5 figuras (histograma, lineas, barras, "
        "dispersion, boxplot). IA (Cursor/Composer) documentada en prompts.md; cifras "
        "verificadas en codigo.",
    ),
    (
        "5. Resultados",
        "Univariado: media alquileres 189.46; mediana 142; std 181.39; total 3,292,679.\n"
        "Temperatura media 20.38 C; humedad media 62.72%.\n"
        "Clima: Despejado 65.67%; Niebla/nublado 26.15%; Lluvia/nieve ligera 8.17%; Fuerte 0.02% (n=3).\n\n"
        "Bivariado:\n"
        "- Top horas: 17h (461.45), 18h (425.51), 8h (359.01).\n"
        "- Medias por clima: Despejado 204.87; Niebla 175.17; Lluvia ligera 111.58; Fuerte 74.33.\n"
        "- corr temp=0.405; humidity=-0.323; wind=0.093.\n"
        "- Pico 331.65 vs fuera de pico 141.71; pico laboral 386.75.\n"
        "- corr temp en fin de semana 0.515; en pico laboral 0.461.\n\n"
        "Figuras en reports/figures/: rentals_histogram.png, rentals_by_hour_daytype.png, "
        "rentals_by_weather.png, temp_vs_rentals_scatter.png, rentals_by_humidity_boxplot.png.",
    ),
    (
        "6. Hallazgos y respuesta",
        "1) Doble pico laboral (8h y 17-18h).\n"
        "2) Clima adverso reduce demanda (-45.5% lluvia ligera vs despejado).\n"
        "3) Temperatura estimula el uso (corr 0.405; medias crecientes por bin).\n"
        "4) Humedad alta desalienta el uso (corr -0.323).",
    ),
    (
        "7. Recomendaciones",
        "1) Rebalanceo anticipado en picos laborales 7-9 y 16-18.\n"
        "2) Protocolo operativo ante lluvia/pronostico adverso.\n"
        "3) Aprovechar ventanas >20 C con buen clima para capacidad y promocion.\n"
        "4) Tablero horario x clima con alertas.",
    ),
    (
        "8. Limitaciones y proximos pasos",
        "Dataset de Washington D.C. (no Medellin); agregacion horaria; lluvia/nieve fuerte n=3; "
        "sin prueba de hipotesis formal. Proximo: modelo predictivo y replica si aparecen "
        "datos reales de EnCicla.",
    ),
    (
        "9. Referencias (APA 7)",
        "Fanaee-T, H., & Gama, J. (2013). Bike Sharing Dataset [Data set]. UCI Machine Learning Repository. https://doi.org/10.24432/C5W894\n\n"
        "Hunter, J. D. (2007). Matplotlib: A 2D graphics environment. Computing in Science & Engineering, 9(3), 90-95.\n\n"
        "McKinney, W. (2022). Python for data analysis (3rd ed.). O'Reilly Media.\n\n"
        "OpenAI / Cursor. (2026). Cursor (Composer) [Large language model]. https://cursor.com\n\n"
        "Waskom, M. L. (2021). seaborn: Statistical data visualization. Journal of Open Source Software, 6(60), 3021.",
    ),
]


def main() -> None:
    pdf = ReportPDF(format="A4")
    pdf.set_auto_page_break(auto=True, margin=18)
    pdf.set_left_margin(18)
    pdf.set_right_margin(18)
    pdf.add_page()
    for title, body in SECTIONS:
        pdf.set_font("Helvetica", "B", 13)
        pdf.multi_cell(0, 8, clean(title))
        pdf.ln(1)
        pdf.set_font("Helvetica", size=11)
        pdf.multi_cell(0, 6, clean(body))
        pdf.ln(4)
    pdf.output(str(PDF))
    print(f"wrote {PDF} ({PDF.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
