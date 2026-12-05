import pandas as pd
import numpy as np
from pathlib import Path
from scipy import stats

# --------------------------------------------------
# 1. PROJECT CONFIGURATION
# --------------------------------------------------

PROJECT_DIR = Path(__file__).resolve().parent.parent
DATASET_PATH = PROJECT_DIR / "dataset" / "cleaned_hr_dataset.csv"
OUTPUT_DIR = PROJECT_DIR / "outputs"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(DATASET_PATH)

RANDOM_SEED = 42
BOOTSTRAP_REPS = 2000
CONFIDENCE_LEVEL = 0.95

rng = np.random.default_rng(RANDOM_SEED)

print("=" * 70)
print("WEEK 2 - INFERENTIAL STATISTICAL ANALYSIS")
print("=" * 70)

print(f"\nRecords analysed: {len(df)}")
print(f"Bootstrap repetitions: {BOOTSTRAP_REPS}")
print("Confidence level: 95%")

# Store all test results
results = []


# --------------------------------------------------
# 2. HELPER FUNCTIONS
# --------------------------------------------------


def bootstrap_ci(values, statistic, repetitions=BOOTSTRAP_REPS):
    """Calculate a percentile bootstrap confidence interval."""

    values = np.asarray(values)
    estimates = []

    for _ in range(repetitions):
        sample = rng.choice(values, size=len(values), replace=True)
        estimates.append(statistic(sample))

    lower = np.percentile(estimates, (1 - CONFIDENCE_LEVEL) / 2 * 100)

    upper = np.percentile(estimates, (1 + CONFIDENCE_LEVEL) / 2 * 100)

    return lower, upper


def add_result(
    test_name,
    research_question,
    statistic,
    p_value,
    effect_name,
    effect_size,
    ci_lower=np.nan,
    ci_upper=np.nan,
    interpretation="",
):
    results.append(
        {
            "Test": test_name,
            "Research_Question": research_question,
            "Test_Statistic": statistic,
            "P_Value": p_value,
            "Effect_Size_Type": effect_name,
            "Effect_Size": effect_size,
            "CI_Lower_95": ci_lower,
            "CI_Upper_95": ci_upper,
            "Interpretation": interpretation,
        }
    )


# --------------------------------------------------
# 3. WELCH'S INDEPENDENT T-TEST
# --------------------------------------------------

print("\n1. WELCH'S INDEPENDENT T-TEST")
print("Research question: Does monthly income differ")
print("between employees with and without attrition?")

income_yes = df.loc[df["Attrition"] == "Yes", "MonthlyIncome"].to_numpy(dtype=float)

income_no = df.loc[df["Attrition"] == "No", "MonthlyIncome"].to_numpy(dtype=float)

t_result = stats.ttest_ind(income_yes, income_no, equal_var=False)

mean_difference = income_yes.mean() - income_no.mean()

# Welch confidence interval for mean difference
n1 = len(income_yes)
n2 = len(income_no)

var1 = income_yes.var(ddof=1)
var2 = income_no.var(ddof=1)

se_difference = np.sqrt(var1 / n1 + var2 / n2)

df_welch = (var1 / n1 + var2 / n2) ** 2 / (
    (var1 / n1) ** 2 / (n1 - 1) + (var2 / n2) ** 2 / (n2 - 1)
)

critical_value = stats.t.ppf(0.975, df_welch)

mean_ci_lower = mean_difference - critical_value * se_difference
mean_ci_upper = mean_difference + critical_value * se_difference

# Hedges' g effect size
pooled_sd = np.sqrt(((n1 - 1) * var1 + (n2 - 1) * var2) / (n1 + n2 - 2))

cohen_d = mean_difference / pooled_sd

correction = 1 - (3 / (4 * (n1 + n2) - 9))
hedges_g = correction * cohen_d

print(f"\nMean income - Attrition Yes: {income_yes.mean():.2f}")
print(f"Mean income - Attrition No:  {income_no.mean():.2f}")
print(f"Mean difference (Yes - No): {mean_difference:.2f}")
print(f"Welch t-statistic: {t_result.statistic:.4f}")
print(f"P-value: {t_result.pvalue:.6f}")
print(f"95% CI for mean difference: [{mean_ci_lower:.2f}, {mean_ci_upper:.2f}]")
print(f"Hedges' g: {hedges_g:.4f}")

add_result(
    "Welch Independent T-Test",
    "Does monthly income differ by attrition status?",
    t_result.statistic,
    t_result.pvalue,
    "Hedges' g",
    hedges_g,
    mean_ci_lower,
    mean_ci_upper,
    "Mean difference and its 95% confidence interval are reported in income units.",
)


# --------------------------------------------------
# 4. MANN-WHITNEY U TEST
# --------------------------------------------------

print("\n2. MANN-WHITNEY U TEST")
print("Research question: Do job satisfaction ratings")
print("differ between the two attrition groups?")

satisfaction_yes = df.loc[df["Attrition"] == "Yes", "JobSatisfaction"].to_numpy(
    dtype=float
)

satisfaction_no = df.loc[df["Attrition"] == "No", "JobSatisfaction"].to_numpy(
    dtype=float
)

mw_result = stats.mannwhitneyu(
    satisfaction_yes, satisfaction_no, alternative="two-sided", method="asymptotic"
)

# Rank-biserial correlation
rank_biserial = (
    2 * mw_result.statistic / (len(satisfaction_yes) * len(satisfaction_no)) - 1
)

print(f"\nMedian satisfaction - Attrition Yes: {np.median(satisfaction_yes):.2f}")
print(f"Median satisfaction - Attrition No:  {np.median(satisfaction_no):.2f}")
print(f"U-statistic: {mw_result.statistic:.2f}")
print(f"P-value: {mw_result.pvalue:.6f}")
print(f"Rank-biserial correlation: {rank_biserial:.4f}")

add_result(
    "Mann-Whitney U Test",
    "Do satisfaction rating distributions differ by attrition?",
    mw_result.statistic,
    mw_result.pvalue,
    "Rank-biserial correlation",
    rank_biserial,
    interpretation="Positive values indicate generally higher ratings in the attrition-Yes group.",
)


# --------------------------------------------------
# 5. CHI-SQUARE TEST OF INDEPENDENCE
# --------------------------------------------------

print("\n3. CHI-SQUARE TEST OF INDEPENDENCE")
print("Research question: Is attrition associated")
print("with employee department?")

contingency_table = pd.crosstab(df["Department"], df["Attrition"])

chi_result = stats.chi2_contingency(contingency_table, correction=False)

chi2_statistic = chi_result.statistic
chi2_p_value = chi_result.pvalue

# Cramer's V effect size
n = contingency_table.to_numpy().sum()

minimum_dimension = min(contingency_table.shape[0] - 1, contingency_table.shape[1] - 1)

cramers_v = np.sqrt(chi2_statistic / (n * minimum_dimension))

print("\nContingency table:")
print(contingency_table)

print(f"\nChi-square statistic: {chi2_statistic:.4f}")
print(f"Degrees of freedom: {chi_result.dof}")
print(f"P-value: {chi2_p_value:.6f}")
print(f"Cramer's V: {cramers_v:.4f}")
print(f"Minimum expected frequency: {chi_result.expected_freq.min():.2f}")

contingency_table.to_csv(OUTPUT_DIR / "attrition_department_contingency.csv")

add_result(
    "Chi-Square Test",
    "Is attrition associated with department?",
    chi2_statistic,
    chi2_p_value,
    "Cramer's V",
    cramers_v,
    interpretation="Cramer's V measures the strength of association.",
)


# --------------------------------------------------
# 6. SPEARMAN CORRELATION: PERFORMANCE AND SATISFACTION
# --------------------------------------------------

print("\n4. SPEARMAN RANK CORRELATION")
print("Research question: Are performance ratings")
print("associated with job satisfaction ratings?")

performance = df["PerformanceRating"].to_numpy()
satisfaction = df["JobSatisfaction"].to_numpy()

spearman_result = stats.spearmanr(performance, satisfaction)

print(f"\nSpearman rho: {spearman_result.statistic:.4f}")
print(f"P-value: {spearman_result.pvalue:.6f}")

# Bootstrap confidence interval for Spearman rho
paired_data = np.column_stack([performance, satisfaction])

rho_estimates = []

for _ in range(BOOTSTRAP_REPS):

    sampled_indices = rng.integers(0, len(paired_data), size=len(paired_data))

    sample = paired_data[sampled_indices]

    rho = stats.spearmanr(sample[:, 0], sample[:, 1]).statistic

    if np.isfinite(rho):
        rho_estimates.append(rho)

rho_ci_lower, rho_ci_upper = np.percentile(rho_estimates, [2.5, 97.5])

print(f"95% Bootstrap CI: " f"[{rho_ci_lower:.4f}, {rho_ci_upper:.4f}]")

add_result(
    "Spearman Correlation",
    "Are performance and satisfaction ratings associated?",
    spearman_result.statistic,
    spearman_result.pvalue,
    "Spearman's rho",
    spearman_result.statistic,
    rho_ci_lower,
    rho_ci_upper,
    "Positive values indicate a positive monotonic association.",
)


# --------------------------------------------------
# 7. SPEARMAN CORRELATION: AGE AND INCOME
# --------------------------------------------------

print("\n5. SPEARMAN RANK CORRELATION")
print("Research question: Is employee age associated")
print("with monthly income?")

age = df["Age"].to_numpy()
income = df["MonthlyIncome"].to_numpy()

age_income_result = stats.spearmanr(age, income)

print(f"\nSpearman rho: {age_income_result.statistic:.4f}")
print(f"P-value: {age_income_result.pvalue:.6f}")

paired_age_income = np.column_stack([age, income])

age_income_estimates = []

for _ in range(BOOTSTRAP_REPS):

    sampled_indices = rng.integers(
        0, len(paired_age_income), size=len(paired_age_income)
    )

    sample = paired_age_income[sampled_indices]

    rho = stats.spearmanr(sample[:, 0], sample[:, 1]).statistic

    if np.isfinite(rho):
        age_income_estimates.append(rho)

age_ci_lower, age_ci_upper = np.percentile(age_income_estimates, [2.5, 97.5])

print(f"95% Bootstrap CI: " f"[{age_ci_lower:.4f}, {age_ci_upper:.4f}]")

add_result(
    "Spearman Correlation",
    "Is age associated with monthly income?",
    age_income_result.statistic,
    age_income_result.pvalue,
    "Spearman's rho",
    age_income_result.statistic,
    age_ci_lower,
    age_ci_upper,
    "Positive values indicate a positive monotonic association.",
)


# --------------------------------------------------
# 7B. PERFORMANCE RATING VS OTHER HR METRICS
# --------------------------------------------------

print("\n6. PERFORMANCE RATING RELATIONSHIPS")

performance_relationships = [
    ("MonthlyIncome", "Performance rating vs monthly income"),
    ("YearsAtCompany", "Performance rating vs years at company"),
]

for variable, research_question in performance_relationships:

    x = df["PerformanceRating"].to_numpy(dtype=float)
    y = df[variable].to_numpy(dtype=float)

    result = stats.spearmanr(x, y)

    # Bootstrap confidence interval
    paired_values = np.column_stack([x, y])
    bootstrap_correlations = []

    for _ in range(BOOTSTRAP_REPS):

        indices = rng.integers(0, len(paired_values), size=len(paired_values))

        sample = paired_values[indices]

        rho = stats.spearmanr(sample[:, 0], sample[:, 1]).statistic

        if np.isfinite(rho):
            bootstrap_correlations.append(rho)

    ci_lower, ci_upper = np.percentile(bootstrap_correlations, [2.5, 97.5])

    print(f"\nResearch question: {research_question}")
    print(f"Spearman rho: {result.statistic:.4f}")
    print(f"P-value: {result.pvalue:.6f}")
    print(f"95% Bootstrap CI: [{ci_lower:.4f}, {ci_upper:.4f}]")

    add_result(
        "Spearman Correlation",
        research_question,
        result.statistic,
        result.pvalue,
        "Spearman's rho",
        result.statistic,
        ci_lower,
        ci_upper,
        f"Relationship between performance rating and {variable}.",
    )

# --------------------------------------------------
# 8. HOLM MULTIPLE-TEST CORRECTION
# --------------------------------------------------

print("\n6. MULTIPLE TESTING CORRECTION")

results_df = pd.DataFrame(results)

p_values = results_df["P_Value"].to_numpy()

# Holm step-down adjusted p-values
number_of_tests = len(p_values)

order = np.argsort(p_values)
adjusted_p = np.empty(number_of_tests)

running_max = 0.0

for rank, index in enumerate(order):

    adjusted_value = (number_of_tests - rank) * p_values[index]

    running_max = max(running_max, adjusted_value)

    adjusted_p[index] = min(running_max, 1.0)

results_df["Holm_Adjusted_P"] = adjusted_p

results_df["Significant_After_Holm"] = results_df["Holm_Adjusted_P"] < 0.05

results_df.to_csv(OUTPUT_DIR / "inferential_test_results.csv", index=False)

print("\nMultiple-testing results:")
print(
    results_df[
        ["Test", "P_Value", "Holm_Adjusted_P", "Significant_After_Holm"]
    ].to_string(index=False)
)


# --------------------------------------------------
# 9. FINAL INTERPRETATION
# --------------------------------------------------

print("\n" + "=" * 70)
print("FINAL HYPOTHESIS TESTING SUMMARY")
print("=" * 70)

for _, row in results_df.iterrows():

    print(f"\nTest: {row['Test']}")
    print(f"Research question: {row['Research_Question']}")
    print(f"Original p-value: {row['P_Value']:.6f}")
    print(f"Holm-adjusted p-value: {row['Holm_Adjusted_P']:.6f}")

    if row["Significant_After_Holm"]:
        print("Decision: Reject the null hypothesis.")
    else:
        print("Decision: Fail to reject the null hypothesis.")

print("\nImportant:")
print("Statistical associations do not establish causation.")
print("The dataset contains simulated employee records.")

print("\nResults exported to:")
print(OUTPUT_DIR / "inferential_test_results.csv")

print("\n" + "=" * 70)
print("INFERENTIAL ANALYSIS COMPLETED SUCCESSFULLY")
print("=" * 70)
