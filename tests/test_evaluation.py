
import pytest

from evaluation.baselines import (
    generate_random_teams,
    generate_skills_only_teams,
)
from evaluation.metrics import evaluate_teams
from evaluation.experiment_runner import run_experiment


# --------------------------------------------------
# Sample student data for testing
# --------------------------------------------------

@pytest.fixture
def sample_students():
    return [
        {
            "student_id": "S001",
            "technical_skills": ["Python", "Pandas"],
            "interests": ["AI", "Healthcare"],
            "preferred_role": "Developer",
            "experience_level": "Beginner",
            "non_technical_skills": ["Teamwork"],
            "availability": {"Monday": 2, "Tuesday": 2},
        },
        {
            "student_id": "S002",
            "technical_skills": ["Python", "Machine Learning"],
            "interests": ["AI", "Data Science"],
            "preferred_role": "Analyst",
            "experience_level": "Intermediate",
            "non_technical_skills": ["Communication"],
            "availability": {"Monday": 2, "Tuesday": 2},
        },
        {
            "student_id": "S003",
            "technical_skills": ["SQL", "Pandas"],
            "interests": ["Healthcare"],
            "preferred_role": "Researcher",
            "experience_level": "Advanced",
            "non_technical_skills": ["Leadership"],
            "availability": {"Monday": 2, "Tuesday": 2},
        },
        {
            "student_id": "S004",
            "technical_skills": ["Python", "Flask"],
            "interests": ["AI"],
            "preferred_role": "Developer",
            "experience_level": "Intermediate",
            "non_technical_skills": ["Problem Solving"],
            "availability": {"Monday": 2, "Tuesday": 2},
        },
        {
            "student_id": "S005",
            "technical_skills": ["Machine Learning", "SQL"],
            "interests": ["Data Science"],
            "preferred_role": "Analyst",
            "experience_level": "Advanced",
            "non_technical_skills": ["Teamwork"],
            "availability": {"Monday": 2, "Tuesday": 2},
        },
        {
            "student_id": "S006",
            "technical_skills": ["Python", "Pandas"],
            "interests": ["Healthcare"],
            "preferred_role": "Researcher",
            "experience_level": "Beginner",
            "non_technical_skills": ["Communication"],
            "availability": {"Monday": 2, "Tuesday": 2},
        },
    ]


@pytest.fixture
def sample_project():
    return {
        "project_title": "AI Healthcare Project",
        "essential_skills": ["Python", "Machine Learning"],
        "preferred_skills": ["Pandas", "SQL"],
        "project_topics": ["AI", "Healthcare"],
        "required_non_technical_skills": [
            "Teamwork",
            "Communication",
            "Leadership",
        ],
        "required_weekly_hours": 4,
    }


# --------------------------------------------------
# Random baseline tests
# --------------------------------------------------

def test_random_teams_assign_every_student(sample_students):
    teams = generate_random_teams(
        sample_students,
        max_team_size=3,
        seed=42,
    )

    assigned_ids = [
        student["student_id"]
        for team in teams
        for student in team["students"]
    ]

    expected_ids = [
        student["student_id"]
        for student in sample_students
    ]

    assert sorted(assigned_ids) == sorted(expected_ids)


def test_random_teams_respect_maximum_size(sample_students):
    teams = generate_random_teams(
        sample_students,
        max_team_size=2,
        seed=42,
    )

    assert all(len(team) <= 2 for team in teams)

def test_random_teams_are_reproducible(sample_students):
    first_run = generate_random_teams(
        sample_students,
        max_team_size=3,
        seed=42,
    )

    second_run = generate_random_teams(
        sample_students,
        max_team_size=3,
        seed=42,
    )

    first_ids = [
        [student["student_id"] for student in team["students"]]
        for team in first_run
    ]

    second_ids = [
        [student["student_id"] for student in team["students"]]
        for team in second_run
    ]

    assert first_ids == second_ids

def test_random_teams_reject_invalid_maximum_size(sample_students):
    with pytest.raises(ValueError):
        generate_random_teams(
            sample_students,
            max_team_size=0,
        )


# --------------------------------------------------
# Skills-only baseline tests
# --------------------------------------------------

def test_skills_only_assigns_every_student(
    sample_students,
    sample_project,
):
    teams = generate_skills_only_teams(
        sample_students,
        sample_project,
        max_team_size=3,
    )

    assigned_ids = [
        student["student_id"]
        for team in teams
        for student in team["students"]
    ]

    expected_ids = [
        student["student_id"]
        for student in sample_students
    ]

    assert sorted(assigned_ids) == sorted(expected_ids)


def test_skills_only_respects_maximum_size(
    sample_students,
    sample_project,
):
    teams = generate_skills_only_teams(
        sample_students,
        sample_project,
        max_team_size=2,
    )

    assert all(len(team) <= 2 for team in teams)


# --------------------------------------------------
# Evaluation metrics tests
# --------------------------------------------------

def test_evaluate_teams_returns_results(
    sample_students,
    sample_project,
):
    teams = [
        sample_students[:3],
        sample_students[3:],
    ]

    result = evaluate_teams(teams, sample_project)

    assert result["team_count"] == 2
    assert len(result["team_results"]) == 2
    assert "average_metrics" in result
    assert "average_overall_score" in result


def test_evaluate_empty_teams(sample_project):
    result = evaluate_teams([], sample_project)

    assert result["team_count"] == 0
    assert result["team_results"] == []
    assert result["average_metrics"] == {}
    assert result["average_overall_score"] == 0


def test_evaluate_teams_rejects_invalid_input(sample_project):
    with pytest.raises(TypeError):
        evaluate_teams("invalid", sample_project)


def test_evaluate_teams_rejects_invalid_team_format(sample_project):
    with pytest.raises(TypeError):
        evaluate_teams([123], sample_project)


# --------------------------------------------------
# Complete experiment runner test
# --------------------------------------------------

def test_run_experiment_returns_all_methods(
    sample_students,
    sample_project,
):
    result = run_experiment(
        students=sample_students,
        project=sample_project,
        max_team_size=3,
        random_seed=42,
        max_iterations=2,
        lambda_value=0.5,
    )

    assert set(result["results"].keys()) == {
        "Random",
        "Skills-only",
        "CampusConnect",
    }

    assert len(result["comparison"]) == 3

    assert result["experiment_settings"]["student_count"] == 6

    assert result["experiment_settings"]["max_team_size"] == 3


def test_run_experiment_rejects_empty_students(sample_project):
    with pytest.raises(ValueError):
        run_experiment(
            students=[],
            project=sample_project,
            max_team_size=3,
        )


def test_run_experiment_rejects_invalid_project(sample_students):
    with pytest.raises(TypeError):
        run_experiment(
            students=sample_students,
            project="invalid",
            max_team_size=3,
        )


def test_run_experiment_rejects_invalid_team_size(
    sample_students,
    sample_project,
):
    with pytest.raises(ValueError):
        run_experiment(
            students=sample_students,
            project=sample_project,
            max_team_size=0,
        )
