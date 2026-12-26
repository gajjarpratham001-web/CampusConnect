
import json

from database.db import get_connection


def save_students(students):
    """Save or update student profiles in the database."""

    connection = get_connection()

    try:
        for student in students:
            connection.execute(
                """
                INSERT INTO students (
                    student_id,
                    name,
                    profile_json
                )
                VALUES (?, ?, ?)
                ON CONFLICT(student_id) DO UPDATE SET
                    name = excluded.name,
                    profile_json = excluded.profile_json
                """,
                (
                    student["student_id"],
                    student["name"],
                    json.dumps(student)
                )
            )

        connection.commit()

        return len(students)

    finally:
        connection.close()


def save_project(project):
    """Save project requirements and return its database ID."""

    # Accept either project_title or title.
    project_title = project.get("project_title") or project.get("title")

    if not project_title:
        raise ValueError(
            "Project title is missing. Provide 'project_title' or 'title'."
        )

    connection = get_connection()

    try:
        cursor = connection.execute(
            """
            INSERT INTO projects (
                project_title,
                project_json
            )
            VALUES (?, ?)
            """,
            (
                project_title,
                json.dumps(project)
            )
        )

        connection.commit()

        return cursor.lastrowid

    finally:
        connection.close()


def save_teams(project_id, teams):
    """Save generated teams and their scores."""

    connection = get_connection()

    try:
        for team in teams:
            connection.execute(
                """
                INSERT INTO teams (
                    team_id,
                    project_id,
                    team_size,
                    overall_score,
                    metrics_json
                )
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    team["team_id"],
                    project_id,
                    team["team_size"],
                    team["overall_score"],
                    json.dumps(team.get("metrics", {}))
                )
            )

        connection.commit()

        return len(teams)

    finally:
        connection.close()


def save_team_members(teams):
    """Save student-to-team assignments."""

    connection = get_connection()

    try:
        for team in teams:
            for student_id in team["student_ids"]:
                connection.execute(
                    """
                    INSERT INTO team_members (
                        team_id,
                        student_id
                    )
                    VALUES (?, ?)
                    """,
                    (
                        team["team_id"],
                        student_id
                    )
                )

        connection.commit()

        return sum(len(team["student_ids"]) for team in teams)

    finally:
        connection.close()


def save_evaluations(team_reports):
    """Save Agent 3 evaluation reports in the database."""

    connection = get_connection()

    try:
        for report in team_reports:
            connection.execute(
                """
                INSERT INTO evaluations (
                    team_id,
                    evaluation_json
                )
                VALUES (?, ?)
                """,
                (
                    report["team_id"],
                    json.dumps(report)
                )
            )

        connection.commit()

        return len(team_reports)

    finally:
        connection.close()
