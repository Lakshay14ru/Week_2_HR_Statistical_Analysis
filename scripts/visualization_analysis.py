import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path

# --------------------------------------------------
# 1. PROJECT CONFIGURATION
# --------------------------------------------------

PROJECT_DIR = Path(__file__).resolve().parent.parent

DATASET_PATH = PROJECT_DIR / "dataset" / "cleaned_hr_dataset.csv"
OUTPUT_DIR = PROJECT_DIR / "visualizations"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(DATASET_PATH)

sns.set_theme(style="whitegrid", context="notebook")

print("=" * 65)
print("WEEK 2 - HR DATA VISUALIZATION ANALYSIS")
print("=" * 65)

print(f"\nRecords loaded: {len(df)}")

# --------------------------------------------------
# HELPER FUNCTION TO SAVE CHARTS
# --------------------------------------------------


def save_chart(filename):
    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / filename, dpi=300, bbox_inches="tight")
    plt.close()
    print(f"Saved: {filename}")


# --------------------------------------------------
# 2. AGE DISTRIBUTION
# --------------------------------------------------

plt.figure(figsize=(9, 5))

sns.histplot(data=df, x="Age", bins=15, kde=True)

plt.title("Distribution of Employee Age")
plt.xlabel("Age (Years)")
plt.ylabel("Number of Employees")

save_chart("01_age_distribution.png")


# --------------------------------------------------
# 3. MONTHLY INCOME DISTRIBUTION
# --------------------------------------------------

plt.figure(figsize=(9, 5))

sns.histplot(data=df, x="MonthlyIncome", bins=20, kde=True)

plt.title("Distribution of Monthly Employee Income")
plt.xlabel("Monthly Income (INR)")
plt.ylabel("Number of Employees")

save_chart("02_monthly_income_distribution.png")


# --------------------------------------------------
# 4. YEARS AT COMPANY DISTRIBUTION
# --------------------------------------------------

plt.figure(figsize=(9, 5))

sns.histplot(data=df, x="YearsAtCompany", bins=15, kde=True)

plt.title("Distribution of Employee Tenure")
plt.xlabel("Years at Company")
plt.ylabel("Number of Employees")

save_chart("03_years_at_company_distribution.png")


# --------------------------------------------------
# 5. PERFORMANCE RATING DISTRIBUTION
# --------------------------------------------------

plt.figure(figsize=(8, 5))

sns.countplot(data=df, x="PerformanceRating", order=[1, 2, 3, 4, 5])

plt.title("Employee Performance Rating Distribution")
plt.xlabel("Performance Rating (1-5)")
plt.ylabel("Number of Employees")

save_chart("04_performance_rating_distribution.png")


# --------------------------------------------------
# 6. JOB SATISFACTION DISTRIBUTION
# --------------------------------------------------

plt.figure(figsize=(8, 5))

sns.countplot(data=df, x="JobSatisfaction", order=[1, 2, 3, 4, 5])

plt.title("Employee Job Satisfaction Distribution")
plt.xlabel("Job Satisfaction (1-5)")
plt.ylabel("Number of Employees")

save_chart("05_job_satisfaction_distribution.png")


# --------------------------------------------------
# 7. DEPARTMENT-WISE EMPLOYEE COUNT
# --------------------------------------------------

plt.figure(figsize=(10, 5))

sns.countplot(data=df, y="Department", order=df["Department"].value_counts().index)

plt.title("Employee Distribution Across Departments")
plt.xlabel("Number of Employees")
plt.ylabel("Department")

save_chart("06_department_employee_count.png")


# --------------------------------------------------
# 8. ATTRITION DISTRIBUTION
# --------------------------------------------------

plt.figure(figsize=(8, 5))

sns.countplot(data=df, x="Attrition", order=["No", "Yes"])

plt.title("Employee Attrition Distribution")
plt.xlabel("Attrition")
plt.ylabel("Number of Employees")

save_chart("07_attrition_distribution.png")


# --------------------------------------------------
# 9. MONTHLY INCOME BY ATTRITION
# --------------------------------------------------

plt.figure(figsize=(8, 5))

sns.boxplot(data=df, x="Attrition", y="MonthlyIncome", order=["No", "Yes"])

plt.title("Monthly Income Distribution by Attrition")
plt.xlabel("Attrition")
plt.ylabel("Monthly Income (INR)")

save_chart("08_income_by_attrition_boxplot.png")


# --------------------------------------------------
# 10. JOB SATISFACTION BY ATTRITION
# --------------------------------------------------

plt.figure(figsize=(8, 5))

sns.boxplot(data=df, x="Attrition", y="JobSatisfaction", order=["No", "Yes"])

plt.title("Job Satisfaction by Attrition")
plt.xlabel("Attrition")
plt.ylabel("Job Satisfaction Rating (1-5)")

save_chart("09_satisfaction_by_attrition_boxplot.png")


# --------------------------------------------------
# 11. AGE VS MONTHLY INCOME SCATTER PLOT
# --------------------------------------------------

plt.figure(figsize=(9, 6))

sns.scatterplot(data=df, x="Age", y="MonthlyIncome", hue="Attrition", alpha=0.7)

plt.title("Relationship Between Employee Age and Monthly Income")
plt.xlabel("Age (Years)")
plt.ylabel("Monthly Income (INR)")
plt.legend(title="Attrition")

save_chart("10_age_vs_income_scatterplot.png")


# --------------------------------------------------
# 12. SPEARMAN CORRELATION HEATMAP
# --------------------------------------------------

correlation_variables = [
    "Age",
    "MonthlyIncome",
    "YearsAtCompany",
    "PerformanceRating",
    "JobSatisfaction",
]

correlation_matrix = df[correlation_variables].corr(method="spearman")

plt.figure(figsize=(9, 7))

sns.heatmap(
    correlation_matrix,
    annot=True,
    cmap="coolwarm",
    fmt=".2f",
    linewidths=0.5,
    vmin=-1,
    vmax=1,
    center=0,
)

plt.title("Spearman Correlation Between HR Variables")

save_chart("11_spearman_correlation_heatmap.png")


# --------------------------------------------------
# 13. EXPORT CORRELATION RESULTS
# --------------------------------------------------

correlation_matrix.to_csv(PROJECT_DIR / "outputs" / "spearman_correlation_matrix.csv")

# --------------------------------------------------
# 14. FINAL SUMMARY
# --------------------------------------------------

print("\n" + "=" * 65)
print("VISUALIZATION SUMMARY")
print("=" * 65)

print("Total visualizations generated: 11")
print(f"Visualization folder: {OUTPUT_DIR}")

print("\nCorrelation matrix exported to:")
print(PROJECT_DIR / "outputs" / "spearman_correlation_matrix.csv")

print("\nVISUALIZATION ANALYSIS COMPLETED SUCCESSFULLY")
print("=" * 65)
