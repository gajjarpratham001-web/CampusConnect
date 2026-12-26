
"""
CampusConnect - Baseline Algorithms

1. Random Baseline
2. Skills-Only Baseline

Both algorithms return teams in the format expected
by evaluation.metrics.evaluate_teams().
"""

import random
import math


def _normalise_skills(value):
    """Convert skills into a consistent lowercase set."""

    if isinstance(value, str):
        skills = value.split(",")

    elif isinstance(value, (list, tuple, set)):
        skills = value

    else:
        skills = []

    return {
        str(skill).strip().lower()
        for skill in skills
        if skill and str(skill).strip()
    }


def _get_team_sizes(student_count, max_team_size):
    """Create balanced team sizes without exceeding the maximum."""

    if max_team_size < 1:
        raise ValueError("Maximum team size must be at least 1.")

    team_count = math.ceil(student_count / max_team_size)

    if team_count == 0:
        return []

    base_size, remainder = divmod(student_count, team_count)

    return [
        base_size + (1 if i < remainder else 0)
        for i in range(team_count)
    ]


def generate_random_teams(students, max_team_size, seed=42):
    """
    Randomly distribute students into balanced teams.

    The seed makes the experiment reproducible.
    """

    if not students:
        return []

    if max_team_size < 1:
        raise ValueError("Maximum team size must be at least 1.")

    shuffled_students = list(students)
    random.Random(seed).shuffle(shuffled_students)

    team_sizes = _get_team_sizes(
        len(shuffled_students),
        max_team_size
    )

    teams = []
    start = 0

    for index, size in enumerate(team_sizes, start=1):
        team_students = shuffled_students[start:start + size]

        teams.append({
            "team_id": f"Random Team {index}",
            "students": team_students,
        })

        start += size

    return teams


def generate_skills_only_teams(students, project, max_team_size):
    """
    Create teams using technical skills only.

    The algorithm prioritises students who add the greatest
    number of technical skills not yet represented in a team.

    It does not use interests, roles, experience,
    availability, or non-technical skills.
    """

    if not students:
        return []

    if max_team_size < 1:
        raise ValueError("Maximum team size must be at least 1.")

    essential = _normalise_skills(
        project.get("essential_skills", [])
    )

    preferred = _normalise_skills(
        project.get("preferred_skills", [])
    )

    required_skills = essential | preferred

    remaining_students = list(students)

    team_sizes = _get_team_sizes(
        len(remaining_students),
        max_team_size
    )

    teams = []

    for team_index, target_size in enumerate(team_sizes, start=1):

        selected_students = []
        covered_skills = set()

        while len(selected_students) < target_size:

            best_student = None
            best_new_skills = set()
            best_score = -1

            for student in remaining_students:

                student_skills = _normalise_skills(
                    student.get("technical_skills", [])
                )

                relevant_skills = student_skills & required_skills

                new_skills = relevant_skills - covered_skills

                # If the project has no listed required skills,
                # use technical skill count as the selection basis.
                if required_skills:
                    score = len(new_skills)
                else:
                    score = len(student_skills)

                if score > best_score:
                    best_student = student
                    best_new_skills = new_skills
                    best_score = score

            selected_students.append(best_student)
            covered_skills.update(best_new_skills)
            remaining_students.remove(best_student)

        teams.append({
            "team_id": f"Skills-Only Team {team_index}",
            "students": selected_students,
        })

    return teams
