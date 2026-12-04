"""Prepara hour.csv (UCI Bike Sharing) para el informe analitico EV09."""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw" / "hour.csv"
OUT = ROOT / "data" / "processed" / "bike_sharing_hourly.csv"

WEATHER_MAP = {
    1: "Despejado / Parcialmente nublado",
    2: "Niebla / Nublado",
    3: "Lluvia / nieve ligera",
    4: "Lluvia / nieve fuerte",
}
SEASON_MAP = {1: "Primavera", 2: "Verano", 3: "Otono", 4: "Invierno"}
WEEKDAY_MAP = {
    0: "Domingo",
    1: "Lunes",
    2: "Martes",
    3: "Miercoles",
    4: "Jueves",
    5: "Viernes",
    6: "Sabado",
}


def main() -> None:
    df = pd.read_csv(RAW)
    assert df.shape[0] == 17379, df.shape
    assert df.isna().sum().sum() == 0

    out = pd.DataFrame(
        {
            "fecha_hora": pd.to_datetime(df["dteday"])
            + pd.to_timedelta(df["hr"], unit="h"),
            "fecha": pd.to_datetime(df["dteday"]),
            "anio": df["yr"].map({0: 2011, 1: 2012}).astype("int64"),
            "mes": df["mnth"].astype("int64"),
            "hora": df["hr"].astype("int64"),
            "estacion": df["season"].map(SEASON_MAP),
            "dia_semana": df["weekday"].map(WEEKDAY_MAP),
            "es_festivo": df["holiday"].astype("int64"),
            "es_dia_laboral": df["workingday"].astype("int64"),
            "tipo_dia": df["workingday"].map(
                {1: "Dia laboral", 0: "Fin de semana / festivo"}
            ),
            "clima": df["weathersit"].map(WEATHER_MAP),
            "temperatura_c": (df["temp"] * 41).round(2),
            "sensacion_termica_c": (df["atemp"] * 50).round(2),
            "humedad_pct": (df["hum"] * 100).round(1),
            "velocidad_viento": (df["windspeed"] * 67).round(2),
            "usuarios_casuales": df["casual"].astype("int64"),
            "usuarios_registrados": df["registered"].astype("int64"),
            "alquileres_totales": df["cnt"].astype("int64"),
        }
    )
    out["es_hora_pico"] = out["hora"].isin([7, 8, 9, 16, 17, 18]).astype("int64")
    out.to_csv(OUT, index=False)
    print(f"Escrito {OUT} -> {out.shape[0]} filas x {out.shape[1]} columnas")


if __name__ == "__main__":
    main()
