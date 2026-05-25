"""Regression dataset checks for the homework specification."""

from __future__ import annotations

import pandas as pd


DEFAULT_RESPONSE_DATASET = "elections-legislatives-2024-1ertour"
AVAILABLE_LEGISLATIVE_DATASET = "elections-legislatives-2025-1ertour"

PREDICTOR_DATASETS = [
    "elections-presidentielles-2017-1ertour",
    "elections-presidentielles-2017-2emetour",
    "elections-presidentielles-2022-2emetour",
    "elections-europeennes-2019",
    "elections-regionales-2021-1ertour",
    "elections-regionales-2021-2emetour",
    "elections-europeennes-2024",
]


def regression_input_status(
    wide: pd.DataFrame,
    response_dataset: str = DEFAULT_RESPONSE_DATASET,
    predictor_datasets: list[str] | None = None,
) -> pd.DataFrame:
    """Report whether the requested regression response and predictors exist."""

    if predictor_datasets is None:
        predictor_datasets = PREDICTOR_DATASETS

    available = set(wide["dataset_id"].dropna().astype(str).unique())
    rows = [
        {
            "role": "response",
            "dataset_id": response_dataset,
            "available": response_dataset in available,
            "note": "homework requested target",
        }
    ]

    if response_dataset not in available and AVAILABLE_LEGISLATIVE_DATASET in available:
        rows.append(
            {
                "role": "available_legislative_alternative",
                "dataset_id": AVAILABLE_LEGISLATIVE_DATASET,
                "available": True,
                "note": "present in current OpenData Paris cache, but not the requested 2024 target",
            }
        )

    rows.extend(
        {
            "role": "predictor",
            "dataset_id": dataset_id,
            "available": dataset_id in available,
            "note": "candidate explanatory election",
        }
        for dataset_id in predictor_datasets
    )

    return pd.DataFrame(rows)


def regression_ready(status: pd.DataFrame) -> bool:
    """Return True only when the requested response and all predictors exist."""

    response_ok = bool(status.loc[status["role"] == "response", "available"].all())
    predictors_ok = bool(status.loc[status["role"] == "predictor", "available"].all())
    return response_ok and predictors_ok
