from pathlib import Path
from datetime import datetime

import pandas as pd

from docx import Document
from docx.shared import Inches as DocInches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    Image,
    PageBreak,
    KeepTogether,
)

# ==========================================================
# 1. PATHS AND DATA
# ==========================================================

BASE = Path(__file__).resolve().parents[1]
DATA_DIR = BASE / "dataset"
OUT_DIR = BASE / "outputs"
IMG_DIR = BASE / "visualizations"
REPORT_DIR = BASE / "reports"

REPORT_DIR.mkdir(exist_ok=True)

DATA_FILE = DATA_DIR / "cleaned_hr_dataset.csv"
TEST_FILE = OUT_DIR / "inferential_test_results.csv"

DOCX_FILE = REPORT_DIR / "Week_2_HR_Statistical_Analysis_Report.docx"
PDF_FILE = REPORT_DIR / "Week_2_HR_Statistical_Analysis_Report.pdf"

df = pd.read_csv(DATA_FILE)
tests = pd.read_csv(TEST_FILE)

NUMERIC = [
    "Age",
    "MonthlyIncome",
    "YearsAtCompany",
    "PerformanceRating",
    "JobSatisfaction",
]

CHARTS = [
    (
        "01_age_distribution.png",
        "Age Distribution",
        "The chart displays the distribution of employee ages. "
        "The mean age is approximately 40.83 years and the median is 41 years.",
    ),
    (
        "02_monthly_income_distribution.png",
        "Monthly Income Distribution",
        "The chart displays monthly income frequencies. "
        "Mean monthly income is approximately Rs. 83,908.99 and the median is Rs. 82,416.",
    ),
    (
        "03_years_at_company_distribution.png",
        "Years at Company Distribution",
        "This chart shows employee tenure. The mean tenure is approximately "
        "4.01 years and the median is 4 years. Tenure is derived from JoiningDate.",
    ),
    (
        "04_performance_rating_distribution.png",
        "Performance Rating Distribution",
        "This chart shows the frequency of performance ratings on the 1-5 scale. "
        "The average rating is approximately 3.16.",
    ),
    (
        "05_job_satisfaction_distribution.png",
        "Job Satisfaction Distribution",
        "This chart displays job satisfaction ratings on the 1-5 scale. "
        "The average rating is approximately 3.06.",
    ),
    (
        "06_department_employee_count.png",
        "Employee Count by Department",
        "The chart compares the number of records across departments. "
        "IT has the largest group with 97 records, while Marketing has 68.",
    ),
    (
        "07_attrition_distribution.png",
        "Attrition Distribution",
        "The dataset contains 248 Yes records (49.6%) and 252 No records (50.4%). "
        "These are proportions in a simulated dataset, not actual workforce rates.",
    ),
    (
        "08_income_by_attrition_boxplot.png",
        "Monthly Income by Attrition Status",
        "This box plot compares income distributions between the two attrition groups. "
        "The mean income is Rs. 85,167.17 for Yes and Rs. 82,670.77 for No. "
        "The inferential test did not find a statistically significant difference.",
    ),
    (
        "09_satisfaction_by_attrition_boxplot.png",
        "Job Satisfaction by Attrition Status",
        "This box plot compares satisfaction ratings across attrition groups. "
        "Both groups have a median rating of 3. The Mann-Whitney test was non-significant.",
    ),
    (
        "10_age_vs_income_scatterplot.png",
        "Age versus Monthly Income",
        "The scatter plot explores the relationship between age and monthly income. "
        "Spearman correlation was 0.0135, indicating a negligible observed association.",
    ),
    (
        "11_spearman_correlation_heatmap.png",
        "Spearman Correlation Heatmap",
        "The heatmap summarizes rank correlations among numerical variables. "
        "Correlation describes association and does not establish causation.",
    ),
]

# Actual group summaries calculated from the cleaned data.
by_attrition = df.groupby("Attrition")[NUMERIC].agg(["count", "mean", "median", "std"])

by_department = df.groupby("Department")[NUMERIC].mean()

category_counts = {
    col: df[col].value_counts()
    for col in ["Gender", "Department", "Education", "Attrition"]
}

descriptive = df[NUMERIC].describe().T

# ==========================================================
# 2. COMMON FORMATTING AND HELPER FUNCTIONS
# ==========================================================

NAVY = "17365D"
BLUE = "2874A6"


def money(value):
    return "Rs. {:,.2f}".format(value)


def pvalue(value):
    return f"{value:.6f}"


def shade_word_cell(cell, fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), fill)
    tc_pr.append(shd)


def word_table(doc, headers, rows):
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER

    for i, heading in enumerate(headers):
        cell = table.rows[0].cells[i]
        cell.text = str(heading)
        shade_word_cell(cell, NAVY)

        for paragraph in cell.paragraphs:
            for run in paragraph.runs:
                run.bold = True
                run.font.color.rgb = RGBColor(255, 255, 255)
                run.font.size = Pt(9)

    for row in rows:
        cells = table.add_row().cells

        for i, value in enumerate(row):
            cells[i].text = str(value)
            cells[i].vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER

            for paragraph in cells[i].paragraphs:
                for run in paragraph.runs:
                    run.font.size = Pt(8)

    doc.add_paragraph()
    return table


def add_word_heading(doc, text, level=1):
    heading = doc.add_heading(text, level=level)
    for run in heading.runs:
        run.font.color.rgb = RGBColor(23, 54, 93)
    return heading


def add_word_bullet(doc, text):
    doc.add_paragraph(text, style="List Bullet")


def pdf_table(headers, rows, widths=None):
    formatted = [[str(x) for x in headers]]
    formatted += [[str(x) for x in row] for row in rows]

    table = Table(formatted, colWidths=widths, repeatRows=1, hAlign="LEFT")

    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#17365D")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 7),
                ("LEADING", (0, 0), (-1, -1), 9),
                ("GRID", (0, 0), (-1, -1), 0.35, colors.grey),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                (
                    "ROWBACKGROUNDS",
                    (0, 1),
                    (-1, -1),
                    [colors.white, colors.HexColor("#F1F4F8")],
                ),
                ("LEFTPADDING", (0, 0), (-1, -1), 5),
                ("RIGHTPADDING", (0, 0), (-1, -1), 5),
                ("TOPPADDING", (0, 0), (-1, -1), 5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
            ]
        )
    )

    return table


def pdf_page_number(canvas, document):
    canvas.saveState()
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(colors.grey)
    canvas.drawString(0.65 * inch, 0.4 * inch, "Week 2 - HR Statistical Analysis")
    canvas.drawRightString(7.85 * inch, 0.4 * inch, f"Page {document.page}")
    canvas.restoreState()


# ==========================================================
# 3. WORD REPORT
# ==========================================================

doc = Document()

section = doc.sections[0]
section.top_margin = DocInches(0.7)
section.bottom_margin = DocInches(0.7)
section.left_margin = DocInches(0.75)
section.right_margin = DocInches(0.75)

styles = doc.styles
styles["Normal"].font.name = "Calibri"
styles["Normal"].font.size = Pt(10)

for style_name in ["Heading 1", "Heading 2", "Heading 3"]:
    styles[style_name].font.name = "Calibri"
    styles[style_name].font.color.rgb = RGBColor(23, 54, 93)

# Cover page
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_before = Pt(100)

run = p.add_run("WEEK 2\n")
run.bold = True
run.font.size = Pt(25)
run.font.color.rgb = RGBColor(23, 54, 93)

run = p.add_run("STATISTICAL ANALYSIS\nAND TREND IDENTIFICATION")
run.bold = True
run.font.size = Pt(21)
run.font.color.rgb = RGBColor(40, 116, 166)

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_before = Pt(25)
r = p.add_run("Human Resources Dataset")
r.bold = True
r.font.size = Pt(16)

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_before = Pt(75)
p.add_run(
    "Internship Project Report\n"
    "Prepared by: __________________________\n"
    "Organization: _________________________\n"
    "Reporting Period: Week 2\n"
    f"Report Date: {datetime.now().strftime('%d %B %Y')}"
)

doc.add_page_break()

# Executive summary
add_word_heading(doc, "1. Executive Summary")

doc.add_paragraph(
    "This report presents a statistical analysis of a cleaned Human Resources "
    "dataset containing 500 employee records and 12 variables. The purpose of "
    "the work was to describe the dataset, examine distributions, identify "
    "potential outliers, explore relationships among variables and conduct "
    "basic inferential statistical tests."
)

doc.add_paragraph(
    "The analysis used descriptive statistics, histograms, box plots, a scatter "
    "plot, a Spearman correlation heatmap, Welch's independent t-test, the "
    "Mann-Whitney U test, the Chi-square test of independence and Spearman "
    "rank correlation. Seven hypothesis tests were evaluated, followed by "
    "Holm multiple-testing correction."
)

doc.add_paragraph(
    "None of the seven tests was statistically significant after Holm "
    "adjustment at the 0.05 significance level. The observed effect sizes "
    "and correlations were small. These findings must be interpreted "
    "cautiously because the dataset contains simulated employee records."
)

# Objectives
add_word_heading(doc, "2. Objectives")

for item in [
    "Calculate measures of central tendency and variability.",
    "Understand the distributions of numerical and categorical variables.",
    "Identify potential outliers using the interquartile range method.",
    "Compare selected HR metrics across attrition groups and departments.",
    "Examine relationships between performance ratings and other HR metrics.",
    "Conduct suitable hypothesis tests and interpret p-values and effect sizes.",
    "Document methodology, limitations and reproducible analysis outputs.",
]:
    add_word_bullet(doc, item)

# Dataset description
add_word_heading(doc, "3. Dataset Description")

doc.add_paragraph(
    f"The analysis dataset contains {len(df)} rows and {len(df.columns)} columns. "
    "It includes employee demographics, department and job role, education, "
    "monthly income, joining date, years at company, performance rating, "
    "job satisfaction and attrition status."
)

word_table(
    doc,
    ["Attribute", "Description"],
    [
        ["Records", len(df)],
        ["Variables", len(df.columns)],
        [
            "Numerical measures",
            "Age, MonthlyIncome, YearsAtCompany, PerformanceRating, JobSatisfaction",
        ],
        ["Categorical measures", "Gender, Department, JobRole, Education, Attrition"],
        ["Date field", "JoiningDate"],
        ["Dataset nature", "Simulated / synthetic"],
    ],
)

add_word_heading(doc, "3.1 Data Quality Audit", 2)

doc.add_paragraph(
    "The cleaned dataset contains no missing cells and no duplicate rows. "
    "EmployeeID contains 500 unique identifiers. The earlier data preparation "
    "stage removed 10 duplicate records and addressed 61 missing cells from "
    "the original 510-row dataset."
)

add_word_heading(doc, "3.2 Dataset Design Considerations", 2)

for item in [
    "Department and JobRole have a one-to-one mapping in this dataset. Their effects cannot be independently separated.",
    "YearsAtCompany is derived from JoiningDate using the reference date 1 January 2026; it is not an independent measurement.",
    "PerformanceRating and JobSatisfaction are ordinal rating variables measured from 1 to 5.",
    "Gender categories and other category frequencies describe this generated dataset and should not be interpreted as population demographics.",
]:
    add_word_bullet(doc, item)

# Methodology
add_word_heading(doc, "4. Statistical Methodology")

method_rows = [
    ["Method", "Purpose and rationale"],
    [
        "Mean and median",
        "Summarize central tendency. Median provides a useful positional measure alongside the mean.",
    ],
    [
        "Standard deviation and variance",
        "Describe the spread of numerical observations.",
    ],
    [
        "Quartiles and IQR",
        "Describe the middle 50% of values and identify potential outliers using 1.5 x IQR bounds.",
    ],
    ["Histograms", "Inspect numerical distributions and frequency patterns."],
    ["Box plots", "Compare distributions and medians across groups."],
    [
        "Scatter plot",
        "Visually explore the relationship between two numerical variables.",
    ],
    [
        "Welch's t-test",
        "Compare two independent means without assuming equal population variances.",
    ],
    [
        "Mann-Whitney U",
        "Compare two independent groups using ranks; useful for ordinal ratings.",
    ],
    [
        "Chi-square test",
        "Test whether two categorical variables are statistically associated.",
    ],
    [
        "Spearman correlation",
        "Measure monotonic rank association, appropriate for ordinal ratings.",
    ],
    [
        "Holm correction",
        "Adjust p-values to control family-wise error across multiple tests.",
    ],
]

word_table(doc, ["Method", "Purpose and rationale"], method_rows[1:])

doc.add_paragraph(
    "The significance level was set at alpha = 0.05. A p-value below this "
    "threshold would indicate evidence against the relevant null hypothesis "
    "before considering multiple-testing adjustment. Final decisions use "
    "Holm-adjusted p-values."
)

doc.add_paragraph(
    "A 95% bootstrap confidence interval was calculated for selected "
    "correlations using 2,000 resamples. The income comparison includes a "
    "95% confidence interval for the mean difference. Confidence intervals "
    "are not available for every test in the exported results."
)

# Descriptive statistics
add_word_heading(doc, "5. Descriptive Statistical Analysis")

desc_rows = []

for variable, row in descriptive.iterrows():
    mean_value = row["mean"]
    median_value = row["50%"]

    if variable == "MonthlyIncome":
        mean_text = money(mean_value)
        median_text = money(median_value)
    else:
        mean_text = f"{mean_value:.2f}"
        median_text = f"{median_value:.2f}"

    desc_rows.append(
        [
            variable,
            int(row["count"]),
            mean_text,
            median_text,
            f"{row['std']:.2f}",
            f"{row['min']:.2f}",
            f"{row['max']:.2f}",
        ]
    )

word_table(
    doc,
    ["Variable", "Count", "Mean", "Median", "Std. Dev.", "Minimum", "Maximum"],
    desc_rows,
)

doc.add_paragraph(
    "Age has a mean of 40.83 years and a median of 41 years. Monthly income "
    "has a mean of Rs. 83,908.99 and a median of Rs. 82,416. Years at company "
    "has a mean of 4.01 years and a median of 4 years. The average performance "
    "rating is 3.16, while average job satisfaction is 3.06."
)

add_word_heading(doc, "5.1 Categorical Frequency Summary", 2)

for variable, counts in category_counts.items():
    doc.add_heading(variable, level=3)

    total = counts.sum()
    rows = [
        [str(category), int(count), f"{count / total * 100:.1f}%"]
        for category, count in counts.items()
    ]

    word_table(doc, ["Category", "Frequency", "Percentage"], rows)

# Group comparisons
add_word_heading(doc, "6. Group-Based Descriptive Analysis")

doc.add_paragraph(
    "The following comparisons are descriptive summaries. Differences in "
    "group averages do not, by themselves, demonstrate statistically "
    "significant differences."
)

rows = []

for group in ["No", "Yes"]:
    if group not in by_attrition.index:
        continue

    data = by_attrition.loc[group]

    rows.append(
        [
            group,
            int(data[("Age", "count")]),
            f"{data[('Age', 'mean')]:.2f}",
            money(data[("MonthlyIncome", "mean")]),
            f"{data[('YearsAtCompany', 'mean')]:.2f}",
            f"{data[('PerformanceRating', 'mean')]:.2f}",
            f"{data[('JobSatisfaction', 'mean')]:.2f}",
        ]
    )

word_table(
    doc,
    [
        "Attrition",
        "N",
        "Mean Age",
        "Mean Income",
        "Mean Tenure",
        "Mean Performance",
        "Mean Satisfaction",
    ],
    rows,
)

doc.add_paragraph(
    "The attrition-Yes group has a mean monthly income of Rs. 85,167.17, "
    "compared with Rs. 82,670.77 in the attrition-No group. Mean tenure is "
    "4.17 years for No and 3.84 years for Yes. Mean job satisfaction is "
    "3.09 for No and 3.03 for Yes. These descriptive differences were not "
    "supported by statistically significant results in the corresponding "
    "tests where tested."
)

add_word_heading(doc, "6.1 Department-Level Summary", 2)

department_rows = []

for department, row in by_department.iterrows():
    department_rows.append(
        [
            department,
            f"{row['Age']:.2f}",
            money(row["MonthlyIncome"]),
            f"{row['YearsAtCompany']:.2f}",
            f"{row['PerformanceRating']:.2f}",
            f"{row['JobSatisfaction']:.2f}",
        ]
    )

word_table(
    doc,
    [
        "Department",
        "Mean Age",
        "Mean Income",
        "Mean Tenure",
        "Mean Performance",
        "Mean Satisfaction",
    ],
    department_rows,
)

doc.add_paragraph(
    "Operations has the highest mean monthly income at approximately "
    "Rs. 89,411.20. HR has the highest mean tenure at approximately "
    "4.31 years. Sales has the lowest mean job satisfaction at approximately "
    "2.71. These are descriptive observations and should not be treated as "
    "evidence of department-level causes."
)

# Outliers
add_word_heading(doc, "7. Potential Outlier Analysis")

outlier_file = OUT_DIR / "potential_outlier_summary.csv"
outliers = pd.read_csv(outlier_file)

outlier_rows = []

for _, row in outliers.iterrows():
    outlier_rows.append(
        [
            row["Variable"],
            f"{row['Q1']:.2f}",
            f"{row['Q3']:.2f}",
            f"{row['IQR']:.2f}",
            int(row["Potential_Outliers"]),
            f"{row['Outlier_Percentage']:.1f}%",
        ]
    )

word_table(
    doc,
    ["Variable", "Q1", "Q3", "IQR", "Potential Outliers", "Percentage"],
    outlier_rows,
)

doc.add_paragraph(
    "No potential outliers were detected in Age, MonthlyIncome or "
    "YearsAtCompany using the conventional 1.5 x IQR rule. This screening "
    "does not prove that every value is correct; it only indicates that "
    "no observations crossed the selected statistical bounds."
)

# Visualizations
add_word_heading(doc, "8. Visual Analysis and Interpretation")

doc.add_paragraph(
    "Eleven visualizations were generated at 300 DPI. Each chart is included "
    "below with an interpretation linked to the dataset and statistical results."
)

for filename, title, interpretation in CHARTS:
    chart_path = IMG_DIR / filename

    if not chart_path.exists():
        raise FileNotFoundError(f"Missing chart: {chart_path}")

    add_word_heading(doc, title, 2)

    paragraph = doc.add_paragraph()
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    paragraph.add_run().add_picture(str(chart_path), width=DocInches(5.8))

    caption = doc.add_paragraph(interpretation)
    caption.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

# Inferential analysis
add_word_heading(doc, "9. Inferential Statistical Analysis")

doc.add_paragraph(
    "Seven hypothesis tests were conducted. The null hypothesis for each "
    "test represents no difference or no association, as appropriate to "
    "the statistical method. The decision rule was based on a 0.05 "
    "significance level and Holm-adjusted p-values."
)

test_rows = []

for _, row in tests.iterrows():
    test_rows.append(
        [
            row["Test"],
            row["Research_Question"],
            f"{row['Test_Statistic']:.4f}",
            f"{row['P_Value']:.6f}",
            f"{row['Effect_Size']:.4f}",
            f"{row['Holm_Adjusted_P']:.4f}",
            "No" if not bool(row["Significant_After_Holm"]) else "Yes",
        ]
    )

word_table(
    doc,
    [
        "Test",
        "Research Question",
        "Statistic",
        "P-value",
        "Effect Size",
        "Holm p",
        "Significant?",
    ],
    test_rows,
)

# Detailed interpretation
for _, row in tests.iterrows():
    add_word_heading(doc, row["Test"], 2)

    doc.add_paragraph(f"Research question: {row['Research_Question']}")

    doc.add_paragraph(
        f"Test statistic = {row['Test_Statistic']:.4f}; "
        f"p-value = {row['P_Value']:.6f}; "
        f"effect size ({row['Effect_Size_Type']}) = "
        f"{row['Effect_Size']:.4f}; "
        f"Holm-adjusted p-value = {row['Holm_Adjusted_P']:.6f}."
    )

    if pd.notna(row["CI_Lower_95"]) and pd.notna(row["CI_Upper_95"]):
        doc.add_paragraph(
            f"Reported 95% confidence interval: "
            f"[{row['CI_Lower_95']:.4f}, {row['CI_Upper_95']:.4f}]."
        )

    doc.add_paragraph(
        "Decision: Fail to reject the null hypothesis at the 0.05 level "
        "after Holm correction. The analysis does not provide sufficient "
        "statistical evidence for the tested difference or association."
    )

# Multiple testing
add_word_heading(doc, "10. Multiple-Testing Correction")

doc.add_paragraph(
    "The Holm step-down procedure was applied to the seven p-values to "
    "control the family-wise error rate. All adjusted p-values were 1.000000 "
    "because even the smallest original p-value was sufficiently large "
    "that its adjusted value reached the upper limit of 1. This is an "
    "expected outcome, not a calculation error."
)

# Findings
add_word_heading(doc, "11. Key Findings")

for item in [
    "The cleaned dataset contains 500 records and 12 variables, with no remaining missing values or duplicate rows.",
    "Mean age was 40.83 years, mean monthly income was Rs. 83,908.99 and mean tenure was 4.01 years.",
    "IT had the largest department group with 97 records; Marketing had the smallest with 68.",
    "The attrition categories were nearly balanced: 248 Yes and 252 No records.",
    "No potential outliers were detected in the three numerical variables screened using the 1.5 x IQR rule.",
    "The seven inferential tests were non-significant after Holm adjustment.",
    "The observed effect sizes and correlations were small in the tested comparisons.",
]:
    add_word_bullet(doc, item)

# Limitations
add_word_heading(doc, "12. Limitations")

for item in [
    "The dataset is simulated and does not represent actual employees or a real organization's workforce.",
    "The random generation process limits the ability to draw meaningful real-world HR conclusions.",
    "The absence of statistically significant results should not be interpreted as proof that no relationships exist.",
    "The sample contains only 500 records and may not represent any external population.",
    "Department and JobRole are perfectly mapped one-to-one, preventing separate estimation of their effects.",
    "YearsAtCompany is derived from JoiningDate using a fixed reference date and is not an independent variable.",
    "The analysis is observational and does not establish causation.",
    "Confidence intervals were not calculated for every inferential test; missing intervals should not be interpreted as zero-width intervals.",
]:
    add_word_bullet(doc, item)

# Conclusion
add_word_heading(doc, "13. Conclusion")

doc.add_paragraph(
    "The Week 2 analysis successfully applied descriptive statistics, "
    "visual exploration, correlation analysis and inferential hypothesis "
    "testing to the cleaned HR dataset. The work produced a structured set "
    "of statistical outputs, eleven visualizations and a consolidated "
    "Excel workbook."
)

doc.add_paragraph(
    "The analysis did not identify statistically significant differences "
    "or associations in the seven tests conducted. Because the dataset is "
    "synthetic, these findings primarily demonstrate the application and "
    "interpretation of statistical techniques rather than provide evidence "
    "about real employee behaviour. A future study using validated real-world "
    "data and a carefully defined sampling process would be required for "
    "actionable HR conclusions."
)

# Reproducibility
add_word_heading(doc, "14. Reproducibility and Project Structure")

doc.add_paragraph(
    "The analysis was performed in Python 3.13 using pandas, NumPy, "
    "Matplotlib, Seaborn and SciPy. Excel output was generated using "
    "openpyxl. The report was generated using python-docx and ReportLab."
)

doc.add_paragraph(
    "The project contains separate folders for the cleaned dataset, "
    "analysis scripts, exported statistical outputs, visualizations "
    "and final reports. The scripts can be rerun from the project directory "
    "to reproduce the analysis, provided the required libraries and "
    "dataset are available."
)

word_table(
    doc,
    ["Folder", "Contents"],
    [
        ["dataset/", "Cleaned HR CSV dataset"],
        ["scripts/", "Python analysis and report-generation scripts"],
        ["outputs/", "Exported statistical summaries and test results"],
        ["visualizations/", "Eleven generated PNG charts"],
        ["reports/", "Excel workbook and final Word/PDF reports"],
    ],
)

doc.add_paragraph("End of Report", style="Subtitle")

doc.save(DOCX_FILE)


# ==========================================================
# 4. PDF REPORT
# ==========================================================

pdf_styles = getSampleStyleSheet()

pdf_styles.add(
    ParagraphStyle(
        name="ReportTitle",
        parent=pdf_styles["Title"],
        fontName="Helvetica-Bold",
        fontSize=21,
        leading=27,
        textColor=colors.HexColor("#17365D"),
        alignment=TA_CENTER,
        spaceAfter=18,
    )
)

pdf_styles.add(
    ParagraphStyle(
        name="SectionHeading",
        parent=pdf_styles["Heading1"],
        fontSize=15,
        leading=19,
        textColor=colors.HexColor("#17365D"),
        spaceBefore=12,
        spaceAfter=8,
    )
)

pdf_styles.add(
    ParagraphStyle(
        name="SubHeading",
        parent=pdf_styles["Heading2"],
        fontSize=11,
        leading=14,
        textColor=colors.HexColor("#2874A6"),
        spaceBefore=8,
        spaceAfter=5,
    )
)

pdf_styles.add(
    ParagraphStyle(
        name="ReportBody",
        parent=pdf_styles["BodyText"],
        fontSize=9,
        leading=13,
        spaceAfter=7,
    )
)

pdf_styles.add(
    ParagraphStyle(
        name="SmallCaption",
        parent=pdf_styles["BodyText"],
        fontSize=8,
        leading=11,
        textColor=colors.HexColor("#444444"),
        spaceAfter=8,
    )
)

story = []


def P(text, style="ReportBody"):
    return Paragraph(str(text), pdf_styles[style])


def pdf_heading(text, level=1):
    style = "SectionHeading" if level == 1 else "SubHeading"
    story.append(P(text, style))


def pdf_bullets(items):
    for item in items:
        story.append(P("&bull; " + item))


def add_pdf_table(headers, rows, widths=None):
    story.append(pdf_table(headers, rows, widths))
    story.append(Spacer(1, 9))


# Cover
story.append(Spacer(1, 1.3 * inch))
story.append(P("WEEK 2", "ReportTitle"))
story.append(P("STATISTICAL ANALYSIS<br/>AND TREND IDENTIFICATION", "ReportTitle"))
story.append(Spacer(1, 0.3 * inch))
story.append(P("Human Resources Dataset", "SubHeading"))
story.append(Spacer(1, 0.7 * inch))
story.append(P("Internship Project Report", "ReportBody"))
story.append(P("Prepared by: __________________________", "ReportBody"))
story.append(P("Organization: _________________________", "ReportBody"))
story.append(P("Reporting Period: Week 2", "ReportBody"))
story.append(P(f"Report Date: {datetime.now().strftime('%d %B %Y')}", "ReportBody"))
story.append(PageBreak())

# Executive summary
pdf_heading("1. Executive Summary")
story.append(
    P(
        f"This report analyses a cleaned simulated HR dataset containing "
        f"{len(df)} records and {len(df.columns)} variables. It applies "
        "descriptive statistics, visual analysis, correlation analysis and "
        "seven inferential statistical tests."
    )
)
story.append(
    P(
        "All seven tests were non-significant after Holm multiple-testing "
        "correction at the 0.05 significance level. The findings should be "
        "understood as an analysis exercise using simulated records, not as "
        "conclusions about a real workforce."
    )
)

pdf_heading("2. Objectives")
pdf_bullets(
    [
        "Summarize central tendency and variability.",
        "Explore numerical distributions and categorical frequencies.",
        "Identify potential outliers using the IQR method.",
        "Compare selected metrics across attrition groups and departments.",
        "Examine relationships involving performance ratings.",
        "Conduct hypothesis tests and interpret p-values and effect sizes.",
        "Document limitations and reproducibility.",
    ]
)

pdf_heading("3. Dataset Description")
story.append(
    P(
        f"The cleaned dataset contains {len(df)} records and {len(df.columns)} "
        "variables. It includes employee demographics, department, job role, "
        "education, income, joining date, tenure, performance, satisfaction "
        "and attrition."
    )
)
add_pdf_table(
    ["Attribute", "Description"],
    [
        ["Records", len(df)],
        ["Variables", len(df.columns)],
        ["Numerical variables", ", ".join(NUMERIC)],
        ["Dataset type", "Simulated / synthetic"],
        ["Missing cells after cleaning", int(df.isna().sum().sum())],
        ["Duplicate rows after cleaning", int(df.duplicated().sum())],
    ],
    [2 * inch, 4.7 * inch],
)

pdf_heading("3.1 Dataset Design Considerations", 2)
pdf_bullets(
    [
        "Department and JobRole have a one-to-one mapping.",
        "YearsAtCompany is derived from JoiningDate using 1 January 2026 as the reference date.",
        "PerformanceRating and JobSatisfaction are ordinal scales from 1 to 5.",
        "Category frequencies describe only this simulated dataset.",
    ]
)

pdf_heading("4. Statistical Methodology")
add_pdf_table(
    ["Method", "Purpose"],
    [
        ["Mean and median", "Summarize central tendency."],
        ["Standard deviation and variance", "Measure variability."],
        ["Quartiles and IQR", "Describe spread and screen for potential outliers."],
        [
            "Histograms and box plots",
            "Explore distributions and group differences visually.",
        ],
        ["Welch's t-test", "Compare two independent group means."],
        ["Mann-Whitney U", "Compare two independent distributions using ranks."],
        ["Chi-square test", "Test association between categorical variables."],
        ["Spearman correlation", "Measure monotonic rank association."],
        ["Holm correction", "Adjust p-values for multiple hypothesis tests."],
    ],
    [2 * inch, 4.7 * inch],
)

story.append(
    P(
        "The significance threshold was 0.05. Selected correlations used "
        "2,000 bootstrap repetitions to estimate 95% confidence intervals. "
        "The income comparison includes a 95% confidence interval for its "
        "mean difference. Not all tests have confidence intervals in the "
        "exported results."
    )
)

pdf_heading("5. Descriptive Statistical Analysis")
desc_rows = []

for variable, row in descriptive.iterrows():
    mean_value = (
        money(row["mean"]) if variable == "MonthlyIncome" else f"{row['mean']:.2f}"
    )
    median_value = (
        money(row["50%"]) if variable == "MonthlyIncome" else f"{row['50%']:.2f}"
    )

    desc_rows.append(
        [variable, int(row["count"]), mean_value, median_value, f"{row['std']:.2f}"]
    )

add_pdf_table(
    ["Variable", "Count", "Mean", "Median", "Std. Dev."],
    desc_rows,
    [1.6 * inch, 0.65 * inch, 1.55 * inch, 1.45 * inch, 1.1 * inch],
)

story.append(
    P(
        "Mean age is 40.83 years; mean monthly income is Rs. 83,908.99; "
        "mean tenure is 4.01 years; mean performance rating is 3.16; "
        "and mean job satisfaction is 3.06."
    )
)

pdf_heading("5.1 Categorical Frequency Summary", 2)

for variable, counts in category_counts.items():
    pdf_heading(variable, 2)
    total = counts.sum()

    rows = [
        [str(category), int(count), f"{count / total * 100:.1f}%"]
        for category, count in counts.items()
    ]

    add_pdf_table(
        ["Category", "Frequency", "Percentage"],
        rows,
        [2.4 * inch, 1.2 * inch, 1.3 * inch],
    )

pdf_heading("6. Group-Based Descriptive Analysis")
group_rows = []

for group in ["No", "Yes"]:
    if group in by_attrition.index:
        data = by_attrition.loc[group]
        group_rows.append(
            [
                group,
                int(data[("Age", "count")]),
                f"{data[('Age', 'mean')]:.2f}",
                money(data[("MonthlyIncome", "mean")]),
                f"{data[('YearsAtCompany', 'mean')]:.2f}",
                f"{data[('JobSatisfaction', 'mean')]:.2f}",
            ]
        )

add_pdf_table(
    ["Attrition", "N", "Mean Age", "Mean Income", "Mean Tenure", "Mean Satisfaction"],
    group_rows,
    [0.9 * inch, 0.45 * inch, 0.8 * inch, 1.35 * inch, 0.85 * inch, 1.25 * inch],
)

story.append(
    P(
        "The attrition-Yes group has mean income of Rs. 85,167.17, compared "
        "with Rs. 82,670.77 for No. Mean tenure is 4.17 years for No and "
        "3.84 years for Yes. Mean satisfaction is 3.09 for No and 3.03 for Yes. "
        "These are descriptive comparisons."
    )
)

pdf_heading("6.1 Department-Level Summary", 2)
department_rows = []

for department, row in by_department.iterrows():
    department_rows.append(
        [
            department,
            f"{row['Age']:.2f}",
            money(row["MonthlyIncome"]),
            f"{row['YearsAtCompany']:.2f}",
            f"{row['JobSatisfaction']:.2f}",
        ]
    )

add_pdf_table(
    ["Department", "Mean Age", "Mean Income", "Mean Tenure", "Mean Satisfaction"],
    department_rows,
    [1.15 * inch, 0.85 * inch, 1.55 * inch, 1.0 * inch, 1.4 * inch],
)

story.append(
    P(
        "Operations has the highest mean income at approximately Rs. 89,411.20. "
        "HR has the highest mean tenure at approximately 4.31 years. Sales has "
        "the lowest mean satisfaction at approximately 2.71. These differences "
        "are descriptive and do not establish causes."
    )
)

pdf_heading("7. Potential Outlier Analysis")
outlier_rows = []

for _, row in outliers.iterrows():
    outlier_rows.append(
        [
            row["Variable"],
            f"{row['Q1']:.2f}",
            f"{row['Q3']:.2f}",
            f"{row['IQR']:.2f}",
            int(row["Potential_Outliers"]),
        ]
    )

add_pdf_table(
    ["Variable", "Q1", "Q3", "IQR", "Potential Outliers"],
    outlier_rows,
    [1.5 * inch, 1.0 * inch, 1.0 * inch, 1.0 * inch, 1.3 * inch],
)

story.append(
    P(
        "No potential outliers were detected in Age, MonthlyIncome or "
        "YearsAtCompany using the 1.5 x IQR rule. This screening does not "
        "prove that all observations are correct."
    )
)

# Charts
pdf_heading("8. Visual Analysis and Interpretation")
story.append(
    P(
        "The following eleven visualizations were generated at 300 DPI. "
        "Each chart is presented with its interpretation."
    )
)

for filename, title, interpretation in CHARTS:
    chart_path = IMG_DIR / filename

    if not chart_path.exists():
        raise FileNotFoundError(f"Missing chart: {chart_path}")

    story.append(P(title, "SubHeading"))

    chart = Image(str(chart_path))
    chart._restrictSize(6.5 * inch, 4.3 * inch)

    story.append(chart)
    story.append(P(interpretation, "SmallCaption"))
    story.append(Spacer(1, 8))

pdf_heading("9. Inferential Statistical Analysis")

story.append(
    P(
        "Seven hypothesis tests were conducted. The null hypothesis represents "
        "no difference or no association for the relevant test. Final decisions "
        "use Holm-adjusted p-values at the 0.05 significance level."
    )
)

test_pdf_rows = []

for _, row in tests.iterrows():
    test_pdf_rows.append(
        [
            row["Test"],
            f"{row['Test_Statistic']:.3f}",
            f"{row['P_Value']:.4f}",
            f"{row['Effect_Size']:.3f}",
            f"{row['Holm_Adjusted_P']:.3f}",
            "No" if not bool(row["Significant_After_Holm"]) else "Yes",
        ]
    )

add_pdf_table(
    ["Test", "Statistic", "P-value", "Effect", "Holm p", "Significant?"],
    test_pdf_rows,
    [1.55 * inch, 0.75 * inch, 0.85 * inch, 0.75 * inch, 0.8 * inch, 0.85 * inch],
)

for _, row in tests.iterrows():
    pdf_heading(row["Test"], 2)

    story.append(
        P(
            f"Research question: {row['Research_Question']}<br/>"
            f"Test statistic: {row['Test_Statistic']:.4f}<br/>"
            f"P-value: {row['P_Value']:.6f}<br/>"
            f"Effect size ({row['Effect_Size_Type']}): {row['Effect_Size']:.4f}<br/>"
            f"Holm-adjusted p-value: {row['Holm_Adjusted_P']:.6f}"
        )
    )

    if pd.notna(row["CI_Lower_95"]) and pd.notna(row["CI_Upper_95"]):
        story.append(
            P(
                f"Reported 95% confidence interval: "
                f"[{row['CI_Lower_95']:.4f}, {row['CI_Upper_95']:.4f}]."
            )
        )

    story.append(
        P(
            "Decision: Fail to reject the null hypothesis after Holm correction. "
            "The result does not provide sufficient statistical evidence for "
            "the tested difference or association."
        )
    )

pdf_heading("10. Multiple-Testing Correction")
story.append(
    P(
        "The Holm step-down procedure was applied to all seven p-values. "
        "All adjusted p-values were 1.000000. This is expected because the "
        "smallest original p-value was already sufficiently large for the "
        "adjusted value to reach 1."
    )
)

pdf_heading("11. Key Findings")
pdf_bullets(
    [
        "The cleaned dataset contains 500 records and 12 variables.",
        "No missing values or duplicate rows remain in the cleaned dataset.",
        "Mean age was 40.83 years and mean monthly income was Rs. 83,908.99.",
        "IT had the largest department group with 97 records.",
        "The attrition groups were nearly balanced.",
        "No potential outliers were detected in the three screened variables.",
        "All seven hypothesis tests were non-significant after Holm adjustment.",
        "The observed effects and correlations were small.",
    ]
)

pdf_heading("12. Limitations")
pdf_bullets(
    [
        "The dataset is simulated and does not represent actual employees.",
        "The generated data limits real-world HR interpretation.",
        "Non-significant results do not prove that relationships are absent.",
        "Department and JobRole have a one-to-one mapping.",
        "YearsAtCompany is derived from JoiningDate.",
        "The analysis is observational and does not establish causation.",
        "Confidence intervals are not available for every test.",
    ]
)

pdf_heading("13. Conclusion")
story.append(
    P(
        "The analysis successfully applied descriptive statistics, data "
        "visualization, correlation analysis and inferential hypothesis testing "
        "to the cleaned HR dataset. It produced a set of statistical outputs, "
        "eleven charts and a consolidated Excel workbook."
    )
)
story.append(
    P(
        "No statistically significant differences or associations were "
        "identified in the seven tests. Since the dataset is simulated, "
        "these results demonstrate statistical analysis methods rather than "
        "provide evidence about a real workforce. A future study using "
        "validated real-world data would be required for actionable HR conclusions."
    )
)

pdf_heading("14. Reproducibility and Project Structure")
story.append(
    P(
        "The analysis was performed using Python 3.13, pandas, NumPy, "
        "Matplotlib, Seaborn, SciPy, openpyxl, python-docx and ReportLab."
    )
)

add_pdf_table(
    ["Folder", "Contents"],
    [
        ["dataset/", "Cleaned HR dataset"],
        ["scripts/", "Analysis and report-generation scripts"],
        ["outputs/", "Statistical CSV outputs"],
        ["visualizations/", "Eleven PNG charts"],
        ["reports/", "Excel workbook and final reports"],
    ],
    [1.5 * inch, 5.1 * inch],
)

story.append(Spacer(1, 15))
story.append(P("END OF REPORT", "SubHeading"))


# ==========================================================
# 5. GENERATE PDF AND WORD FILES
# ==========================================================

pdf = SimpleDocTemplate(
    str(PDF_FILE),
    pagesize=A4,
    rightMargin=0.65 * inch,
    leftMargin=0.65 * inch,
    topMargin=0.65 * inch,
    bottomMargin=0.65 * inch,
    title="Week 2 HR Statistical Analysis Report",
    author="Internship Project",
)

pdf.build(story, onFirstPage=pdf_page_number, onLaterPages=pdf_page_number)

print("\n" + "=" * 65)
print("FINAL REPORTS GENERATED SUCCESSFULLY")
print("=" * 65)

print(f"\nWord report: {DOCX_FILE}")
print(f"PDF report:  {PDF_FILE}")

print(f"\nDataset records: {len(df)}")
print(f"Variables: {len(df.columns)}")
print(f"Hypothesis tests: {len(tests)}")
print(f"Charts included: {len(CHARTS)}")

print("\nPlease review both reports before submission.")
