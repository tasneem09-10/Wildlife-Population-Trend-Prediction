
import argparse
import re
from pathlib import Path

import joblib
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from sklearn.compose import ColumnTransformer
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler


ROOT = Path(__file__).resolve().parent
DATA_PATH = ROOT / "data" / "wildlife_population_sample.csv"
OUTPUT_DIR = ROOT / "outputs"

COUNT_UNITS = {
    "number of individuals",
    "individuals",
    "number of individual",
    "individual"
}


def load_data(path):
    data = pd.read_csv(path, encoding="cp1252")

    sample_columns = {
        "species", "country", "year", "population",
        "habitat_loss_index", "temperature_anomaly_c",
        "protected_area_pct"
    }

    if sample_columns.issubset(data.columns):
        data = data.dropna(subset=list(sample_columns)).copy()

        features = [
            "species",
            "country",
            "year",
            "habitat_loss_index",
            "temperature_anomaly_c",
            "protected_area_pct"
        ]

        return data, features, "sample"

    if {"Binomial", "Country", "Units"}.issubset(data.columns):

        year_columns = [
            col for col in data.columns
            if re.fullmatch(r"\d{4}", str(col))
        ]

        data["Units"] = (
            data["Units"].astype(str).str.strip().str.lower()
        )

        # Keep only individual-count measurement categories.
        data = data[data["Units"].isin(COUNT_UNITS)].copy()

        if data.empty:
            raise ValueError(
                "No matching individual-count records found."
            )

        data["species"] = data["Binomial"]
        data["country"] = data["Country"]
        data["location"] = data["Location"].fillna("Unknown")
        data["animal_class"] = data["Class"].fillna("Unknown")

        data = data.melt(
            id_vars=[
                "species",
                "country",
                "location",
                "animal_class"
            ],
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
            subset=[
                "species",
                "country",
                "year",
                "population"
            ]
        )

        data = data[data["population"] > 0].copy()

        features = [
            "species",
            "country",
            "location",
            "animal_class",
            "year"
        ]

        return data, features, "lpd"

    raise ValueError("Unrecognised dataset format.")


def main():

    parser = argparse.ArgumentParser(
        description="Train a wildlife population trend model."
    )

    parser.add_argument(
        "--data",
        default=str(DATA_PATH),
        help="Path to the wildlife CSV dataset"
    )

    args = parser.parse_args()

    data, features, dataset_type = load_data(args.data)

    if len(data) < 10:
        raise ValueError(
            "At least 10 valid observations are required."
        )

    categorical = [
        col for col in features
        if col != "year"
    ]

    preprocessor = ColumnTransformer([
        (
            "category",
            OneHotEncoder(handle_unknown="ignore"),
            categorical
        ),
        (
            "numeric",
            StandardScaler(),
            ["year"]
        )
    ])

    model = Pipeline([
        ("preprocessor", preprocessor),
        ("regressor", LinearRegression())
    ])

    # Split the dataset into training and testing data.
    if dataset_type == "lpd":

        train_data = data[data["year"] <= 2015]
        test_data = data[data["year"] >= 2016]

        if len(train_data) < 10 or len(test_data) < 10:
            raise ValueError(
                "Not enough observations before 2016 "
                "or from 2016 onward."
            )

        X_train = train_data[features]
        X_test = test_data[features]

        y_train = train_data["population"]
        y_test = test_data["population"]

    else:

        X_train, X_test, y_train, y_test = train_test_split(
            data[features],
            data["population"],
            test_size=0.2,
            random_state=42
        )

    # Train on log-transformed population values.
    model.fit(X_train, np.log1p(y_train))

    predictions = np.expm1(model.predict(X_test))
    predictions = np.maximum(predictions, 0)

    OUTPUT_DIR.mkdir(exist_ok=True)

    suffix = (
        "lpd" if dataset_type == "lpd"
        else "sample"
    )

    # Save trained model.
    model_path = (
        OUTPUT_DIR / f"wildlife_{suffix}_model.joblib"
    )

    joblib.dump(model, model_path)

    # Display model evaluation.
    print("\nWildlife Population Trend Prediction")
    print("------------------------------------")
    print(f"Dataset type: {dataset_type}")
    print(f"Total observations: {len(data)}")
    print(f"Training observations: {len(X_train)}")
    print(f"Testing observations: {len(X_test)}")

    if dataset_type == "lpd":
        print("Training years: 1950–2015")
        print("Testing years: 2016–2022")

    print(
        f"MAE: {mean_absolute_error(y_test, predictions):.2f}"
    )

    print(
        "RMSE: "
        f"{mean_squared_error(y_test, predictions) ** 0.5:.2f}"
    )

    print(
        f"R-squared: {r2_score(y_test, predictions):.3f}"
    )

    # Save actual vs predicted results.
    comparison = pd.DataFrame({
        "Actual": y_test.values,
        "Predicted": predictions
    })

    if dataset_type == "lpd":
        comparison["Year"] = X_test["year"].values

    comparison.to_csv(
        OUTPUT_DIR / f"actual_vs_predicted_{suffix}.csv",
        index=False
    )

    # Actual vs predicted graph.
    plt.figure(figsize=(8, 5))

    plt.scatter(
        y_test,
        predictions,
        alpha=0.5
    )

    plt.xlabel("Actual population")
    plt.ylabel("Predicted population")
    plt.title(f"Actual vs Predicted ({dataset_type})")

    plt.tight_layout()

    plt.savefig(
        OUTPUT_DIR / f"actual_vs_predicted_{suffix}.png",
        dpi=150
    )

    plt.close()

    # Individual species population trend graph.
    if dataset_type == "lpd":

        species_counts = data["species"].value_counts()

        # Select 10 species with the most observations.
        top_species = species_counts.head(10).index

        trend_data = data[
            data["species"].isin(top_species)
        ]

        plt.figure(figsize=(12, 7))

        for species, group in trend_data.groupby("species"):

            trend = group.groupby("year")["population"].mean()

            plt.plot(
                trend.index,
                trend.values,
                marker="o",
                markersize=3,
                label=species
            )

        plt.legend(
            title="Animal Species",
            bbox_to_anchor=(1.05, 1),
            loc="upper left",
            fontsize=8
        )

    else:

        trend = data.groupby(
            "year",
            as_index=False
        )["population"].mean()

        plt.figure(figsize=(9, 5))

        plt.plot(
            trend["year"],
            trend["population"],
            marker="o"
        )

    plt.xlabel("Year")
    plt.ylabel("Mean recorded individual count")

    plt.title(
        f"Wildlife Population Trends ({dataset_type})"
    )

    plt.grid(alpha=0.25)
    plt.tight_layout()

    plt.savefig(
        OUTPUT_DIR / f"population_trend_{suffix}.png",
        dpi=150,
        bbox_inches="tight"
    )

    plt.close()

    print(f"\nSaved model: {model_path}")
    print("Graphs and evaluation files saved successfully.")


if __name__ == "__main__":
    main()
