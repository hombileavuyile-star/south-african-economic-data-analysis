
import requests
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

COUNTRY = "ZAF"
START_YEAR = 2000
END_YEAR = 2025

INDICATORS = {
    "GDP Growth": "NY.GDP.MKTP.KD.ZG",
    "Inflation": "FP.CPI.TOTL.ZG",
    "Unemployment": "SL.UEM.TOTL.ZS",
    "Real Interest Rate": "FR.INR.RINR"
}

def get_data(name, code):
    url = (
        f"https://api.worldbank.org/v2/country/{COUNTRY}/indicator/"
        f"{code}?date={START_YEAR}:{END_YEAR}&format=json&per_page=100"
    )

    response = requests.get(url, timeout=30)
    response.raise_for_status()
    result = response.json()

    if not isinstance(result, list) or len(result) < 2 or result[1] is None:
        print(f"No data available for {name}")
        return pd.Series(dtype=float, name=name)

    values = {
        int(item["date"]): item["value"]
        for item in result[1]
        if item["value"] is not None
    }

    return pd.Series(values, name=name, dtype=float)


def main():
    print("South African Economic Data Analysis")

    data = pd.concat(
        [get_data(name, code) for name, code in INDICATORS.items()],
        axis=1
    ).sort_index()

    data.index.name = "Year"

    Path("data").mkdir(exist_ok=True)
    Path("outputs/figures").mkdir(parents=True, exist_ok=True)

    data.to_csv("data/economic_indicators.csv")
    data.describe().to_csv("outputs/descriptive_statistics.csv")

    for column in data.columns:
        series = data[column].dropna()

        if series.empty:
            continue

        plt.figure(figsize=(10, 5))
        plt.plot(series.index, series.values, marker="o")
        plt.title(f"South Africa: {column}")
        plt.xlabel("Year")
        plt.ylabel(column)
        plt.grid(True)
        plt.tight_layout()

        filename = column.lower().replace(" ", "_")
        plt.savefig(f"outputs/figures/{filename}.png")
        plt.close()

    print("Analysis completed successfully!")


if __name__ == "__main__":
    main()
