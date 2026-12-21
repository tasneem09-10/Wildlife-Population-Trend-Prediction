# Wildlife Population Trend Prediction and Conservation Risk Analysis

## Project Overview

This project analyses historical wildlife population data to understand population trends across different animal species. It uses Machine Learning and data analysis techniques to identify species showing potential population declines and highlight those that may require conservation attention.

An interactive Streamlit dashboard allows users to explore population trends, search for species, and view conservation risk indicators.

## Project Objectives

- Analyse historical population records of different animal species.
- Study changes in wildlife populations over time.
- Predict population trends using Machine Learning.
- Identify species showing potential population declines.
- Visualise conservation risk categories.
- Provide an interactive dashboard for exploring results.

## Technologies Used

- Python
- Pandas and NumPy
- Matplotlib
- Scikit-learn
- Linear Regression
- Streamlit

## Project Features

1. Historical wildlife population analysis.
2. Machine Learning-based population prediction.
3. Species-level population decline analysis.
4. Four preliminary risk categories:
   - High Decline
   - Moderate Decline
   - Relatively Stable
   - Increasing
5. Risk distribution bar and pie charts.
6. Interactive species search.
7. Downloadable species risk report.

## Project Structure

```text
Wildlife-Population-Trend-Prediction/
│
├── data/
│   ├── README.md
│   └── wildlife_population_sample.csv
│
├── outputs/
│
├── app.py
├── train_model.py
├── identify_risk.py
├── risk_visualization.py
├── predict.py
├── requirements.txt
├── .gitignore
└── README.md
```

## Dataset

This project uses historical wildlife population observations from the Living Planet Database (LPD).

The original dataset is not included in this repository. Users must obtain it directly from the official provider and follow its data-use policy.

Official website: https://livingplanetindex.org/

A small synthetic sample dataset is included for demonstration and testing. It is not real wildlife data.

## How to Run the Project

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Prepare the dataset

Place your authorised LPD CSV file inside the `data` folder.

### 4. Train the Machine Learning model

```bash
python train_model.py --data data/LPD_2026.1_public.csv
```

### 5. Perform conservation risk analysis

```bash
python identify_risk.py
```

### 6. Generate risk visualisations

```bash
python risk_visualization.py
```

### 7. Launch the dashboard

```bash
streamlit run app.py
```

## Model Evaluation

The LPD model was evaluated using:

- Mean Absolute Error (MAE)
- Root Mean Squared Error (RMSE)
- R-squared (R²)

The current test results are:

| Metric | Result |
|---|---:|
| MAE | 2994.43 |
| RMSE | 12476.05 |
| R² | 0.489 |

These results are specific to the current dataset and test split.

## Important Disclaimer

The risk categories are preliminary indicators based on recorded population changes. They are not official IUCN conservation classifications and do not confirm that a species is endangered.

Population records may differ by location and monitoring method, so the results should not be treated as definitive conservation assessments.

## Data Acknowledgement

ZSL/WWF 2026. Living Planet Database 2026.1. www.livingplanetindex.org/data_portal. Downloaded on 12/21/2026.

Use, distribution, and publication of data-derived products must follow the provider's data-use policy. Do not upload the original dataset or publish derived outputs without checking the applicable terms.

## Author

Computer Engineering Student

## Dashboard Preview

### Screenshot 1
![Dashboard Screenshot 1](screenshots/Screenshot%20%28862%29.png)

### Screenshot 2
![Dashboard Screenshot 2](screenshots/Screenshot%20%28863%29.png)

### Screenshot 3
![Dashboard Screenshot 3](screenshots/Screenshot%20%28864%29.png)
