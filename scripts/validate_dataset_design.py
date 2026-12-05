import pandas as pd
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent.parent
DATASET_PATH = PROJECT_DIR / "dataset" / "cleaned_hr_dataset.csv"

df = pd.read_csv(DATASET_PATH)

print("=" * 60)
print("WEEK 2 - DATASET DESIGN VALIDATION")
print("=" * 60)

# 1. Gender distribution
print("\n1. GENDER DISTRIBUTION")
print(df["Gender"].value_counts())
print("\nGender percentages:")
print((df["Gender"].value_counts(normalize=True) * 100).round(2))

# 2. Department and JobRole relationship
print("\n2. DEPARTMENT - JOB ROLE MAPPING")
mapping = pd.crosstab(df["Department"], df["JobRole"])
print(mapping)

# 3. Check whether each department has only one job role
roles_per_department = df.groupby("Department")["JobRole"].nunique()
print("\nUnique job roles per department:")
print(roles_per_department)

# 4. JoiningDate and YearsAtCompany relationship
print("\n4. JOINING DATE VALIDATION")

df["JoiningDate"] = pd.to_datetime(df["JoiningDate"], errors="coerce")

df["ExpectedYearsAtCompany"] = (
    ((pd.Timestamp("2026-01-01") - df["JoiningDate"]).dt.days / 365.25)
    .clip(lower=0)
    .round(1)
)

df["YearsDifference"] = (df["YearsAtCompany"] - df["ExpectedYearsAtCompany"]).abs()

print("Maximum difference:", df["YearsDifference"].max())

print("Matching records:", (df["YearsDifference"] < 0.000001).sum(), "out of", len(df))

# 5. Attrition distribution
print("\n5. ATTRITION DISTRIBUTION")
print(df["Attrition"].value_counts())
print((df["Attrition"].value_counts(normalize=True) * 100).round(2))

# 6. Performance and satisfaction distributions
print("\n6. ORDINAL RATING DISTRIBUTIONS")

for column in ["PerformanceRating", "JobSatisfaction"]:
    print(f"\n{column}:")
    print(df[column].value_counts().sort_index())

print("\n" + "=" * 60)
print("DATASET DESIGN VALIDATION COMPLETED")
print("=" * 60)
