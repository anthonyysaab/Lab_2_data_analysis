"""Clustering utilities for polling-station vote-share profiles."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import pandas as pd
from sklearn.cluster import AgglomerativeClustering, KMeans
from sklearn.metrics import adjusted_rand_score, silhouette_score
from sklearn.preprocessing import StandardScaler

from matrix_factorization import WIDE_CSV, election_matrix, load_wide_results


@dataclass(frozen=True)
class ClusteringResult:
    """Container for clustering labels and comparison tables."""

    labels: pd.DataFrame
    summary: pd.DataFrame
    agreement: pd.DataFrame


def _standardized_election_matrix(
    wide: pd.DataFrame,
    dataset_id: str,
    min_total_share: float = 0.002,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    metadata, X = election_matrix(wide, dataset_id, min_total_share=min_total_share)
    scaler = StandardScaler()
    Z = pd.DataFrame(scaler.fit_transform(X), columns=X.columns, index=X.index)
    return metadata.reset_index(drop=True), Z.reset_index(drop=True)


def cluster_polling_stations(
    wide: pd.DataFrame,
    dataset_id: str,
    *,
    n_clusters: int = 5,
    random_state: int = 42,
    min_total_share: float = 0.002,
) -> ClusteringResult:
    """Cluster polling stations for one election using candidate vote shares.

    The clustering unit is a polling station in one election, not a
    candidate-level row. This matches the homework request to compare polling
    stations by their vote-share profiles.
    """

    metadata, Z = _standardized_election_matrix(
        wide,
        dataset_id,
        min_total_share=min_total_share,
    )

    labels = metadata[["dataset_id", "id_bvote", "num_arrond", "nb_exprim"]].copy()

    models = {
        "kmeans_plus": KMeans(
            n_clusters=n_clusters,
            init="k-means++",
            n_init=30,
            random_state=random_state,
        ),
        "kmeans_random": KMeans(
            n_clusters=n_clusters,
            init="random",
            n_init=30,
            random_state=random_state,
        ),
        "hierarchical_ward": AgglomerativeClustering(
            n_clusters=n_clusters,
            linkage="ward",
        ),
        "hierarchical_average": AgglomerativeClustering(
            n_clusters=n_clusters,
            linkage="average",
            metric="cosine",
        ),
    }

    summary_rows = []

    for name, model in models.items():
        predicted = model.fit_predict(Z)
        labels[name] = predicted

        summary_rows.append(
            {
                "method": name,
                "n_clusters": n_clusters,
                "polling_stations": len(labels),
                "features": Z.shape[1],
                "silhouette_score": silhouette_score(Z, predicted),
                "largest_cluster_share": pd.Series(predicted).value_counts(normalize=True).max(),
            }
        )

    summary = pd.DataFrame(summary_rows).sort_values("method").reset_index(drop=True)

    agreement_rows = []
    methods = list(models.keys())
    for left in methods:
        for right in methods:
            agreement_rows.append(
                {
                    "left_method": left,
                    "right_method": right,
                    "adjusted_rand_index": adjusted_rand_score(labels[left], labels[right]),
                }
            )

    agreement = pd.DataFrame(agreement_rows)

    return ClusteringResult(labels=labels, summary=summary, agreement=agreement)


def arrondissement_cluster_profile(labels: pd.DataFrame, method: str) -> pd.DataFrame:
    """Return cluster composition by arrondissement for one clustering method."""

    counts = (
        labels.groupby(["num_arrond", method], dropna=False)
        .size()
        .rename("polling_stations")
        .reset_index()
    )
    totals = counts.groupby("num_arrond")["polling_stations"].transform("sum")
    counts["share_within_arrondissement"] = counts["polling_stations"] / totals
    return counts.sort_values(["num_arrond", method]).reset_index(drop=True)


def main() -> None:
    wide = load_wide_results(WIDE_CSV)
    dataset_id = "elections-europeennes-2024"
    result = cluster_polling_stations(wide, dataset_id)
    print(result.summary.to_string(index=False))
    print()
    print(result.agreement.pivot(index="left_method", columns="right_method", values="adjusted_rand_index"))


if __name__ == "__main__":
    main()
