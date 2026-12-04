"""Run EV09 descriptive analysis and export figures + key metrics."""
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
    df = pd.read_csv(DATA, parse_dates=["datetime", "date"])
    assert df.shape[0] == 17379
    assert df["total_rentals"].isna().sum() == 0
    return df


def univariate(df: pd.DataFrame) -> dict:
    cnt = df["total_rentals"]
    temp = df["temp_c"]
    hum = df["humidity_pct"]
    weather_freq = df["weather"].value_counts()
    weather_pct = df["weather"].value_counts(normalize=True).mul(100).round(2)
    day_freq = df["day_type"].value_counts()
    return {
        "rows": int(df.shape[0]),
        "cols": int(df.shape[1]),
        "period": [str(df["date"].min().date()), str(df["date"].max().date())],
        "rentals": {
            "mean": round(float(cnt.mean()), 2),
            "median": round(float(cnt.median()), 2),
            "std": round(float(cnt.std()), 2),
            "min": int(cnt.min()),
            "max": int(cnt.max()),
            "q25": round(float(cnt.quantile(0.25)), 2),
            "q75": round(float(cnt.quantile(0.75)), 2),
            "total": int(cnt.sum()),
        },
        "temp_c": {
            "mean": round(float(temp.mean()), 2),
            "median": round(float(temp.median()), 2),
            "std": round(float(temp.std()), 2),
            "min": round(float(temp.min()), 2),
            "max": round(float(temp.max()), 2),
        },
        "humidity_pct": {
            "mean": round(float(hum.mean()), 2),
            "median": round(float(hum.median()), 2),
            "std": round(float(hum.std()), 2),
            "min": round(float(hum.min()), 2),
            "max": round(float(hum.max()), 2),
        },
        "weather_counts": weather_freq.to_dict(),
        "weather_pct": weather_pct.to_dict(),
        "day_type_counts": day_freq.to_dict(),
    }


def bivariate(df: pd.DataFrame) -> dict:
    by_hour = df.groupby("hour", as_index=False)["total_rentals"].mean()
    by_hour_day = (
        df.groupby(["hour", "day_type"], as_index=False)["total_rentals"].mean()
    )
    by_weather = (
        df.groupby("weather", as_index=False)["total_rentals"]
        .agg(mean="mean", median="median", n="count")
        .sort_values("mean", ascending=False)
    )
    corr_temp = float(df["temp_c"].corr(df["total_rentals"]))
    corr_hum = float(df["humidity_pct"].corr(df["total_rentals"]))
    corr_wind = float(df["windspeed"].corr(df["total_rentals"]))

    peak = df[df["is_peak_hour"] == 1]
    off = df[df["is_peak_hour"] == 0]
    working_peak = df[(df["is_workingday"] == 1) & (df["is_peak_hour"] == 1)]
    weekend = df[df["is_workingday"] == 0]

    clear_mean = float(
        df.loc[df["weather"] == "Despejado / Parcialmente nublado", "total_rentals"].mean()
    )
    rain_mean = float(
        df.loc[df["weather"] == "Lluvia / nieve ligera", "total_rentals"].mean()
    )
    heavy_mean = float(
        df.loc[df["weather"] == "Lluvia / nieve fuerte", "total_rentals"].mean()
    )

    # Temperature bins for interpretation
    df = df.copy()
    df["temp_bin"] = pd.cut(
        df["temp_c"],
        bins=[-0.1, 10, 20, 30, 50],
        labels=["<=10 C", "10-20 C", "20-30 C", ">30 C"],
    )
    by_temp_bin = (
        df.groupby("temp_bin", observed=True)["total_rentals"]
        .mean()
        .round(2)
        .to_dict()
    )

    top_hours = by_hour.sort_values("total_rentals", ascending=False).head(3)
    return {
        "corr_temp_rentals": round(corr_temp, 3),
        "corr_humidity_rentals": round(corr_hum, 3),
        "corr_wind_rentals": round(corr_wind, 3),
        "mean_by_weather": {
            row.weather: {
                "mean": round(float(row.mean), 2),
                "median": round(float(row.median), 2),
                "n": int(row.n),
            }
            for row in by_weather.itertuples(index=False)
        },
        "clear_vs_light_rain_drop_pct": round(
            (1 - rain_mean / clear_mean) * 100, 1
        ),
        "clear_vs_heavy_rain_drop_pct": round(
            (1 - heavy_mean / clear_mean) * 100, 1
        ),
        "peak_mean": round(float(peak["total_rentals"].mean()), 2),
        "offpeak_mean": round(float(off["total_rentals"].mean()), 2),
        "working_peak_mean": round(float(working_peak["total_rentals"].mean()), 2),
        "weekend_mean": round(float(weekend["total_rentals"].mean()), 2),
        "top_hours": [
            {"hour": int(r.hour), "mean": round(float(r.total_rentals), 2)}
            for r in top_hours.itertuples(index=False)
        ],
        "mean_by_temp_bin": {str(k): v for k, v in by_temp_bin.items()},
        "corr_temp_working_peak": round(
            float(working_peak["temp_c"].corr(working_peak["total_rentals"])), 3
        ),
        "corr_temp_weekend": round(
            float(weekend["temp_c"].corr(weekend["total_rentals"])), 3
        ),
        "by_hour": by_hour.to_dict(orient="list"),
        "by_hour_day": by_hour_day.to_dict(orient="list"),
    }


def save_figures(df: pd.DataFrame) -> list[str]:
    paths: list[str] = []

    # 1) Histogram - quantitative continuous-ish count distribution
    fig, ax = plt.subplots()
    ax.hist(df["total_rentals"], bins=40, color="#1f77b4", edgecolor="white")
    ax.set_title("Distribucion de alquileres horarios de bicicletas")
    ax.set_xlabel("Alquileres totales por hora (bicicletas)")
    ax.set_ylabel("Frecuencia (horas)")
    p = FIG / "rentals_histogram.png"
    fig.tight_layout()
    fig.savefig(p, dpi=150)
    plt.close(fig)
    paths.append(str(p.relative_to(ROOT)))

    # 2) Line - demand by hour and day type
    by_hour_day = (
        df.groupby(["hour", "day_type"], as_index=False)["total_rentals"].mean()
    )
    fig, ax = plt.subplots()
    for label, g in by_hour_day.groupby("day_type"):
        ax.plot(g["hour"], g["total_rentals"], marker="o", label=label)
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

    # 3) Bar - weather categories
    order = [
        "Despejado / Parcialmente nublado",
        "Niebla / Nublado",
        "Lluvia / nieve ligera",
        "Lluvia / nieve fuerte",
    ]
    by_weather = (
        df.groupby("weather")["total_rentals"].mean().reindex(order)
    )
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

    # 4) Scatter - temperature vs rentals
    sample = df.sample(n=3000, random_state=42)
    fig, ax = plt.subplots()
    ax.scatter(
        sample["temp_c"],
        sample["total_rentals"],
        alpha=0.25,
        s=12,
        c="#ff7f0e",
    )
    ax.set_title("Temperatura vs alquileres horarios (muestra de 3.000 horas)")
    ax.set_xlabel("Temperatura (°C)")
    ax.set_ylabel("Alquileres totales (bicicletas/hora)")
    p = FIG / "temp_vs_rentals_scatter.png"
    fig.tight_layout()
    fig.savefig(p, dpi=150)
    plt.close(fig)
    paths.append(str(p.relative_to(ROOT)))

    # 5) Boxplot - humidity impact via weather or humidity bins
    df = df.copy()
    df["humidity_bin"] = pd.cut(
        df["humidity_pct"],
        bins=[-0.1, 40, 60, 80, 100],
        labels=["Baja (<=40%)", "Media (40-60%)", "Alta (60-80%)", "Muy alta (>80%)"],
    )
    fig, ax = plt.subplots()
    sns.boxplot(
        data=df,
        x="humidity_bin",
        y="total_rentals",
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
    payload = {"univariate": uni, "bivariate": bi, "figures": figs}
    METRICS.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(payload, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
