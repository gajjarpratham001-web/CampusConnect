
import pytest

from agents.coordinator import run_campusconnect


def create_coordinator_test_data():

    students = [
        {
            "student_id": "S001",
            "name": "Alex",
            "technical_skills": ["Python", "SQL"],
            "non_technical_skills": ["Communication", "Teamwork"],
            "interests": ["AI", "Healthcare"],
            "experience_level": "Intermediate",
            "preferred_role": "Developer",
            "availability": {
                "Monday": 3,
                "Tuesday": 2,
                "Wednesday": 3,
                "Thursday": 2,
                "Friday": 2,
                "Saturday": 0,
                "Sunday": 0
            }
        },
        {
            "student_id": "S002",
            "name": "Sarah",
            "technical_skills": ["JavaScript", "HTML", "CSS"],
            "non_technical_skills": ["Teamwork"],
            "interests": ["Web Development", "AI"],
            "experience_level": "Beginner",
            "preferred_role": "Designer",
            "availability": {
                "Monday": 2,
                "Tuesday": 3,
                "Wednesday": 2,
                "Thursday": 3,
                "Friday": 2,
                "Saturday": 0,
                "Sunday": 0
            }
        },
        {
            "student_id": "S003",
            "name": "David",
            "technical_skills": ["Python", "Machine Learning"],
            "non_technical_skills": ["Problem Solving"],
            "interests": ["AI", "Machine Learning"],
            "experience_level": "Advanced",
            "preferred_role": "Data Scientist",
            "availability": {
                "Monday": 3,
                "Tuesday": 3,
                "Wednesday": 2,
                "Thursday": 2,
                "Friday": 2,
                "Saturday": 0,
                "Sunday": 0
            }
        },
        {
            "student_id": "S004",
            "name": "Emma",
            "technical_skills": ["Java", "MySQL"],
            "non_technical_skills": ["Communication"],
            "interests": ["Healthcare", "AI"],
            "experience_level": "Intermediate",
            "preferred_role": "Analyst",
            "availability": {
                "Monday": 2,
                "Tuesday": 2,
                "Wednesday": 3,
                "Thursday": 2,
                "Friday": 2,
                "Saturday": 0,
                "Sunday": 0
            }
        },
        {
            "student_id": "S005",
            "name": "John",
            "technical_skills": ["Python", "JavaScript"],
            "non_technical_skills": ["Communication"],
            "interests": ["AI", "Web Development"],
            "experience_level": "Advanced",
            "preferred_role": "Developer",
            "availability": {
                "Monday": 3,
                "Tuesday": 2,
                "Wednesday": 2,
                "Thursday": 2,
                "Friday": 3,
                "Saturday": 0,
                "Sunday": 0
            }
        }
    ]

    project = {
        "project_title": "AI Student Platform",
        "essential_skills": ["Python"],
        "preferred_skills": ["JavaScript", "SQL"],
        "project_topics": ["AI", "Machine Learning"],
        "required_weekly_hours": 15,
        "required_non_technical_skills": [
            "Teamwork",
            "Communication"
        ]
    }

    return students, project


def test_coordinator_runs_all_three_agents():

    students, project = create_coordinator_test_data()

    result = run_campusconnect(
        students=students,
        project=project,
        max_team_size=3
    )

    assert result["success"] is True

    assert "student_data_agent" in result
    assert "team_formation_agent" in result
    assert "explanation_evaluation_agent" in result
    assert "evaluation" in result
    assert "team_results" in result["evaluation"]


def test_coordinator_returns_correct_student_count():

    students, project = create_coordinator_test_data()

    result = run_campusconnect(
        students,
        project,
        max_team_size=3
    )

    assert result["summary"]["total_students_received"] == 5
    assert result["summary"]["valid_students"] == 5
    assert result["summary"]["invalid_students"] == 0


def test_coordinator_returns_team_results():

    students, project = create_coordinator_test_data()

    result = run_campusconnect(
        students,
        project,
        max_team_size=3
    )

    formation_result = result["team_formation_agent"]

    assert formation_result["success"] is True
    assert formation_result["total_teams"] == 2
    assert len(formation_result["teams"]) == 2


def test_coordinator_returns_explanations():

    students, project = create_coordinator_test_data()

    result = run_campusconnect(
        students,
        project,
        max_team_size=3
    )

    explanation_result = result["explanation_evaluation_agent"]

    assert explanation_result["success"] is True
    assert explanation_result["total_teams_analysed"] == 2
    assert len(explanation_result["team_reports"]) == 2


def test_coordinator_assigns_every_student_once():

    students, project = create_coordinator_test_data()

    result = run_campusconnect(
        students,
        project,
        max_team_size=3
    )

    assigned_ids = [
        student_id
        for team in result["team_formation_agent"]["teams"]
        for student_id in team["student_ids"]
    ]

    original_ids = [
        student["student_id"]
        for student in students
    ]

    assert len(assigned_ids) == len(original_ids)
    assert len(set(assigned_ids)) == len(assigned_ids)
    assert set(assigned_ids) == set(original_ids)


def test_coordinator_requires_lecturer_review():

    students, project = create_coordinator_test_data()

    result = run_campusconnect(
        students,
        project,
        max_team_size=3
    )

    assert (
        result["explanation_evaluation_agent"]
        ["lecturer_review_required"]
        is True
    )

    assert result["summary"]["lecturer_review_required"] is True


def test_coordinator_rejects_empty_students():

    _, project = create_coordinator_test_data()

    with pytest.raises(ValueError):
        run_campusconnect(
            students=[],
            project=project,
            max_team_size=3
        )


def test_coordinator_rejects_invalid_max_team_size():

    students, project = create_coordinator_test_data()

    with pytest.raises(ValueError):
        run_campusconnect(
            students=students,
            project=project,
            max_team_size=0
        )


def test_coordinator_rejects_invalid_project():

    students, _ = create_coordinator_test_data()

    with pytest.raises(ValueError):
        run_campusconnect(
            students=students,
            project="Invalid project",
            max_team_size=3
        )


