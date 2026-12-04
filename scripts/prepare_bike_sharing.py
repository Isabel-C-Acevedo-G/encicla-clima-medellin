"""Prepare UCI Bike Sharing hour.csv for EV09 analytical report."""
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
            "datetime": pd.to_datetime(df["dteday"]) + pd.to_timedelta(df["hr"], unit="h"),
            "date": pd.to_datetime(df["dteday"]),
            "year": df["yr"].map({0: 2011, 1: 2012}).astype("int64"),
            "month": df["mnth"].astype("int64"),
            "hour": df["hr"].astype("int64"),
            "season": df["season"].map(SEASON_MAP),
            "weekday": df["weekday"].map(WEEKDAY_MAP),
            "is_holiday": df["holiday"].astype("int64"),
            "is_workingday": df["workingday"].astype("int64"),
            "day_type": df["workingday"].map({1: "Dia laboral", 0: "Fin de semana / festivo"}),
            "weather": df["weathersit"].map(WEATHER_MAP),
            "temp_c": (df["temp"] * 41).round(2),
            "feels_like_c": (df["atemp"] * 50).round(2),
            "humidity_pct": (df["hum"] * 100).round(1),
            "windspeed": (df["windspeed"] * 67).round(2),
            "casual": df["casual"].astype("int64"),
            "registered": df["registered"].astype("int64"),
            "total_rentals": df["cnt"].astype("int64"),
        }
    )
    out["is_peak_hour"] = out["hour"].isin([7, 8, 9, 16, 17, 18]).astype("int64")
    out.to_csv(OUT, index=False)
    print(f"Wrote {OUT} -> {out.shape[0]} rows x {out.shape[1]} cols")


if __name__ == "__main__":
    main()
