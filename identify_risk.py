
import argparse
import re
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parent

DATA_PATH = ROOT / "data" / "LPD_2026.1_public.csv"
OUTPUT_DIR = ROOT / "outputs"

COUNT_UNITS = {
    "number of individuals",
    "individuals",
    "number of individual",
    "individual"
}


def load_wildlife_data(path):

    data = pd.read_csv(path, encoding="cp1252")

    year_columns = [
        col for col in data.columns
        if re.fullmatch(r"\d{4}", str(col))
    ]

    data["Units"] = (
        data["Units"].astype(str).str.strip().str.lower()
    )

    data = data[data["Units"].isin(COUNT_UNITS)].copy()

    if data.empty:
        raise ValueError("No individual-count records found.")

    data["species"] = data["Binomial"]

    data = data.melt(
        id_vars=["species"],
        value_vars=year_columns,
        var_name="year",
        value_name="population"
    )

    data["year"] = pd.to_numeric(
        data["year"], errors="coerce"
    )

    data["population"] = pd.to_numeric(
        data["population"], errors="coerce"
    )

    data = data.dropna(
        subset=["species", "year", "population"]
    )

    data = data[data["population"] > 0].copy()

    return data


def identify_risk(data):

    results = []

    for species, group in data.groupby("species"):

        trend = (
            group.groupby("year")["population"]
            .mean()
            .sort_index()
        )

        if len(trend) < 2:
            continue

        first_population = trend.iloc[0]
        latest_population = trend.iloc[-1]

        percentage_change = (
            (latest_population - first_population)
            / first_population
        ) * 100

        if percentage_change <= -30:
            risk = "High Decline"

        elif percentage_change < -10:
            risk = "Moderate Decline"

        elif percentage_change <= 10:
            risk = "Relatively Stable"

        else:
            risk = "Increasing"

        results.append({
            "Species": species,
            "First Recorded Year": int(trend.index[0]),
            "Latest Recorded Year": int(trend.index[-1]),
            "First Recorded Population": round(first_population, 2),
            "Latest Recorded Population": round(latest_population, 2),
            "Population Change (%)": round(percentage_change, 2),
            "Risk Flag": risk
        })

    return pd.DataFrame(results)


def main():

    parser = argparse.ArgumentParser(
        description="Identify potentially declining wildlife species."
    )

    parser.add_argument(
        "--data",
        default=str(DATA_PATH),
        help="Path to the Living Planet Database CSV"
    )

    args = parser.parse_args()

    print("\nWildlife Conservation Risk Analysis")
    print("-----------------------------------")

    data = load_wildlife_data(args.data)

    results = identify_risk(data)

    if results.empty:
        raise ValueError(
            "Not enough historical observations to analyse species."
        )

    OUTPUT_DIR.mkdir(exist_ok=True)

    output_path = OUTPUT_DIR / "species_risk_report.csv"

    results = results.sort_values(
        "Population Change (%)"
    )

    results.to_csv(output_path, index=False)

    print(f"Species analysed: {len(results)}")

    print("\nRisk Flag Summary:")
    print(results["Risk Flag"].value_counts())

    print(f"\nReport saved to: {output_path}")


if __name__ == "__main__":
    main()
