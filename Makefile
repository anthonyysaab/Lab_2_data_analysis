PYTHON ?= ./.venv/Scripts/python.exe

.PHONY: all report presentation get_data/download clean validate audit inspect pipeline export_csv

all: report

report:
	quarto render report.qmd

presentation:
	quarto render presentation.qmd

get_data/download:
	$(PYTHON) src/get_data/download/fetch_non_municipal_data.py
	$(PYTHON) src/get_data/download/download_datagouv_candidats_results.py
	$(PYTHON) src/get_data/download/extract_municipales_datagouv.py

clean:
	$(PYTHON) src/get_data/clean/clean_election_results.py
	$(PYTHON) src/get_data/clean/clean_municipal_results.py
	$(PYTHON) src/get_data/clean/build_clean_results.py

validate:
	$(PYTHON) src/get_data/validation/validate_clean_election_results.py

audit:
	$(PYTHON) src/get_data/audit/audit_raw_to_clean_cases.py

inspect:
	$(PYTHON) src/get_data/inspect/inspect_raw_datasets.py
	$(PYTHON) src/get_data/inspect/verify_parquet_metadata.py
	$(PYTHON) src/get_data/validation/inspect_validation_problems.py

pipeline: get_data/download clean validate audit

export_csv:
	$(PYTHON) src/export_clean_csv.py
