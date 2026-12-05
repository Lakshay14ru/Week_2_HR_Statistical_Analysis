import pandas as pd
from pathlib import Path

# --------------------------------------------------
# WEEK 2 - HR DATASET AUDIT
# --------------------------------------------------

# Define project directories
PROJECT_DIR = Path(__file__).resolve().parent.parent
DATASET_PATH = PROJECT_DIR / "dataset" / "cleaned_hr_dataset.csv"
OUTPUT_DIR = PROJECT_DIR / "outputs"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# Load dataset
df = pd.read_csv(DATASET_PATH)

print("=" * 60)
print("WEEK 2 - HR DATASET AUDIT")
print("=" * 60)

# 1. Dataset dimensions
print("\n1. DATASET DIMENSIONS")
print(f"Total records: {df.shape[0]}")
print(f"Total columns: {df.shape[1]}")

# 2. Column information
print("\n2. COLUMN INFORMATION")
column_info = pd.DataFrame(
    {
        "Column": df.columns,
        "Data_Type": df.dtypes.astype(str).values,
        "Unique_Values": df.nunique().values,
        "Missing_Values": df.isnull().sum().values,
    }
)

print(column_info.to_string(index=False))
column_info.to_csv(OUTPUT_DIR / "column_information.csv", index=False)

# 3. Missing value analysis
print("\n3. MISSING VALUE ANALYSIS")
missing_report = pd.DataFrame(
    {
        "Column": df.columns,
        "Missing_Count": df.isnull().sum().values,
        "Missing_Percentage": (df.isnull().mean().values * 100).round(2),
    }
)

print(missing_report.to_string(index=False))
missing_report.to_csv(OUTPUT_DIR / "missing_value_report.csv", index=False)

# 4. Duplicate analysis
print("\n4. DUPLICATE ANALYSIS")
duplicate_count = df.duplicated().sum()

print(f"Duplicate rows: {duplicate_count}")

# 5. Employee ID uniqueness check
print("\n5. EMPLOYEE ID CHECK")

if "EmployeeID" in df.columns:
    duplicate_ids = df["EmployeeID"].duplicated().sum()
    unique_ids = df["EmployeeID"].nunique()

    print(f"Unique Employee IDs: {unique_ids}")
    print(f"Duplicate Employee IDs: {duplicate_ids}")
else:
    print("EmployeeID column not found.")

# 6. Numerical variable profile
print("\n6. NUMERICAL VARIABLE PROFILE")

numeric_df = df.select_dtypes(include="number")

numeric_profile = numeric_df.describe().T
numeric_profile["Median"] = numeric_df.median()
numeric_profile["Variance"] = numeric_df.var()
numeric_profile["Skewness"] = numeric_df.skew()
numeric_profile["Kurtosis"] = numeric_df.kurtosis()

print(numeric_profile.round(2).to_string())

numeric_profile.to_csv(OUTPUT_DIR / "numerical_variable_profile.csv")

# 7. Categorical variable profile

print("\n7. CATEGORICAL VARIABLE PROFILE")

categorical_columns = ["Gender", "Department", "JobRole", "Education", "Attrition"]

categorical_columns = [column for column in categorical_columns if column in df.columns]

categorical_df = df[categorical_columns].copy()

categorical_summary = []

for column in categorical_df.columns:

    frequency = categorical_df[column].value_counts(dropna=False)

    mode_value = categorical_df[column].mode()

    categorical_summary.append(
        {
            "Variable": column,
            "Unique_Categories": categorical_df[column].nunique(),
            "Most_Frequent_Category": (
                mode_value.iloc[0] if not mode_value.empty else None
            ),
            "Most_Frequent_Count": (frequency.iloc[0] if not frequency.empty else 0),
        }
    )

categorical_profile = pd.DataFrame(categorical_summary)

print(categorical_profile.to_string(index=False))

categorical_profile.to_csv(OUTPUT_DIR / "categorical_variable_profile.csv", index=False)

# 8. Final audit summary
print("\n8. FINAL AUDIT SUMMARY")
print(f"Total records: {len(df)}")
print(f"Total columns: {len(df.columns)}")
print(f"Total missing cells: {df.isnull().sum().sum()}")
print(f"Total duplicate rows: {duplicate_count}")

print("\nAudit files exported successfully to:")
print(OUTPUT_DIR)

print("\nDATASET AUDIT COMPLETED")
