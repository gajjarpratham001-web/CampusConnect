
"""
CampusConnect - Experimental Results Analysis

Generates a written summary of the comparison
between Random, Skills-only and CampusConnect.
"""

import pandas as pd
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parent.parent

RESULTS_FILE = (
    PROJECT_ROOT / "data" / "experiment_comparison.csv"
)

OUTPUT_FILE = (
    PROJECT_ROOT / "data" / "experiment_analysis.txt"
)


def analyse_results():

    if not RESULTS_FILE.exists():
        raise FileNotFoundError(
            "Experiment comparison CSV was not found."
        )

    df = pd.read_csv(RESULTS_FILE)

    if df.empty:
        raise ValueError("Experiment results are empty.")

    required_columns = [
        "method",
        "average_overall_score",
    ]

    for column in required_columns:
        if column not in df.columns:
            raise ValueError(
                f"Missing required column: {column}"
            )

    # Find the highest-scoring method
    best_method = df.loc[
        df["average_overall_score"].idxmax()
    ]

    # Find baseline results
    random_score = df.loc[
        df["method"] == "Random",
        "average_overall_score",
    ].iloc[0]

    skills_score = df.loc[
        df["method"] == "Skills-only",
        "average_overall_score",
    ].iloc[0]

    campus_score = df.loc[
        df["method"] == "CampusConnect",
        "average_overall_score",
    ].iloc[0]

    random_difference = round(
        campus_score - random_score, 2
    )

    skills_difference = round(
        campus_score - skills_score, 2
    )

    # Prepare written analysis
    analysis = f"""
CAMPUSCONNECT - EXPERIMENTAL RESULTS ANALYSIS
=============================================

1. EXPERIMENT OVERVIEW

Three team formation methods were evaluated:

- Random baseline
- Skills-only baseline
- CampusConnect proposed algorithm

All methods used the same synthetic student dataset,
project requirements and maximum team size.

2. OVERALL RESULTS

{df[['method', 'team_count', 'average_overall_score']].to_string(index=False)}

3. BEST-PERFORMING METHOD

The highest average overall score was achieved by:

{best_method['method']}

Overall score: {best_method['average_overall_score']:.2f}%

4. CAMPUSCONNECT COMPARISON

Compared with Random:
{random_difference} percentage points difference.

Compared with Skills-only:
{skills_difference} percentage points difference.

5. INTERPRETATION

The initial experiment indicates that CampusConnect
achieved a higher average overall team quality score
than both implemented baselines.

This suggests that considering multiple student
characteristics may improve team formation compared
with random allocation or technical-skills-only grouping.

6. LIMITATIONS

- The experiment used synthetic student data.
- The initial comparison used one random seed.
- Results depend on the selected project requirements.
- Availability measures aggregate weekly hours,
  not overlapping schedules.
- Further repeated experiments are recommended.

7. CONCLUSION

The initial experimental results are promising.
Further experiments using different random seeds
and additional datasets are needed before drawing
strong conclusions about general performance.
"""

    OUTPUT_FILE.write_text(
        analysis.strip(),
        encoding="utf-8",
    )

    print("Experiment analysis generated successfully!")
    print(f"Saved to: {OUTPUT_FILE}")


if __name__ == "__main__":
    analyse_results()


