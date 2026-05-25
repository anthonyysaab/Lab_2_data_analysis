# Paris Election Results: SVD Methods and Elections Data

This repository contains a reproducible pipeline and analysis for Paris polling-station election results.

## Project Scope

The homework asks for:

- a data gathering and cleaning pipeline;
- cleaned voting data in a useful analysis format;
- PCA/SVD on election vote-share matrices;
- CCA comparisons between elections;
- clustering of polling stations;
- a regression task using the first round of the 2024 legislative election as response data.

The current OpenData Paris cache contains `elections-legislatives-2025-1ertour`, not `elections-legislatives-2024-1ertour`. The report therefore documents the regression task as blocked until the requested 2024 legislative response file is available.

## Environment

Use the project virtual environment:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

## Reproduce the Data Pipeline

Run from the project root:

```powershell
.\run_pipeline.ps1
```

Equivalent staged commands:

```powershell
.\.venv\Scripts\python.exe .\src\get_data\download\fetch_non_municipal_data.py
.\.venv\Scripts\python.exe .\src\get_data\download\download_datagouv_candidats_results.py
.\.venv\Scripts\python.exe .\src\get_data\download\extract_municipales_datagouv.py
.\.venv\Scripts\python.exe .\src\get_data\clean\clean_election_results.py
.\.venv\Scripts\python.exe .\src\get_data\clean\clean_municipal_results.py
.\.venv\Scripts\python.exe .\src\get_data\clean\build_clean_results.py
.\.venv\Scripts\python.exe .\src\get_data\validation\validate_clean_election_results.py
.\.venv\Scripts\python.exe .\src\get_data\audit\audit_raw_to_clean_cases.py
```

Export CSV files for the Quarto report:

```powershell
.\.venv\Scripts\python.exe .\src\export_clean_csv.py
```

## Main Outputs

- `data/clean/election_results_long.parquet`: candidate/list-level clean table.
- `data/clean/election_results_wide_vote_share.parquet`: polling-station x candidate/list vote-share matrix for PCA/SVD, CCA, and clustering.
- `data/validation/validation_summary.csv`: validation checks.
- `data/audit/raw_to_clean_case_audit_summary.csv`: strict raw-to-clean audit.

Current validated outputs:

- long table: 220,404 rows;
- wide table: 19,748 rows;
- raw-to-clean audit: 0 missing, 0 extra, 0 vote-value mismatches, 0 duplicate clean cases.

Known source anomalies remain in `elections-presidentielles-2017-1ertour` for bureaux `12-8` and `13-21`; these are source consistency checks, not extraction failures.

## Render

```powershell
quarto render report.qmd
quarto render presentation.qmd
```

The `Makefile` also exposes `report`, `presentation`, `pipeline`, `validate`, `audit`, and `export_csv` targets.
