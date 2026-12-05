import pandas as pd
import numpy as np
from pathlib import Path

# --------------------------------------------------
# 1. PROJECT CONFIGURATION
# --------------------------------------------------

PROJECT_DIR = Path(__file__).resolve().parent.parent
DATASET_PATH = PROJECT_DIR / "dataset" / "cleaned_hr_dataset.csv"
OUTPUT_DIR = PROJECT_DIR / "outputs"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(DATASET_PATH)

print("=" * 65)
print("WEEK 2 - DESCRIPTIVE STATISTICAL ANALYSIS")
print("=" * 65)

print(f"\nDataset records: {len(df)}")
print(f"Dataset columns: {len(df.columns)}")

# --------------------------------------------------
# 2. DEFINE VARIABLE GROUPS
# --------------------------------------------------

continuous_variables = ["Age", "MonthlyIncome", "YearsAtCompany"]

ordinal_variables = ["PerformanceRating", "JobSatisfaction"]

categorical_variables = ["Gender", "Department", "JobRole", "Education", "Attrition"]

# --------------------------------------------------
# 3. CENTRAL TENDENCY AND VARIABILITY
# --------------------------------------------------

print("\n1. CENTRAL TENDENCY AND VARIABILITY")

variables = continuous_variables + ordinal_variables

descriptive_summary = df[variables].describe().T

descriptive_summary["Mode"] = [df[column].mode().iloc[0] for column in variables]

descriptive_summary["Variance"] = df[variables].var()
descriptive_summary["IQR"] = df[variables].quantile(0.75) - df[variables].quantile(0.25)

descriptive_summary["Skewness"] = df[variables].skew()
descriptive_summary["Kurtosis"] = df[variables].kurt()

descriptive_summary = descriptive_summary.round(3)

print(descriptive_summary.to_string())

descriptive_summary.to_csv(OUTPUT_DIR / "descriptive_statistics.csv")

# --------------------------------------------------
# 4. CATEGORICAL FREQUENCY DISTRIBUTIONS
# --------------------------------------------------

print("\n2. CATEGORICAL FREQUENCY DISTRIBUTIONS")

categorical_results = []

for column in categorical_variables:

    counts = df[column].value_counts(dropna=False)
    percentages = df[column].value_counts(normalize=True, dropna=False) * 100

    for category in counts.index:

        categorical_results.append(
            {
                "Variable": column,
                "Category": category,
                "Frequency": counts[category],
                "Percentage": round(percentages[category], 2),
            }
        )

categorical_summary = pd.DataFrame(categorical_results)

print(categorical_summary.to_string(index=False))

categorical_summary.to_csv(
    OUTPUT_DIR / "categorical_frequency_summary.csv", index=False
)

# --------------------------------------------------
# 5. DESCRIPTIVE ANALYSIS BY ATTRITION
# --------------------------------------------------

print("\n3. DESCRIPTIVE ANALYSIS BY ATTRITION")

attrition_summary = df.groupby("Attrition")[variables].agg(
    ["count", "mean", "median", "std", "min", "max"]
)

attrition_summary = attrition_summary.round(2)

print(attrition_summary.to_string())

attrition_summary.to_csv(OUTPUT_DIR / "descriptive_by_attrition.csv")

# --------------------------------------------------
# 6. DESCRIPTIVE ANALYSIS BY DEPARTMENT
# --------------------------------------------------

print("\n4. DESCRIPTIVE ANALYSIS BY DEPARTMENT")

department_summary = df.groupby("Department")[variables].agg(
    ["count", "mean", "median", "std"]
)

department_summary = department_summary.round(2)

print(department_summary.to_string())

department_summary.to_csv(OUTPUT_DIR / "descriptive_by_department.csv")

# --------------------------------------------------
# 7. OUTLIER IDENTIFICATION USING IQR
# --------------------------------------------------

print("\n5. POTENTIAL OUTLIER ANALYSIS")

outlier_results = []

for column in continuous_variables:

    Q1 = df[column].quantile(0.25)
    Q3 = df[column].quantile(0.75)

    IQR = Q3 - Q1

    lower_limit = Q1 - (1.5 * IQR)
    upper_limit = Q3 + (1.5 * IQR)

    outliers = df[(df[column] < lower_limit) | (df[column] > upper_limit)]

    outlier_results.append(
        {
            "Variable": column,
            "Q1": Q1,
            "Q3": Q3,
            "IQR": IQR,
            "Lower_Bound": lower_limit,
            "Upper_Bound": upper_limit,
            "Potential_Outliers": len(outliers),
            "Outlier_Percentage": round(len(outliers) / len(df) * 100, 2),
        }
    )

outlier_summary = pd.DataFrame(outlier_results)

print(outlier_summary.round(2).to_string(index=False))

outlier_summary.to_csv(OUTPUT_DIR / "potential_outlier_summary.csv", index=False)

# --------------------------------------------------
# 8. FINAL SUMMARY
# --------------------------------------------------

print("\n6. ANALYSIS SUMMARY")

print(f"Total employees analysed: {len(df)}")

print("\nMean values:")

for column in variables:
    print(f"{column}: {df[column].mean():.2f}")

print("\nMedian values:")

for column in variables:
    print(f"{column}: {df[column].median():.2f}")

print("\nAttrition distribution:")
print(df["Attrition"].value_counts())

print("\nDepartment employee counts:")
print(df["Department"].value_counts())

print("\nDescriptive analysis files exported to:")
print(OUTPUT_DIR)

print("\n" + "=" * 65)
print("DESCRIPTIVE ANALYSIS COMPLETED SUCCESSFULLY")
print("=" * 65)
