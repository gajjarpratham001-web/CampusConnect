
"""
CampusConnect - Multi-Seed Experiment Results Visualisation

Creates three charts:
1. Average overall score with standard deviation.
2. Overall score comparison across five dataset seeds.
3. Average individual evaluation metrics.
"""

import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path


# Locate the project folders
PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_FOLDER = PROJECT_ROOT / "data"

RESULTS_FILE = DATA_FOLDER / "multi_seed_experiment_results.csv"


def visualise_results():

    # 1. Load five-seed experiment results
    if not RESULTS_FILE.exists():
        raise FileNotFoundError(
            f"Experiment results not found: {RESULTS_FILE}"
        )

    df = pd.read_csv(RESULTS_FILE)

    if df.empty:
        raise ValueError("The experiment results file is empty.")

    # Required columns
    required_columns = [
        "method",
        "dataset_seed",
        "average_overall_score",
    ]

    for column in required_columns:
        if column not in df.columns:
            raise ValueError(
                f"Missing required column: {column}"
            )

    # Calculate average and standard deviation
    summary_df = (
        df.groupby("method")
        .agg(
            mean_score=("average_overall_score", "mean"),
            std_score=("average_overall_score", "std"),
        )
        .reset_index()
    )

    # --------------------------------------------------
    # Chart 1: Average Overall Score with Standard Deviation
    # --------------------------------------------------

    plt.figure(figsize=(9, 6))

    plt.bar(
        summary_df["method"],
        summary_df["mean_score"],
        yerr=summary_df["std_score"],
        capsize=6,
    )

    plt.title(
        "Average Team Quality Across Five Student Populations"
    )
    plt.xlabel("Team Formation Method")
    plt.ylabel("Average Overall Score (%)")
    plt.ylim(0, 105)

    for index, row in summary_df.iterrows():
        plt.text(
            index,
            row["mean_score"] + row["std_score"] + 1,
            f'{row["mean_score"]:.2f}',
            ha="center",
        )

    plt.tight_layout()

    plt.savefig(
        DATA_FOLDER / "multi_seed_overall_score_comparison.png",
        dpi=300,
    )

    plt.close()

    # --------------------------------------------------
    # Chart 2: Performance Across Five Dataset Seeds
    # --------------------------------------------------

    seed_comparison = df.pivot(
        index="dataset_seed",
        columns="method",
        values="average_overall_score",
    )

    seed_comparison = seed_comparison.sort_index()

    plt.figure(figsize=(10, 6))

    for method in seed_comparison.columns:
        plt.plot(
            seed_comparison.index,
            seed_comparison[method],
            marker="o",
            label=method,
        )

    plt.title(
        "Team Formation Performance Across Five Dataset Seeds"
    )
    plt.xlabel("Dataset Seed")
    plt.ylabel("Average Overall Score (%)")
    plt.ylim(0, 105)
    plt.xticks(seed_comparison.index)
    plt.legend(title="Method")
    plt.grid(axis="y", alpha=0.3)

    plt.tight_layout()

    plt.savefig(
        DATA_FOLDER / "multi_seed_performance_by_seed.png",
        dpi=300,
    )

    plt.close()

    # --------------------------------------------------
    # Chart 3: Average Evaluation Metrics Comparison
    # --------------------------------------------------

    metric_columns = [
        "technical_skill_coverage",
        "essential_skill_coverage",
        "preferred_skill_coverage",
        "interest_alignment",
        "role_diversity",
        "experience_balance",
        "availability_compatibility",
        "non_technical_skill_diversity",
    ]

    missing_columns = [
        column
        for column in metric_columns
        if column not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing evaluation metrics: {missing_columns}"
        )

    # Calculate the average metric score across five seeds
    metrics_df = (
        df.groupby("method")[metric_columns]
        .mean()
    )

    metrics_df = metrics_df.rename(
        columns={
            "technical_skill_coverage": "Technical Skills",
            "essential_skill_coverage": "Essential Skills",
            "preferred_skill_coverage": "Preferred Skills",
            "interest_alignment": "Interest Alignment",
            "role_diversity": "Role Diversity",
            "experience_balance": "Experience Balance",
            "availability_compatibility": "Availability",
            "non_technical_skill_diversity": "Non-technical Skills",
        }
    )

    ax = metrics_df.T.plot(
        kind="bar",
        figsize=(14, 7),
    )

    ax.set_title(
        "Average Evaluation Metrics Across Five Populations"
    )
    ax.set_xlabel("Evaluation Metrics")
    ax.set_ylabel("Average Score (%)")
    ax.set_ylim(0, 110)

    plt.xticks(rotation=35, ha="right")
    plt.legend(title="Method")
    plt.tight_layout()

    plt.savefig(
        DATA_FOLDER / "multi_seed_metric_comparison.png",
        dpi=300,
    )

    plt.close()

    # --------------------------------------------------
    # Completion Message
    # --------------------------------------------------

    print("\nMulti-seed visualisation completed!")

    print("\nGenerated charts:")

    print("1. data/multi_seed_overall_score_comparison.png")
    print("2. data/multi_seed_performance_by_seed.png")
    print("3. data/multi_seed_metric_comparison.png")


if __name__ == "__main__":
    visualise_results()
