
import pytest

from agents.lecturer_review_agent import (
    move_student_between_teams
)


@pytest.fixture
def sample_data():
    students = [
        {
            "student_id": "S001",
            "technical_skills": ["Python"],
            "interests": ["AI"],
            "preferred_role": "Developer",
            "experience_level": "Beginner",
            "non_technical_skills": ["Communication"],
            "availability": {"Monday": 5}
        },
        {
            "student_id": "S002",
            "technical_skills": ["Java"],
            "interests": ["Data Science"],
            "preferred_role": "Analyst",
            "experience_level": "Intermediate",
            "non_technical_skills": ["Leadership"],
            "availability": {"Tuesday": 5}
        },
        {
            "student_id": "S003",
            "technical_skills": ["Python", "SQL"],
            "interests": ["AI"],
            "preferred_role": "Researcher",
            "experience_level": "Advanced",
            "non_technical_skills": ["Teamwork"],
            "availability": {"Wednesday": 5}
        },
        {
            "student_id": "S004",
            "technical_skills": ["SQL"],
            "interests": ["Data Science"],
            "preferred_role": "Developer",
            "experience_level": "Beginner",
            "non_technical_skills": ["Communication"],
            "availability": {"Thursday": 5}
        }
    ]

    teams = [
        {
            "team_id": "TEAM_001",
            "students": [students[0], students[1]]
        },
        {
            "team_id": "TEAM_002",
            "students": [students[2], students[3]]
        }
    ]

    project = {
        "project_title": "AI Healthcare",
        "essential_skills": ["Python", "SQL"],
        "preferred_skills": ["Java"],
        "required_roles": ["Developer", "Analyst"],
        "preferred_roles": ["Researcher"],
        "preferred_topics": ["AI", "Data Science"]
    }

    return teams, project


def test_student_moves_between_teams(sample_data):
    teams, project = sample_data

    result = move_student_between_teams(
        teams=teams,
        student_id="S001",
        source_team_id="TEAM_001",
        destination_team_id="TEAM_002",
        project=project,
        max_team_size=3
    )

    assert result["success"] is True
    assert "S001" not in result["teams"][0]["student_ids"]
    assert "S001" in result["teams"][1]["student_ids"]


def test_original_teams_remain_unchanged(sample_data):
    teams, project = sample_data

    original_count = len(teams[0]["students"])

    move_student_between_teams(
        teams=teams,
        student_id="S001",
        source_team_id="TEAM_001",
        destination_team_id="TEAM_002",
        project=project,
        max_team_size=3
    )

    assert len(teams[0]["students"]) == original_count


def test_team_cannot_exceed_maximum_size(sample_data):
    teams, project = sample_data

    with pytest.raises(ValueError):
        move_student_between_teams(
            teams=teams,
            student_id="S001",
            source_team_id="TEAM_001",
            destination_team_id="TEAM_002",
            project=project,
            max_team_size=2
        )


def test_student_must_exist(sample_data):
    teams, project = sample_data

    with pytest.raises(ValueError):
        move_student_between_teams(
            teams=teams,
            student_id="S999",
            source_team_id="TEAM_001",
            destination_team_id="TEAM_002",
            project=project,
            max_team_size=3
        )


def test_team_cannot_be_left_empty(sample_data):
    teams, project = sample_data

    teams[0]["students"] = [teams[0]["students"][0]]

    with pytest.raises(ValueError):
        move_student_between_teams(
            teams=teams,
            student_id="S001",
            source_team_id="TEAM_001",
            destination_team_id="TEAM_002",
            project=project,
            max_team_size=3
        )


def test_student_must_belong_to_source_team(sample_data):
    teams, project = sample_data

    with pytest.raises(
        ValueError,
        match="Student is not a member of the source team."
    ):
        move_student_between_teams(
            teams=teams,
            student_id="S001",
            source_team_id="TEAM_002",
            destination_team_id="TEAM_001",
            project=project,
            max_team_size=3
        )


def test_save_lecturer_review_with_various_evaluations(
    sample_data, tmp_path, monkeypatch
):
    from database import db
    from database.operations import save_project, save_students
    from database.review_schema import initialise_lecturer_review_tables
    from database.review_operations import save_lecturer_review

    teams, project = sample_data
    monkeypatch.setattr(db, "DATABASE_PATH", tmp_path / "review.db")
    db.initialise_database()
    initialise_lecturer_review_tables()
    project_id = save_project(project)
    save_students([
        dict(student, name=student["student_id"])
        for team in teams for student in team["students"]
    ])

    # Attach metrics and overall scores
    for team in teams:
        team["metrics"] = {"technical_skill_coverage": 80.0}
        team["overall_score"] = 80.0

    # Test saving with team_results
    eval_results = {
        "team_results": [
            {
                "team_id": "TEAM_001",
                "team_size": 2,
                "metrics": {"technical_skill_coverage": 80.0},
                "overall_score": 80.0
            },
            {
                "team_id": "TEAM_002",
                "team_size": 2,
                "metrics": {"technical_skill_coverage": 80.0},
                "overall_score": 80.0
            }
        ]
    }
    result = save_lecturer_review(
        project_id=project_id,
        original_teams=teams,
        reviewed_teams=teams,
        evaluation=eval_results
    )
    assert result["success"] is True

    # Test saving with team_reports structure (from Explanation Agent)
    eval_reports = {
        "team_reports": [
            {
                "team_id": "TEAM_001",
                "student_ids": ["S001", "S002"],
                "metric_analysis": {"technical_skill_coverage": {"score": 80.0}},
                "overall_score": 80.0
            },
            {
                "team_id": "TEAM_002",
                "student_ids": ["S003", "S004"],
                "metric_analysis": {"technical_skill_coverage": {"score": 80.0}},
                "overall_score": 80.0
            }
        ]
    }
    result_reports = save_lecturer_review(
        project_id=project_id,
        original_teams=teams,
        reviewed_teams=teams,
        evaluation=eval_reports
    )
    assert result_reports["success"] is True

    # Test fallback directly from team records
    result_fallback = save_lecturer_review(
        project_id=project_id,
        original_teams=teams,
        reviewed_teams=teams,
        evaluation={}
    )
    assert result_fallback["success"] is True
