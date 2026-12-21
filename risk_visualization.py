
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parent

INPUT_PATH = ROOT / "outputs" / "species_risk_report.csv"
OUTPUT_DIR = ROOT / "outputs"


def main():

    print("\nWildlife Conservation Risk Visualization")
    print("----------------------------------------")

    if not INPUT_PATH.exists():
        raise FileNotFoundError(
            "species_risk_report.csv not found. "
            "Run identify_risk.py first."
        )

    data = pd.read_csv(INPUT_PATH)

    risk_counts = (
        data["Risk Flag"]
        .value_counts()
        .reindex(
            [
                "High Decline",
                "Moderate Decline",
                "Relatively Stable",
                "Increasing"
            ],
            fill_value=0
        )
    )

    OUTPUT_DIR.mkdir(exist_ok=True)

    # Create bar chart.
    plt.figure(figsize=(10, 6))

    bars = plt.bar(
        risk_counts.index,
        risk_counts.values
    )

    plt.title("Wildlife Conservation Risk Analysis")
    plt.xlabel("Population Trend Category")
    plt.ylabel("Number of Species")
    plt.xticks(rotation=15)
    plt.grid(axis="y", alpha=0.3)

    # Display values above each bar.
    for bar in bars:
        height = bar.get_height()

        plt.text(
            bar.get_x() + bar.get_width() / 2,
            height,
            str(int(height)),
            ha="center",
            va="bottom"
        )

    plt.tight_layout()

    chart_path = OUTPUT_DIR / "species_risk_chart.png"

    plt.savefig(
        chart_path,
        dpi=150,
        bbox_inches="tight"
    )

    plt.close()

    # Create pie chart.
    plt.figure(figsize=(8, 8))

    plt.pie(
        risk_counts.values,
        labels=risk_counts.index,
        autopct="%1.1f%%",
        startangle=90
    )

    plt.title("Distribution of Wildlife Population Trends")

    plt.tight_layout()

    pie_path = OUTPUT_DIR / "species_risk_pie_chart.png"

    plt.savefig(
        pie_path,
        dpi=150,
        bbox_inches="tight"
    )

    plt.close()

    print("\nSpecies Risk Summary:")
    print(risk_counts)

    print(f"\nBar chart saved: {chart_path}")
    print(f"Pie chart saved: {pie_path}")

    print("\nVisualization completed successfully!")


if __name__ == "__main__":
    main()
