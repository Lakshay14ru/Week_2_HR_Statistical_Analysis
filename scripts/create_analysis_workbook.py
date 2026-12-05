from pathlib import Path
from datetime import datetime

import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from openpyxl.drawing.image import Image as XLImage

# --------------------------------------------------
# 1. PROJECT PATHS
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parents[1]

DATASET_DIR = BASE_DIR / "dataset"
OUTPUT_DIR = BASE_DIR / "outputs"
VISUAL_DIR = BASE_DIR / "visualizations"
REPORT_DIR = BASE_DIR / "reports"

REPORT_DIR.mkdir(exist_ok=True)

OUTPUT_FILE = REPORT_DIR / "Week_2_HR_Statistical_Analysis.xlsx"


# --------------------------------------------------
# 2. WORKBOOK DESIGN
# --------------------------------------------------

NAVY = "17365D"
BLUE = "2874A6"
LIGHT_BLUE = "D9EAF7"
WHITE = "FFFFFF"
GREY = "F2F4F7"

wb = Workbook()

overview = wb.active
overview.title = "Overview"


def style_sheet(ws):
    """Apply consistent professional formatting."""

    ws.freeze_panes = "A2"
    ws.sheet_view.showGridLines = False

    if ws.max_row >= 1 and ws.max_column >= 1:
        ws.auto_filter.ref = ws.dimensions

    for cell in ws[1]:
        cell.fill = PatternFill("solid", fgColor=NAVY)
        cell.font = Font(bold=True, color=WHITE, size=10)
        cell.alignment = Alignment(
            horizontal="center", vertical="center", wrap_text=True
        )

    ws.row_dimensions[1].height = 30

    for row in ws.iter_rows(min_row=2):
        for cell in row:
            cell.alignment = Alignment(vertical="center", wrap_text=True)

            if cell.row % 2 == 0:
                cell.fill = PatternFill("solid", fgColor=GREY)

    for column_cells in ws.columns:
        column_letter = get_column_letter(column_cells[0].column)

        max_length = 0

        for cell in column_cells:
            value = str(cell.value or "")
            max_length = max(max_length, len(value))

        ws.column_dimensions[column_letter].width = min(max(max_length + 3, 14), 38)


# --------------------------------------------------
# 3. OVERVIEW SHEET
# --------------------------------------------------

overview.sheet_view.showGridLines = False

overview.merge_cells("A1:F1")
overview["A1"] = "WEEK 2 - HR STATISTICAL ANALYSIS"
overview["A1"].font = Font(bold=True, size=18, color=WHITE)
overview["A1"].fill = PatternFill("solid", fgColor=NAVY)
overview["A1"].alignment = Alignment(horizontal="center", vertical="center")
overview.row_dimensions[1].height = 38

overview_data = [
    ["Project Information", "Details"],
    ["Project", "Statistical Analysis & Trend Identification"],
    ["Dataset", "Cleaned HR Employee Dataset"],
    ["Total Records", 500],
    ["Total Variables", 12],
    ["Statistical Tests", 7],
    ["Visualizations", 11],
    ["Dataset Type", "Simulated / Synthetic HR Dataset"],
    ["Analysis Date", datetime.now().strftime("%d-%m-%Y")],
    ["", ""],
    ["Analysis Components", "Description"],
    ["Data Audit", "Missing values, duplicates and variable profiles"],
    [
        "Descriptive Analysis",
        "Mean, median, standard deviation and frequency summaries",
    ],
    ["Distribution Analysis", "Histograms, box plots and categorical distributions"],
    ["Correlation Analysis", "Spearman rank correlation"],
    ["Inferential Analysis", "Welch t-test, Mann-Whitney U and Chi-square tests"],
    ["Multiple Testing", "Holm adjustment for seven hypothesis tests"],
    ["Effect Sizes", "Hedges' g, rank-biserial correlation and Cramer's V"],
    ["Confidence Intervals", "95% intervals where calculated"],
    ["", ""],
    ["Important Interpretation Notes", ""],
    ["1", "A non-significant result does not prove that no relationship exists."],
    ["2", "Statistical association does not establish causation."],
    ["3", "The dataset is simulated and does not represent actual employees."],
    ["4", "Department and JobRole have a one-to-one mapping in this dataset."],
    ["5", "YearsAtCompany is derived from JoiningDate."],
    ["6", "PerformanceRating and JobSatisfaction are ordinal rating scales."],
]

for row in overview_data:
    overview.append(row)

for cell in overview[2]:
    cell.fill = PatternFill("solid", fgColor=BLUE)
    cell.font = Font(bold=True, color=WHITE)

for row_number in [12, 22]:
    for cell in overview[row_number]:
        cell.fill = PatternFill("solid", fgColor=BLUE)
        cell.font = Font(bold=True, color=WHITE)

overview.column_dimensions["A"].width = 32
overview.column_dimensions["B"].width = 95

for row in overview.iter_rows(min_row=2):
    for cell in row:
        cell.alignment = Alignment(vertical="center", wrap_text=True)

overview.freeze_panes = "A2"


# --------------------------------------------------
# 4. CLEANED DATASET
# --------------------------------------------------

dataset_file = DATASET_DIR / "cleaned_hr_dataset.csv"

df = pd.read_csv(dataset_file)

ws = wb.create_sheet("Cleaned_Data")

for row in [df.columns.tolist()] + df.values.tolist():
    ws.append([None if pd.isna(value) else value for value in row])

style_sheet(ws)


# --------------------------------------------------
# 5. IMPORT ALL STATISTICAL OUTPUT CSV FILES
# --------------------------------------------------

csv_sheets = {
    "column_information.csv": "Column_Info",
    "missing_value_report.csv": "Missing_Values",
    "numerical_variable_profile.csv": "Audit_Numeric",
    "categorical_variable_profile.csv": "Audit_Categorical",
    "descriptive_statistics.csv": "Descriptive_Stats",
    "categorical_frequency_summary.csv": "Category_Frequency",
    "descriptive_by_attrition.csv": "By_Attrition",
    "descriptive_by_department.csv": "By_Department",
    "potential_outlier_summary.csv": "Outliers",
    "spearman_correlation_matrix.csv": "Correlation",
    "attrition_department_contingency.csv": "Attrition_Crosstab",
    "inferential_test_results.csv": "Inferential_Tests",
}

for filename, sheet_name in csv_sheets.items():

    csv_path = OUTPUT_DIR / filename

    if not csv_path.exists():
        raise FileNotFoundError(f"Required output file missing: {csv_path}")

    data = pd.read_csv(csv_path)

    ws = wb.create_sheet(sheet_name)

    for row in [data.columns.tolist()] + data.values.tolist():
        ws.append([None if pd.isna(value) else value for value in row])

    style_sheet(ws)


# --------------------------------------------------
# 6. METHODOLOGY SHEET
# --------------------------------------------------

methodology = wb.create_sheet("Methodology")

methodology_rows = [
    ["Method", "Purpose", "Interpretation / Consideration"],
    ["Mean", "Measures arithmetic average.", "Sensitive to extreme values."],
    [
        "Median",
        "Measures central position.",
        "Useful for skewed data and ordinal ratings.",
    ],
    [
        "Standard Deviation",
        "Measures spread around the mean.",
        "Larger values indicate greater variability.",
    ],
    ["Variance", "Measures squared dispersion.", "Expressed in squared units."],
    [
        "IQR",
        "Measures the middle 50% spread.",
        "Potential outliers are flagged using the 1.5 x IQR rule.",
    ],
    [
        "Histogram",
        "Displays numerical data distribution.",
        "Shows frequency patterns and possible skewness.",
    ],
    [
        "Box Plot",
        "Displays median, quartiles and potential outliers.",
        "Useful for comparing groups.",
    ],
    [
        "Scatter Plot",
        "Displays the relationship between two numerical variables.",
        "A visual pattern does not establish causation.",
    ],
    [
        "Welch's t-test",
        "Compares two independent group means.",
        "Does not require equal group variances.",
    ],
    [
        "Mann-Whitney U",
        "Compares two independent group distributions.",
        "A rank-based non-parametric test.",
    ],
    [
        "Chi-square Test",
        "Tests association between categorical variables.",
        "Expected cell frequencies should be sufficiently large.",
    ],
    [
        "Spearman Correlation",
        "Measures monotonic rank association.",
        "Suitable for ordinal ratings and non-linear monotonic relationships.",
    ],
    [
        "Hedges' g",
        "Measures standardized difference between two means.",
        "Includes a small-sample correction.",
    ],
    [
        "Cramer's V",
        "Measures association strength between categorical variables.",
        "Ranges from 0 to 1.",
    ],
    [
        "Holm Correction",
        "Controls family-wise error across multiple tests.",
        "Adjusted p-values are used for final significance decisions.",
    ],
    [
        "Bootstrap Confidence Interval",
        "Estimates uncertainty through repeated resampling.",
        "This analysis uses 2,000 bootstrap repetitions.",
    ],
]

for row in methodology_rows:
    methodology.append(row)

style_sheet(methodology)


# --------------------------------------------------
# 7. VISUALIZATIONS SHEET
# --------------------------------------------------

charts_ws = wb.create_sheet("Charts")
charts_ws.sheet_view.showGridLines = False

charts_ws["A1"] = "STATISTICAL VISUALIZATIONS"
charts_ws["A1"].font = Font(bold=True, size=16, color=WHITE)
charts_ws["A1"].fill = PatternFill("solid", fgColor=NAVY)
charts_ws["A1"].alignment = Alignment(horizontal="center")

charts_ws.column_dimensions["A"].width = 75

chart_files = sorted(VISUAL_DIR.glob("*.png"))

if not chart_files:
    raise FileNotFoundError("No visualization PNG files found.")

current_row = 3

for chart_path in chart_files:

    charts_ws.cell(row=current_row, column=1, value=chart_path.name)

    charts_ws.cell(row=current_row, column=1).font = Font(
        bold=True, size=12, color=NAVY
    )

    image = XLImage(str(chart_path))

    image.width = 480
    image.height = 288

    charts_ws.add_image(image, f"A{current_row + 1}")

    for r in range(current_row + 1, current_row + 19):
        charts_ws.row_dimensions[r].height = 15

    current_row += 20


# --------------------------------------------------
# 8. FINAL WORKBOOK FORMATTING AND SAVE
# --------------------------------------------------

for ws in wb.worksheets:
    ws.sheet_view.zoomScale = 90

wb.save(OUTPUT_FILE)

print("=" * 65)
print("EXCEL ANALYSIS WORKBOOK CREATED SUCCESSFULLY")
print("=" * 65)

print(f"\nOutput file: {OUTPUT_FILE}")
print(f"Dataset records: {len(df)}")
print(f"Statistical output sheets: {len(csv_sheets)}")
print(f"Charts embedded: {len(chart_files)}")
print(f"Total worksheets: {len(wb.sheetnames)}")

print("\nWorksheet names:")

for sheet in wb.sheetnames:
    print("-", sheet)

print("\nWorkbook generation completed.")
