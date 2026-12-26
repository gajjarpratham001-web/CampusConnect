
"""
CampusConnect - Experiment Runner

Compares:
1. Random baseline
2. Skills-only baseline
3. CampusConnect proposed algorithm
"""

from agents.team_formation_agent import run_team_formation_agent

from evaluation.baselines import (
    generate_random_teams,
    generate_skills_only_teams,
)

from evaluation.metrics import evaluate_teams


def run_experiment(
    students,
    project,
    max_team_size,
    random_seed=42,
    max_iterations=100,
    lambda_value=0.5,
):
    """
    Run and compare all three team-formation methods.

    Every method receives the same student dataset,
    project requirements, and maximum team size.
    """

    if not isinstance(students, list) or not students:
        raise ValueError("A non-empty student list is required.")

    if not isinstance(project, dict):
        raise TypeError("Project must be a dictionary.")

    if (
        not isinstance(max_team_size, int)
        or isinstance(max_team_size, bool)
        or max_team_size < 1
    ):
        raise ValueError("Maximum team size must be a positive integer.")

    # 1. Random baseline
    random_teams = generate_random_teams(
        students,
        max_team_size,
        seed=random_seed,
    )

    # 2. Skills-only baseline
    skills_only_teams = generate_skills_only_teams(
        students,
        project,
        max_team_size,
    )

    # 3. CampusConnect proposed algorithm
    proposed_result = run_team_formation_agent(
        students=students,
        project=project,
        max_team_size=max_team_size,
        max_iterations=max_iterations,
        lambda_value=lambda_value,
    )

    if not proposed_result.get("success"):
        raise RuntimeError("CampusConnect team formation failed.")

    campusconnect_teams = proposed_result["teams"]

    # Evaluate all methods using identical metric calculations
    results = {
        "Random": evaluate_teams(random_teams, project),

        "Skills-only": evaluate_teams(
            skills_only_teams,
            project,
        ),

        "CampusConnect": evaluate_teams(
            campusconnect_teams,
            project,
        ),
    }

    # Build comparison table
    comparison = []

    for method_name, result in results.items():
        row = {
            "method": method_name,
            "team_count": result["team_count"],
            "average_overall_score": result["average_overall_score"],
        }

        row.update(result["average_metrics"])
        comparison.append(row)

    return {
        "experiment_settings": {
            "student_count": len(students),
            "max_team_size": max_team_size,
            "random_seed": random_seed,
            "max_iterations": max_iterations,
            "lambda_value": lambda_value,
        },
        "proposed_optimisation": proposed_result["optimisation"],
        "results": results,
        "comparison": comparison,
    }
