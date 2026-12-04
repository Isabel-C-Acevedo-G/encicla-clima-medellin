"""Ejecuta el analisis descriptivo EV09 y exporta figuras + metricas."""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed" / "bike_sharing_hourly.csv"
FIG = ROOT / "reports" / "figures"
METRICS = ROOT / "reports" / "analysis_metrics.json"

FIG.mkdir(parents=True, exist_ok=True)
sns.set_theme(style="whitegrid", context="talk")
plt.rcParams["figure.figsize"] = (10, 5)
plt.rcParams["axes.titlesize"] = 14
plt.rcParams["axes.labelsize"] = 11


def load() -> pd.DataFrame:
    df = pd.read_csv(DATA, parse_dates=["fecha_hora", "fecha"])
    assert df.shape[0] == 17379
    assert df["alquileres_totales"].isna().sum() == 0
    return df


def univariate(df: pd.DataFrame) -> dict:
    cnt = df["alquileres_totales"]
    temp = df["temperatura_c"]
    hum = df["humedad_pct"]
    weather_freq = df["clima"].value_counts()
    weather_pct = df["clima"].value_counts(normalize=True).mul(100).round(2)
    day_freq = df["tipo_dia"].value_counts()
    return {
        "filas": int(df.shape[0]),
        "columnas": int(df.shape[1]),
        "periodo": [str(df["fecha"].min().date()), str(df["fecha"].max().date())],
        "alquileres": {
            "media": round(float(cnt.mean()), 2),
            "mediana": round(float(cnt.median()), 2),
            "desv_est": round(float(cnt.std()), 2),
            "min": int(cnt.min()),
            "max": int(cnt.max()),
            "q25": round(float(cnt.quantile(0.25)), 2),
            "q75": round(float(cnt.quantile(0.75)), 2),
            "total": int(cnt.sum()),
        },
        "temperatura_c": {
            "media": round(float(temp.mean()), 2),
            "mediana": round(float(temp.median()), 2),
            "desv_est": round(float(temp.std()), 2),
            "min": round(float(temp.min()), 2),
            "max": round(float(temp.max()), 2),
        },
        "humedad_pct": {
            "media": round(float(hum.mean()), 2),
            "mediana": round(float(hum.median()), 2),
            "desv_est": round(float(hum.std()), 2),
            "min": round(float(hum.min()), 2),
            "max": round(float(hum.max()), 2),
        },
        "conteos_clima": weather_freq.to_dict(),
        "porcentajes_clima": weather_pct.to_dict(),
        "conteos_tipo_dia": day_freq.to_dict(),
    }


def bivariate(df: pd.DataFrame) -> dict:
    by_hour = df.groupby("hora", as_index=False)["alquileres_totales"].mean()
    by_hour_day = df.groupby(["hora", "tipo_dia"], as_index=False)[
        "alquileres_totales"
    ].mean()
    by_weather = (
        df.groupby("clima", as_index=False)["alquileres_totales"]
        .agg(media="mean", mediana="median", n="count")
        .sort_values("media", ascending=False)
    )
    corr_temp = float(df["temperatura_c"].corr(df["alquileres_totales"]))
    corr_hum = float(df["humedad_pct"].corr(df["alquileres_totales"]))
    corr_wind = float(df["velocidad_viento"].corr(df["alquileres_totales"]))

    peak = df[df["es_hora_pico"] == 1]
    off = df[df["es_hora_pico"] == 0]
    working_peak = df[(df["es_dia_laboral"] == 1) & (df["es_hora_pico"] == 1)]
    weekend = df[df["es_dia_laboral"] == 0]

    clear_mean = float(
        df.loc[
            df["clima"] == "Despejado / Parcialmente nublado", "alquileres_totales"
        ].mean()
    )
    rain_mean = float(
        df.loc[df["clima"] == "Lluvia / nieve ligera", "alquileres_totales"].mean()
    )
    heavy_mean = float(
        df.loc[df["clima"] == "Lluvia / nieve fuerte", "alquileres_totales"].mean()
    )

    df = df.copy()
    df["rango_temp"] = pd.cut(
        df["temperatura_c"],
        bins=[-0.1, 10, 20, 30, 50],
        labels=["<=10 C", "10-20 C", "20-30 C", ">30 C"],
    )
    by_temp_bin = (
        df.groupby("rango_temp", observed=True)["alquileres_totales"]
        .mean()
        .round(2)
        .to_dict()
    )

    top_hours = by_hour.sort_values("alquileres_totales", ascending=False).head(3)
    return {
        "corr_temp_alquileres": round(corr_temp, 3),
        "corr_humedad_alquileres": round(corr_hum, 3),
        "corr_viento_alquileres": round(corr_wind, 3),
        "media_por_clima": {
            row.clima: {
                "media": round(float(row.media), 2),
                "mediana": round(float(row.mediana), 2),
                "n": int(row.n),
            }
            for row in by_weather.itertuples(index=False)
        },
        "caida_pct_lluvia_ligera_vs_despejado": round(
            (1 - rain_mean / clear_mean) * 100, 1
        ),
        "caida_pct_lluvia_fuerte_vs_despejado": round(
            (1 - heavy_mean / clear_mean) * 100, 1
        ),
        "media_pico": round(float(peak["alquileres_totales"].mean()), 2),
        "media_fuera_pico": round(float(off["alquileres_totales"].mean()), 2),
        "media_pico_laboral": round(
            float(working_peak["alquileres_totales"].mean()), 2
        ),
        "media_fin_semana": round(float(weekend["alquileres_totales"].mean()), 2),
        "horas_top": [
            {"hora": int(r.hora), "media": round(float(r.alquileres_totales), 2)}
            for r in top_hours.itertuples(index=False)
        ],
        "media_por_rango_temp": {str(k): v for k, v in by_temp_bin.items()},
        "corr_temp_pico_laboral": round(
            float(
                working_peak["temperatura_c"].corr(
                    working_peak["alquileres_totales"]
                )
            ),
            3,
        ),
        "corr_temp_fin_semana": round(
            float(weekend["temperatura_c"].corr(weekend["alquileres_totales"])),
            3,
        ),
        "por_hora": by_hour.to_dict(orient="list"),
        "por_hora_tipo_dia": by_hour_day.to_dict(orient="list"),
    }


def save_figures(df: pd.DataFrame) -> list[str]:
    paths: list[str] = []

    fig, ax = plt.subplots()
    ax.hist(df["alquileres_totales"], bins=40, color="#1f77b4", edgecolor="white")
    ax.set_title("Distribucion de alquileres horarios de bicicletas")
    ax.set_xlabel("Alquileres totales por hora (bicicletas)")
    ax.set_ylabel("Frecuencia (horas)")
    p = FIG / "rentals_histogram.png"
    fig.tight_layout()
    fig.savefig(p, dpi=150)
    plt.close(fig)
    paths.append(str(p.relative_to(ROOT)))

    by_hour_day = df.groupby(["hora", "tipo_dia"], as_index=False)[
        "alquileres_totales"
    ].mean()
    fig, ax = plt.subplots()
    for label, g in by_hour_day.groupby("tipo_dia"):
        ax.plot(g["hora"], g["alquileres_totales"], marker="o", label=label)
    ax.set_title("Alquileres promedio por hora y tipo de dia")
    ax.set_xlabel("Hora del dia (0-23)")
    ax.set_ylabel("Alquileres promedio (bicicletas/hora)")
    ax.set_xticks(range(0, 24, 2))
    ax.legend(title="Tipo de dia")
    p = FIG / "rentals_by_hour_daytype.png"
    fig.tight_layout()
    fig.savefig(p, dpi=150)
    plt.close(fig)
    paths.append(str(p.relative_to(ROOT)))

    order = [
        "Despejado / Parcialmente nublado",
        "Niebla / Nublado",
        "Lluvia / nieve ligera",
        "Lluvia / nieve fuerte",
    ]
    by_weather = df.groupby("clima")["alquileres_totales"].mean().reindex(order)
    fig, ax = plt.subplots()
    ax.bar(range(len(by_weather)), by_weather.values, color="#2ca02c")
    ax.set_xticks(range(len(by_weather)))
    ax.set_xticklabels(
        ["Despejado", "Niebla/\nnublado", "Lluvia/nieve\nligera", "Lluvia/nieve\nfuerte"],
        rotation=0,
    )
    ax.set_title("Alquileres promedio por situacion climatica")
    ax.set_xlabel("Situacion climatica")
    ax.set_ylabel("Alquileres promedio (bicicletas/hora)")
    p = FIG / "rentals_by_weather.png"
    fig.tight_layout()
    fig.savefig(p, dpi=150)
    plt.close(fig)
    paths.append(str(p.relative_to(ROOT)))

    sample = df.sample(n=3000, random_state=42)
    fig, ax = plt.subplots()
    ax.scatter(
        sample["temperatura_c"],
        sample["alquileres_totales"],
        alpha=0.25,
        s=12,
        c="#ff7f0e",
    )
    ax.set_title("Temperatura vs alquileres horarios (muestra de 3.000 horas)")
    ax.set_xlabel("Temperatura (C)")
    ax.set_ylabel("Alquileres totales (bicicletas/hora)")
    p = FIG / "temp_vs_rentals_scatter.png"
    fig.tight_layout()
    fig.savefig(p, dpi=150)
    plt.close(fig)
    paths.append(str(p.relative_to(ROOT)))

    df = df.copy()
    df["rango_humedad"] = pd.cut(
        df["humedad_pct"],
        bins=[-0.1, 40, 60, 80, 100],
        labels=["Baja (<=40%)", "Media (40-60%)", "Alta (60-80%)", "Muy alta (>80%)"],
    )
    fig, ax = plt.subplots()
    sns.boxplot(
        data=df,
        x="rango_humedad",
        y="alquileres_totales",
        ax=ax,
        color="#9467bd",
    )
    ax.set_title("Alquileres horarios segun rango de humedad")
    ax.set_xlabel("Rango de humedad (%)")
    ax.set_ylabel("Alquileres totales (bicicletas/hora)")
    plt.xticks(rotation=15)
    p = FIG / "rentals_by_humidity_boxplot.png"
    fig.tight_layout()
    fig.savefig(p, dpi=150)
    plt.close(fig)
    paths.append(str(p.relative_to(ROOT)))

    return paths


def main() -> None:
    df = load()
    uni = univariate(df)
    bi = bivariate(df)
    figs = save_figures(df)
    payload = {"univariado": uni, "bivariado": bi, "figuras": figs}
    METRICS.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(payload, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
