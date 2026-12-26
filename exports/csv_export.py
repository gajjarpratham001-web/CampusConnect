
import csv
import json
from pathlib import Path

from database.db import get_connection


BASE_DIR = Path(__file__).resolve().parent.parent
EXPORT_DIR = BASE_DIR / "exports"


def format_list(items, fields=("description", "recommendation", "name", "skill")):
    """Convert a list of strings or dictionaries into readable CSV text."""

    if not isinstance(items, list):
        return ""

    values = []

    for item in items:
        if isinstance(item, dict):
            value = ""

            for field in fields:
                if item.get(field):
                    value = item[field]
                    break
        else:
            value = item

        if value:
            values.append(str(value).strip())

    return "; ".join(values)


def load_json(value):
    """Safely decode JSON stored in SQLite."""

    if not value:
        return {}

    try:
        decoded = json.loads(value)
        return decoded if isinstance(decoded, dict) else {}

    except (TypeError, json.JSONDecodeError):
        return {}


def export_project_to_csv(project_id):
    """Export project teams, students and evaluations to CSV."""

    connection = get_connection()

    try:
        query = """
            SELECT
                p.project_id,
                p.project_title,
                t.team_id,
                t.team_size,
                t.overall_score,
                s.student_id,
                s.name,
                s.profile_json,
                e.evaluation_json

            FROM projects AS p

            JOIN teams AS t
                ON p.project_id = t.project_id

            JOIN team_members AS tm
                ON t.team_id = tm.team_id

            JOIN students AS s
                ON tm.student_id = s.student_id

            LEFT JOIN evaluations AS e
                ON t.team_id = e.team_id

            WHERE p.project_id = ?

            ORDER BY t.team_id, s.name
        """

        records = connection.execute(
            query, (project_id,)
        ).fetchall()

        if not records:
            raise ValueError(
                f"No team records found for project ID {project_id}"
            )

        EXPORT_DIR.mkdir(parents=True, exist_ok=True)

        file_path = EXPORT_DIR / f"project_{project_id}_teams.csv"

        fieldnames = [
            "project_id",
            "project_title",
            "team_id",
            "team_size",
            "overall_score",
            "student_id",
            "student_name",
            "technical_skills",
            "non_technical_skills",
            "interests",
            "preferred_role",
            "technical_skill_coverage",
            "interest_alignment",
            "role_diversity",
            "experience_balance",
            "availability_compatibility",
            "non_technical_skill_diversity",
            "strengths",
            "weaknesses",
            "missing_essential_skills",
            "recommendations"
        ]

        with open(
            file_path,
            mode="w",
            newline="",
            encoding="utf-8-sig"
        ) as csv_file:

            writer = csv.DictWriter(
                csv_file,
                fieldnames=fieldnames
            )

            writer.writeheader()

            for record in records:

                profile = load_json(record["profile_json"])
                evaluation = load_json(record["evaluation_json"])

                analysis = evaluation.get("metric_analysis", {})

                if not isinstance(analysis, dict):
                    analysis = {}

                missing_skill_analysis = evaluation.get(
                    "missing_skill_analysis", {}
                )

                if not isinstance(missing_skill_analysis, dict):
                    missing_skill_analysis = {}

                writer.writerow({
                    "project_id": record["project_id"],
                    "project_title": record["project_title"],
                    "team_id": record["team_id"],
                    "team_size": record["team_size"],
                    "overall_score": record["overall_score"],
                    "student_id": record["student_id"],
                    "student_name": record["name"],

                    "technical_skills": format_list(
                        profile.get("technical_skills", [])
                    ),

                    "non_technical_skills": format_list(
                        profile.get("non_technical_skills", [])
                    ),

                    "interests": format_list(
                        profile.get("interests", [])
                    ),

                    "preferred_role": profile.get(
                        "preferred_role", ""
                    ),

                    "technical_skill_coverage": analysis.get(
                        "technical_skill_coverage", {}
                    ).get("score", ""),

                    "interest_alignment": analysis.get(
                        "interest_alignment", {}
                    ).get("score", ""),

                    "role_diversity": analysis.get(
                        "role_diversity", {}
                    ).get("score", ""),

                    "experience_balance": analysis.get(
                        "experience_balance", {}
                    ).get("score", ""),

                    "availability_compatibility": analysis.get(
                        "availability_compatibility", {}
                    ).get("score", ""),

                    "non_technical_skill_diversity": analysis.get(
                        "non_technical_skill_diversity", {}
                    ).get("score", ""),

                    "strengths": format_list(
                        evaluation.get("strengths", [])
                    ),

                    "weaknesses": format_list(
                        evaluation.get("weaknesses", [])
                    ),

                    "missing_essential_skills": format_list(
                        missing_skill_analysis.get(
                            "missing_essential_skills", []
                        ),
                        fields=("skill", "name", "description")
                    ),

                    "recommendations": format_list(
                        evaluation.get("recommendations", []),
                        fields=("recommendation", "description", "text")
                    )
                })

        return {
            "success": True,
            "project_id": project_id,
            "total_records": len(records),
            "file_path": str(file_path)
        }

    finally:
        connection.close()
