# Project 01 – EduInsight
## Student Performance Analysis

**JIT ACM 15 Days Dev Challenge 2026**  
**Domain: Data Science** · **Difficulty: Beginner**

## Project Overview

What can a submission date tell us about a student's experience in a course? EduInsight brings together five tables from The Open University. Start by reading each table, then choose a question about enrolment, assessments or academic outcomes.

## Problem Statement

A student can take several courses or repeat a course. A single assessment score describes only one part of that history. Explore how performance varies across course offerings and submission patterns. Explain what the records support and where the evidence is limited.

## Objectives

- Distinguish a student, a course enrolment and an assessment submission.
- Identify data quality concerns and explain how they affect comparisons.
- Communicate a finding through a clear chart and a short interpretation.

## Technology Stack

Python 3, pandas and NumPy for working with tables, Matplotlib and Seaborn for charts, and Jupyter Notebook with IPython kernel support.

## Dataset Information

The five original Open University Learning Analytics Dataset (OULAD) files are included in `data/raw/`. A **module** is a course. A **presentation** is one offering of that course. See the [data dictionary](data/DATASET.md) for field meanings, units and identifiers.

## Dataset File Descriptions

| File | What a row describes |
| --- | --- |
| [studentInfo.csv](data/raw/studentInfo.csv) | A student's background and outcome for a course offering |
| [studentAssessment.csv](data/raw/studentAssessment.csv) | A student's record for an assessment |
| [assessments.csv](data/raw/assessments.csv) | An assessment, its deadline and its weight |
| [courses.csv](data/raw/courses.csv) | A course offering and its duration |
| [studentRegistration.csv](data/raw/studentRegistration.csv) | A student's registration and withdrawal dates for an offering |

## Project Structure

```text
EduInsight/
├── data/
│   ├── raw/
│   │   ├── studentInfo.csv
│   │   ├── studentAssessment.csv
│   │   ├── assessments.csv
│   │   ├── courses.csv
│   │   └── studentRegistration.csv
│   ├── processed/
│   │   └── .gitkeep
│   └── DATASET.md
├── notebooks/
│   └── EduInsight.ipynb
├── src/
│   └── load_data.py
├── reports/
│   └── figures/
│       └── .gitkeep
├── requirements.txt
└── README.md
```

## Getting Started

Use Python 3.11 or 3.12 for a straightforward setup. From the repository root, run the commands for your system.

**Windows PowerShell**

```powershell
cd Project-01-EduInsight
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

**Linux or macOS**

```bash
cd Project-01-EduInsight
python3 -m venv .venv
source .venv/bin/activate
```

## Installation

With the environment active, install the packages from the project directory.

```bash
python -m pip install -r requirements.txt
```

## Running the Notebook

```bash
jupyter notebook notebooks/EduInsight.ipynb
```

In VS Code, open [EduInsight.ipynb](notebooks/EduInsight.ipynb) with the Python and Jupyter extensions installed. Choose the project's `.venv` interpreter under **Select Kernel**.

Run sections 4–8 in order with **Shift + Enter**. Check that each of the five tables has a preview, dimensions and a list of column names.

## Existing Functionality

The [loader](src/load_data.py) checks each file path and reads the tables separately. The notebook displays the first five rows of each table, its shape and its original column names.

## Contribution Opportunities

| Area | Questions or tasks to explore |
| --- | --- |
| Data quality | Which records need closer inspection for missing, repeated or inconsistent values? |
| Preparation | Document type corrections, category conventions or integration decisions. |
| Descriptive statistics | Describe the centre and spread of scores or the distribution of study credits. |
| Student outcomes | How do outcomes vary with previous attempts or age group? |
| Submissions | How does submission timing vary by assessment type? |
| Courses | Compare enrolment, withdrawal or completion across offerings. |
| Communication | Improve chart labels, explain a limitation or clarify the data dictionary. |

## Expected Learning Outcomes

By contributing, you can practise reading unfamiliar CSV files, choosing appropriate comparisons, checking assumptions and explaining results in language a classmate can follow.

## Dataset Attribution

Jakub Kuzilek, Martin Hlosta and Zdenek Zdrahal (2015). [Open University Learning Analytics dataset](https://doi.org/10.24432/C5KK69). UCI Machine Learning Repository. [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). This project includes five unchanged files from the release.

## Contribution Guidelines

1. Check existing GitHub issues for overlap. Describe the question or improvement you want to tackle.
2. Keep your change focused. Preserve `data/raw/` and use `data/processed/` for derived tables and `reports/figures/` for charts.
3. Restart the kernel and run the notebook in order. Clear saved outputs and exclude local environments and caches.
4. Open a pull request describing the change, how you tested it and any assumptions. Link the relevant issue if available. Your pull request is your submission.
## Key Data Quality Checks & Limitations

Before comparing student performance across courses, keep these checks in mind:

- **Missing values:** Check `studentInfo.csv` (e.g., `imd_band`), `studentAssessment.csv` (`score`), and `studentRegistration.csv` (`date_unregistration`) for blank or null entries before calculating averages.
- **Unit of analysis:** A single student (`id_student`) can enroll in multiple modules or repeat a presentation. Group carefully by `(id_student, code_module, code_presentation)` to avoid double-counting.
- **Withdrawn students:** Students with a `date_unregistration` value may have incomplete assessment records, which can skew score comparisons if treated the same as students who finished the offering.
- **Assessment weights:** Exam and assignment weights in `assessments.csv` vary by module presentation, so raw scores should not be averaged directly without accounting for `weight`.
