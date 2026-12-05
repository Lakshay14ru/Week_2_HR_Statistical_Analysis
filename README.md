# HR Statistical Analysis & Trend Identification

## Project Overview
YuvaIntern Week 2 project focused on statistical analysis of a cleaned synthetic HR dataset.

## Dataset
- 500 records and 12 columns
- 0 missing values
- 0 duplicate rows
- Synthetic educational dataset

## Objectives
- Dataset auditing and validation
- Descriptive and categorical analysis
- Department-wise and attrition-wise comparisons
- IQR-based outlier detection
- Spearman correlation
- Inferential hypothesis testing
- Data visualization and reporting

## Technologies
Python, Pandas, NumPy, SciPy, Matplotlib, Seaborn, OpenPyXL, python-docx, ReportLab.

## Statistical Methods
- Descriptive statistics
- Welch independent samples t-test
- Mann-Whitney U test
- Chi-square test of independence
- Spearman rank correlation
- Holm adjustment

## Project Structure
- dataset/ - Cleaned HR dataset
- scripts/ - Seven Python scripts
- outputs/ - Statistical CSV files
- visualizations/ - Eleven charts
- reports/ - Excel, Word and PDF reports

## Key Findings
None of the seven hypothesis tests showed statistically significant evidence after Holm adjustment at the 0.05 significance level.

## Limitations
The dataset is synthetic and does not represent a real organization. It contains no longitudinal observations. YearsAtCompany is derived from JoiningDate and is not an independent time-series variable. Correlation does not establish causation.

## Installation
Install dependencies using:
py -3.13 -m pip install -r requirements.txt

## Author
Lakshay Kundariya
BCA - Data Science
YuvaIntern Week 2 Project
