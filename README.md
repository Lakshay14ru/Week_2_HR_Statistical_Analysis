 <div align="center">

# 📊 HR Statistical Analysis & Trend Identification

### Week 2 Project | Data Analytics

**Transforming HR Data into Meaningful Statistical Insights**

<p>
  <img src="https://img.shields.io/badge/Python-3.13-blue?style=for-the-badge&logo=python&logoColor=white" />
  <img src="https://img.shields.io/badge/Pandas-Data%20Analysis-150458?style=for-the-badge&logo=pandas" />
  <img src="https://img.shields.io/badge/NumPy-Computing-013243?style=for-the-badge&logo=numpy" />
  <img src="https://img.shields.io/badge/SciPy-Statistics-8CAAE6?style=for-the-badge" />
</p>

<p>
  <img src="https://img.shields.io/badge/Matplotlib-Visualization-orange?style=flat-square" />
  <img src="https://img.shields.io/badge/Seaborn-Statistical%20Plots-76B900?style=flat-square" />
  <img src="https://img.shields.io/badge/Excel-Report%20Generation-217346?style=flat-square&logo=microsoftexcel&logoColor=white" />
  <img src="https://img.shields.io/badge/Status-Completed-success?style=flat-square" />
</p>

</div>

---

## 🌟 Project Overview

This project focuses on performing comprehensive **Statistical Analysis and Trend Identification** on a structured Human Resources (HR) dataset containing 500 employee records.

The objective is to explore employee-related information, understand numerical and categorical distributions, identify statistical relationships, compare employee groups, and communicate findings through meaningful visualizations and reports.

The project applies descriptive statistics, correlation analysis, and inferential statistical testing to examine patterns related to employee age, income, satisfaction, performance, tenure, department, and attrition.

> **Project Focus:** Data Exploration → Statistical Analysis → Hypothesis Testing → Visualization → Insights

---

## 🎯 Project Objectives

- Perform an initial audit and validation of the HR dataset.
- Understand the distribution of numerical and categorical variables.
- Calculate descriptive statistical measures.
- Compare employee characteristics across different groups.
- Identify potential outliers using the IQR method.
- Analyze relationships between selected variables using Spearman correlation.
- Perform inferential statistical tests and hypothesis evaluation.
- Create meaningful visualizations and comprehensive analytical reports.

---

## 📁 Project Structure

```text
Week_2_HR_Statistical_Analysis/
│
├── dataset/
│   └── cleaned_hr_dataset.csv
│
├── scripts/
│   ├── dataset_audit.py
│   ├── validate_dataset_design.py
│   ├── descriptive_analysis.py
│   ├── visualization_analysis.py
│   ├── inferential_analysis.py
│   ├── create_analysis_workbook.py
│   └── create_final_report.py
│
├── outputs/
│   ├── descriptive_statistics.csv
│   ├── descriptive_by_attrition.csv
│   ├── descriptive_by_department.csv
│   ├── categorical_frequency_summary.csv
│   ├── categorical_variable_profile.csv
│   ├── numerical_variable_profile.csv
│   ├── column_information.csv
│   ├── missing_value_report.csv
│   ├── potential_outlier_summary.csv
│   ├── spearman_correlation_matrix.csv
│   ├── inferential_test_results.csv
│   └── attrition_department_contingency.csv
│
├── visualizations/
│   ├── 01_age_distribution.png
│   ├── 02_monthly_income_distribution.png
│   ├── 03_years_at_company_distribution.png
│   ├── 04_performance_rating_distribution.png
│   ├── 05_job_satisfaction_distribution.png
│   ├── 06_department_employee_count.png
│   ├── 07_attrition_distribution.png
│   ├── 08_income_by_attrition_boxplot.png
│   ├── 09_satisfaction_by_attrition_boxplot.png
│   ├── 10_age_vs_income_scatterplot.png
│   └── 11_spearman_correlation_heatmap.png
│
├── reports/
│   ├── Week_2_HR_Statistical_Analysis.xlsx
│   ├── Week_2_HR_Statistical_Analysis_Report.docx
│   └── Week_2_HR_Statistical_Analysis_Report.pdf
│
├── README.md
├── requirements.txt
└── .gitignore
```

---

## 🛠️ Technologies & Libraries

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| Pandas | Data manipulation and analysis |
| NumPy | Numerical computations |
| SciPy | Statistical hypothesis testing |
| Matplotlib | Data visualization |
| Seaborn | Statistical charts and plots |
| OpenPyXL | Excel workbook generation |
| Python-docx | Word report generation |
| ReportLab | PDF report generation |

---

## 🔬 Analysis Workflow

```mermaid
flowchart TD
    A["📂 HR Dataset"] --> B["🔍 Dataset Audit & Validation"]
    B --> C["📊 Descriptive Statistical Analysis"]
    C --> D["📈 Data Visualization"]
    C --> E["🧪 Inferential Statistical Analysis"]
    D --> F["💡 Interpretation of Findings"]
    E --> F
    F --> G["📑 CSV Outputs & Excel Workbook"]
    F --> H["📄 Final PDF & Word Reports"]
```

---

## 📊 Key Analysis Performed

<details>
<summary><b>1. Dataset Audit & Validation</b></summary>

- Dataset dimensions and column information.
- Missing value identification.
- Duplicate record detection.
- Numerical and categorical variable profiling.
- Dataset design validation.

</details>

<details>
<summary><b>2. Descriptive Statistical Analysis</b></summary>

Calculated statistical measures including:

- Mean, median, and mode.
- Minimum and maximum values.
- Standard deviation and variance.
- Quartiles and interquartile range.
- Department-wise descriptive statistics.
- Attrition-wise descriptive statistics.
- Categorical frequency distributions.

</details>

<details>
<summary><b>3. Data Visualization</b></summary>

Created 11 visualizations to explore:

- Employee age distribution.
- Monthly income distribution.
- Years at company distribution.
- Performance rating distribution.
- Job satisfaction distribution.
- Department-wise employee count.
- Employee attrition distribution.
- Income and satisfaction comparisons by attrition.
- Age versus monthly income.
- Spearman correlation heatmap.

</details>

<details>
<summary><b>4. Inferential Statistical Analysis</b></summary>

Applied statistical techniques to investigate selected relationships:

| Statistical Method | Purpose |
|---|---|
| Welch's Independent t-test | Compare monthly income across attrition groups |
| Mann–Whitney U test | Compare job satisfaction across attrition groups |
| Chi-square test | Examine association between department and attrition |
| Spearman correlation | Examine selected variable relationships |
| Holm correction | Adjust p-values for multiple hypothesis testing |

Effect sizes and confidence intervals were also calculated where applicable.

</details>

---

## 📌 Key Findings

| Metric | Result |
|---|---:|
| Total Employee Records | 500 |
| Total Variables | 12 |
| Missing Values | 0 |
| Duplicate Records | 0 |
| Employees with Attrition | 248 (49.6%) |
| Employees without Attrition | 252 (50.4%) |
| Average Employee Age | 40.83 years |
| Average Monthly Income | ₹83,908.99 |
| Average Years at Company | 4.01 years |
| Generated Visualizations | 11 |
| Inferential Tests | 7 |

### 🔎 Important Statistical Observations

- The average monthly income of employees with attrition was approximately ₹85,167, compared with ₹82,671 for employees without attrition.
- The average job satisfaction scores were similar across both attrition groups.
- The Chi-square test did not identify a statistically significant association between department and attrition.
- The selected Spearman correlation tests showed weak relationships between the examined variables.
- All seven inferential tests were non-significant after Holm adjustment at the 0.05 significance level.

**Statistical interpretation:** The analysis failed to reject the respective null hypotheses. These findings do not establish that the variables have no relationship; they indicate that statistically significant evidence was not found in this dataset.

---

## 📑 Project Deliverables

| Deliverable | Description |
|---|---|
| 📂 Dataset | Cleaned HR dataset in CSV format |
| 📊 Analysis Outputs | 12 statistical CSV files |
| 📈 Visualizations | 11 generated charts |
| 📗 Excel Workbook | Multi-sheet analytical workbook |
| 📝 Word Report | Detailed project documentation |
| 📕 PDF Report | Final formatted analytical report |

---

## ⚙️ Installation & Execution

### 1. Clone the Repository

```bash
git clone https://github.com/Lakshay14ru/Week_2_HR_Statistical_Analysis.git
```

### 2. Navigate to the Project Directory

```bash
cd Week_2_HR_Statistical_Analysis
```

### 3. Install Required Libraries

```bash
pip install -r requirements.txt
```

### 4. Run the Analysis Scripts

Run the scripts from the project root directory:

```bash
python scripts/dataset_audit.py
python scripts/validate_dataset_design.py
python scripts/descriptive_analysis.py
python scripts/visualization_analysis.py
python scripts/inferential_analysis.py
```

The workbook and report generation scripts are also included:

```bash
python scripts/create_analysis_workbook.py
python scripts/create_final_report.py
```

**Note:** The report and workbook generation scripts create their respective deliverables and may overwrite existing files. The final reports in this repository have been manually polished.

---

## ⚠️ Dataset Limitations

- The dataset is synthetic and does not represent actual employees or a real organization.
- The dataset contains 500 employee records and 12 variables.
- The analysis is based on the available variables and their distributions.
- `YearsAtCompany` is derived using a reference date of January 1, 2026.
- The dataset does not provide longitudinal observations for genuine time-series analysis.
- Statistical associations should not be interpreted as causal relationships.
- Findings should not be generalized to real-world HR populations.

---

## 🚀 Skills Demonstrated

- Python Programming
- Data Cleaning and Validation
- Exploratory Data Analysis (EDA)
- Descriptive Statistics
- Inferential Statistics
- Hypothesis Testing
- Correlation Analysis
- Data Visualization
- Statistical Interpretation
- Excel Reporting
- Automated Report Generation
- Git and GitHub

---

## 👨‍💻 Author

<div align="center">

### Lakshay Kundariya

**BCA – Data Science Student**

Interested in Data Analytics, Data Science, Statistical Analysis, and Machine Learning.

<p>
  <a href="https://github.com/Lakshay14ru">
    <img src="https://img.shields.io/badge/GitHub-Lakshay14ru-181717?style=for-the-badge&logo=github" />
  </a>
  <a href="https://www.linkedin.com/in/lakshay-kundariya">
    <img src="https://img.shields.io/badge/LinkedIn-Connect-0A66C2?style=for-the-badge&logo=linkedin" />
  </a>
</p>

</div>

---

<div align="center">

**⭐ If you find this project interesting, consider giving it a star!**

*Built with Python, statistics, and a passion for data-driven insights.*

</div>