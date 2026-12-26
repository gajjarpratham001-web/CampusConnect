
"""
CampusConnect - Evaluation Metrics

Reuses the existing Team Formation Agent calculations
to evaluate teams consistently across all algorithms.
"""

from statistics import mean

from agents.team_formation_agent import (
    calculate_team_metrics,
    calculate_team_score,
)


def evaluate_teams(teams, project):
    """
    Evaluate a collection of teams.

    Each team can be:
    - A dictionary containing a 'students' list.
    - A list of student dictionaries.

    Returns individual team scores and average metrics.
    """

    if not isinstance(teams, list):
        raise TypeError("Teams must be provided as a list.")

    team_results = []

    for index, team_record in enumerate(teams, start=1):

        if isinstance(team_record, dict):
            students = team_record.get("students", [])
            team_id = team_record.get("team_id", f"Team {index}")

        elif isinstance(team_record, list):
            students = team_record
            team_id = f"Team {index}"

        else:
            raise TypeError(
                f"Invalid team format at position {index}."
            )

        if not isinstance(students, list):
            raise TypeError(
                f"Students in {team_id} must be a list."
            )

        metrics = calculate_team_metrics(students, project)
        overall_score = calculate_team_score(metrics)

        team_results.append({
            "team_id": team_id,
            "team_size": len(students),
            "metrics": metrics,
            "overall_score": overall_score,
        })

    if not team_results:
        return {
            "team_count": 0,
            "team_results": [],
            "average_metrics": {},
            "average_overall_score": 0,
        }

    metric_names = team_results[0]["metrics"].keys()

    average_metrics = {}

    for metric in metric_names:
        average_metrics[metric] = round(
            mean(
                result["metrics"][metric]
                for result in team_results
            ),
            2,
        )

    average_overall_score = round(
        mean(
            result["overall_score"]
            for result in team_results
        ),
        2,
    )

    return {
        "team_count": len(team_results),
        "team_results": team_results,
        "average_metrics": average_metrics,
        "average_overall_score": average_overall_score,
    }
