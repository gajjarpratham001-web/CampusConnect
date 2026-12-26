
from copy import deepcopy

from evaluation.metrics import evaluate_teams


def move_student_between_teams(
    teams,
    student_id,
    source_team_id,
    destination_team_id,
    project,
    max_team_size
):
    """
    Move one student between two teams and recalculate evaluations.
    The original AI-generated teams are not modified.
    """

    if not isinstance(teams, list) or not teams:
        raise ValueError("A non-empty teams list is required.")

    if not isinstance(project, dict):
        raise ValueError("Project details must be provided.")

    if (
        not isinstance(max_team_size, int)
        or isinstance(max_team_size, bool)
        or max_team_size < 1
    ):
        raise ValueError("Maximum team size must be a positive integer.")

    if source_team_id == destination_team_id:
        raise ValueError("Source and destination teams must be different.")

    reviewed_teams = deepcopy(teams)

    team_lookup = {}

    for team in reviewed_teams:

        if not isinstance(team, dict):
            raise ValueError("Every team must be a dictionary.")

        team_id = team.get("team_id")
        students = team.get("students")

        if not team_id or not isinstance(students, list):
            raise ValueError("Invalid team structure.")

        if team_id in team_lookup:
            raise ValueError("Duplicate team IDs are not allowed.")

        team_lookup[team_id] = team

    if source_team_id not in team_lookup:
        raise ValueError("Source team was not found.")

    if destination_team_id not in team_lookup:
        raise ValueError("Destination team was not found.")

    source_team = team_lookup[source_team_id]
    destination_team = team_lookup[destination_team_id]

    all_student_ids = [
        student.get("student_id")
        for team in reviewed_teams
        for student in team["students"]
    ]

    if None in all_student_ids:
        raise ValueError("Every student must have a student ID.")

    if len(all_student_ids) != len(set(all_student_ids)):
        raise ValueError("Duplicate student assignments were found.")

    if student_id not in all_student_ids:
        raise ValueError("Student was not found in the allocations.")

    # Confirm that the student belongs to the selected source team.
    if not any(
        student.get("student_id") == student_id
        for student in source_team["students"]
    ):
        raise ValueError("Student is not a member of the source team.")

    if len(source_team["students"]) <= 1:
        raise ValueError("A team cannot be left empty.")

    if len(destination_team["students"]) >= max_team_size:
        raise ValueError("Destination team has reached its maximum size.")

    student = next(
        student
        for student in source_team["students"]
        if student["student_id"] == student_id
    )

    source_team["students"].remove(student)
    destination_team["students"].append(student)

    # Recalculate every team's evaluation.
    evaluation = evaluate_teams(reviewed_teams, project)

    # Refresh the team records using the new evaluations.
    essential_skills = [
        skill.strip()
        for skill in project.get("essential_skills", [])
        if isinstance(skill, str) and skill.strip()
    ]

    for team_result in evaluation["team_results"]:

        team = team_lookup[team_result["team_id"]]
        metrics = team_result["metrics"]

        covered_skills = {
            skill.strip().lower()
            for member in team["students"]
            for skill in member.get("technical_skills", [])
            if isinstance(skill, str) and skill.strip()
        }

        missing_skills = [
            skill
            for skill in essential_skills
            if skill.lower() not in covered_skills
        ]

        team["team_size"] = team_result["team_size"]
        team["student_ids"] = [
            member["student_id"]
            for member in team["students"]
        ]
        team["overall_score"] = team_result["overall_score"]
        team["metrics"] = metrics

        team["skill_coverage"] = {
            "essential": metrics["essential_skill_coverage"],
            "preferred": metrics["preferred_skill_coverage"],
            "overall": metrics["technical_skill_coverage"]
        }

        team["missing_essential_skills"] = missing_skills

        team["warnings"] = (
            [
                f"{team['team_id']} is missing essential skills: "
                f"{', '.join(missing_skills)}"
            ]
            if missing_skills
            else []
        )

    return {
        "success": True,
        "message": (
            f"Student {student_id} moved from "
            f"{source_team_id} to {destination_team_id}."
        ),
        "teams": reviewed_teams,
        "evaluation": evaluation
    }
