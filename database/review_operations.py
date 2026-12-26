
import json

from database.db import get_connection


def save_lecturer_review(
    project_id,
    original_teams,
    reviewed_teams,
    evaluation,
    review_notes=""
):
    """
    Save lecturer-reviewed teams separately from original AI allocations.
    The review is initially saved with draft status.
    """

    if (
        not isinstance(project_id, int)
        or isinstance(project_id, bool)
        or project_id < 1
    ):
        raise ValueError("A valid project ID is required.")

    if not isinstance(original_teams, list) or not original_teams:
        raise ValueError("Original AI teams are required.")

    if not isinstance(reviewed_teams, list) or not reviewed_teams:
        raise ValueError("Reviewed teams are required.")

    if not isinstance(evaluation, dict):
        raise ValueError("Evaluation details are required.")

    if not isinstance(review_notes, str):
        raise ValueError("Review notes must be text.")

    connection = get_connection()

    try:
        cursor = connection.cursor()

        # Confirm that the project exists.
        cursor.execute(
            "SELECT project_id FROM projects WHERE project_id = ?",
            (project_id,)
        )

        if cursor.fetchone() is None:
            raise ValueError("Project was not found.")

        # Create the lecturer review record.
        # Preserve the original AI-generated allocations.
        cursor.execute(
            """
            INSERT INTO lecturer_reviews (
                project_id,
                status,
                original_teams_json,
                review_notes
            )
            VALUES (?, 'draft', ?, ?)
            """,
            (
                project_id,
                json.dumps(original_teams),
                review_notes
            )
        )

        review_id = cursor.lastrowid

        # Prepare evaluation results for quick lookup.
        # Support team_results, team_reports, or team records directly.
        raw_evaluation_list = (
            evaluation.get("team_results")
            or evaluation.get("team_reports")
            or []
        )

        evaluation_results = {}

        for item in raw_evaluation_list:
            if not isinstance(item, dict):
                continue

            t_id = item.get("team_id")
            if not t_id:
                continue

            metrics = item.get("metrics")
            if not isinstance(metrics, dict) and isinstance(item.get("metric_analysis"), dict):
                metrics = {
                    k: v.get("score", 0) if isinstance(v, dict) else v
                    for k, v in item["metric_analysis"].items()
                }

            team_size = item.get("team_size")
            if team_size is None and "student_ids" in item:
                team_size = len(item["student_ids"])

            evaluation_results[t_id] = {
                "team_id": t_id,
                "team_size": team_size,
                "metrics": metrics if isinstance(metrics, dict) else {},
                "overall_score": item.get("overall_score", 0.0)
            }

        # If any reviewed team is not in evaluation_results, extract from team directly
        for team in reviewed_teams:
            if isinstance(team, dict):
                t_id = team.get("team_id")
                if t_id and t_id not in evaluation_results:
                    students = team.get("students", [])
                    evaluation_results[t_id] = {
                        "team_id": t_id,
                        "team_size": len(students) if isinstance(students, list) else 0,
                        "metrics": team.get("metrics", {}),
                        "overall_score": team.get("overall_score", 0.0)
                    }

        # Synchronize team_size for each reviewed team
        for team in reviewed_teams:
            if isinstance(team, dict):
                t_id = team.get("team_id")
                if t_id in evaluation_results:
                    students = team.get("students", [])
                    if evaluation_results[t_id].get("team_size") is None:
                        evaluation_results[t_id]["team_size"] = len(students) if isinstance(students, list) else 0

        # Scope evaluation results to the reviewed teams
        reviewed_ids_in_input = [
            t.get("team_id") for t in reviewed_teams
            if isinstance(t, dict) and t.get("team_id")
        ]
        evaluation_results = {
            t_id: evaluation_results[t_id]
            for t_id in reviewed_ids_in_input
            if t_id in evaluation_results
        }

        if len(evaluation_results) != len(reviewed_teams):
            raise ValueError(
                "Every reviewed team must have exactly one evaluation."
            )

        reviewed_team_ids = set()

        # Save the lecturer-reviewed team records.
        for team in reviewed_teams:

            team_id = team.get("team_id")
            students = team.get("students")

            if not team_id or not isinstance(students, list):
                raise ValueError("Invalid reviewed team structure.")

            if team_id in reviewed_team_ids:
                raise ValueError("Duplicate reviewed team IDs are not allowed.")

            reviewed_team_ids.add(team_id)

            result = evaluation_results.get(team_id)

            if result is None:
                raise ValueError(
                    f"Evaluation not found for team {team_id}."
                )

            if (
                not isinstance(result.get("metrics"), dict)
                or "overall_score" not in result
            ):
                raise ValueError(
                    f"Invalid evaluation data for team {team_id}."
                )

            if result.get("team_size") != len(students):
                raise ValueError(
                    f"Team size does not match evaluation for {team_id}."
                )

            reviewed_team_id = f"REVIEW_{review_id}_{team_id}"

            cursor.execute(
                """
                INSERT INTO reviewed_teams (
                    reviewed_team_id,
                    review_id,
                    team_size,
                    overall_score,
                    metrics_json
                )
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    reviewed_team_id,
                    review_id,
                    len(students),
                    result["overall_score"],
                    json.dumps(result["metrics"])
                )
            )

            # Save each student's reviewed team membership.
            for student in students:

                student_id = student.get("student_id")

                if not student_id:
                    raise ValueError(
                        "Every reviewed student must have a student ID."
                    )

                cursor.execute(
                    """
                    INSERT INTO reviewed_team_members (
                        reviewed_team_id,
                        student_id
                    )
                    VALUES (?, ?)
                    """,
                    (reviewed_team_id, student_id)
                )

            # Save the team's evaluation report.
            cursor.execute(
                """
                INSERT INTO reviewed_evaluations (
                    reviewed_team_id,
                    evaluation_json
                )
                VALUES (?, ?)
                """,
                (
                    reviewed_team_id,
                    json.dumps(result)
                )
            )

        # Ensure there are no unexpected extra evaluation records.
        if reviewed_team_ids != set(evaluation_results.keys()):
            raise ValueError(
                "Evaluation team IDs do not match reviewed team IDs."
            )

        connection.commit()

        return {
            "success": True,
            "review_id": review_id,
            "status": "draft",
            "message": "Lecturer review saved successfully."
        }

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


def update_lecturer_review_status(review_id, status):
    """
    Approve or reject a saved lecturer review.
    """

    if (
        not isinstance(review_id, int)
        or isinstance(review_id, bool)
        or review_id < 1
    ):
        raise ValueError("A valid review ID is required.")

    if status not in ["approved", "rejected"]:
        raise ValueError(
            "Review status must be approved or rejected."
        )

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute(
            """
            UPDATE lecturer_reviews
            SET status = ?,
                updated_at = CURRENT_TIMESTAMP
            WHERE review_id = ?
              AND status = 'draft'
            """,
            (status, review_id)
        )

        if cursor.rowcount == 0:
            raise ValueError(
                "Draft lecturer review was not found or has already been processed."
            )

        connection.commit()

        return {
            "success": True,
            "review_id": review_id,
            "status": status,
            "message": f"Lecturer review {status} successfully."
        }

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()
