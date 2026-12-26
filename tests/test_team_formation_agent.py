from agents.team_formation_agent import (
    calculate_team_metrics,
    calculate_team_score,
    calculate_objective_score,
    validate_teams,
    create_initial_teams,
    create_candidate_teams,
    generate_student_swaps,
    apply_student_swap,
    optimise_teams
)

def test_team_metrics():
    team = [
        {
            "student_id": "S001",
            "technical_skills": ["Python", "SQL"],
            "interests": ["AI", "Healthcare"],
            "preferred_role": "Developer",
            "experience_level": "Beginner",
            "availability": {
                "Monday": 3,
                "Tuesday": 2,
                "Wednesday": 2,
                "Thursday": 1,
                "Friday": 2,
                "Saturday": 0,
                "Sunday": 0
            },
            "non_technical_skills": ["Communication"]
        },
        {
            "student_id": "S002",
            "technical_skills": ["Python", "HTML"],
            "interests": ["AI", "Healthcare"],
            "preferred_role": "Designer",
            "experience_level": "Intermediate",
            "availability": {
                "Monday": 2,
                "Tuesday": 2,
                "Wednesday": 1,
                "Thursday": 2,
                "Friday": 1,
                "Saturday": 0,
                "Sunday": 0
            },
            "non_technical_skills": ["Teamwork"]
        }
    ]

    project = {
        "essential_skills": ["Python"],
        "preferred_skills": ["SQL", "Machine Learning"],
        "project_topics": ["AI", "Healthcare"],
        "required_weekly_hours": 18,
        "required_non_technical_skills": [
            "Communication",
            "Teamwork"
        ]
    }

    metrics = calculate_team_metrics(team, project)

    assert metrics["technical_skill_coverage"] == 66.67
    assert metrics["essential_skill_coverage"] == 100.0
    assert metrics["preferred_skill_coverage"] == 50.0
    assert metrics["interest_alignment"] == 100.0
    assert metrics["role_diversity"] == 100.0
    assert metrics["experience_balance"] == 66.67
    assert metrics["availability_compatibility"] == 100.0
    assert metrics["non_technical_skill_diversity"] == 100.0

    score = calculate_team_score(metrics)

    assert score == 85.0

    from agents.team_formation_agent import validate_teams


def test_valid_teams():
    teams = [
        [
            {"student_id": "S001"},
            {"student_id": "S002"}
        ],
        [
            {"student_id": "S003"},
            {"student_id": "S004"}
        ]
    ]

    result = validate_teams(teams, required_team_size=2)

    assert result["valid"] is True
    assert result["errors"] == []


def test_duplicate_student_assignment():
    teams = [
        [
            {"student_id": "S001"},
            {"student_id": "S002"}
        ],
        [
            {"student_id": "S002"},
            {"student_id": "S003"}
        ]
    ]

    result = validate_teams(teams, required_team_size=2)

    assert result["valid"] is False
    assert any("assigned more than once" in error
               for error in result["errors"])


def test_invalid_team_size():
    teams = [
        [
            {"student_id": "S001"},
            {"student_id": "S002"},
            {"student_id": "S003"}
        ]
    ]

    result = validate_teams(teams, required_team_size=2)

    assert result["valid"] is False
    assert any("Expected 2" in error for error in result["errors"])


def test_missing_student_id():
    teams = [
        [
            {"student_id": "S001"},
            {"name": "Student without ID"}
        ]
    ]

    result = validate_teams(teams, required_team_size=2)

    assert result["valid"] is False
    assert any("without a student ID" in error
               for error in result["errors"])




def test_create_initial_teams():
    students = [
        {
            "student_id": f"S{i:03}",
            "name": f"Student {i}",
            "technical_skills": ["Python", "SQL"],
            "non_technical_skills": ["Communication"],
            "interests": ["AI"],
            "experience_level": "Intermediate",
            "preferred_role": "Developer",
            "availability": {
                "Monday": 3,
                "Tuesday": 3,
                "Wednesday": 3,
                "Thursday": 3,
                "Friday": 3,
                "Saturday": 0,
                "Sunday": 0
            }
        }
        for i in range(1, 11)
    ]

    project = {
        "essential_skills": ["Python"],
        "preferred_skills": ["SQL"],
        "project_topics": ["AI"],
        "required_non_technical_skills": ["Communication"],
        "required_weekly_hours": 10
    }

    teams = create_initial_teams(
        students,
        project,
        max_team_size=4
    )

    assert len(teams) == 3
    assert [len(team) for team in teams] == [4, 3, 3]

    assigned_ids = [
        student["student_id"]
        for team in teams
        for student in team
    ]

    assert len(assigned_ids) == 10
    assert len(set(assigned_ids)) == 10


def test_create_initial_teams_with_empty_students():
    students = []
    project = {}

    teams = create_initial_teams(
        students,
        project,
        max_team_size=4
    )

    assert teams == []


def test_create_initial_teams_with_invalid_max_size():
    students = [
        {"student_id": "S001"}
    ]
    project = {}

    import pytest

    with pytest.raises(ValueError):
        create_initial_teams(
            students,
            project,
            max_team_size=0
        )

def test_calculate_objective_score(monkeypatch):

    # Simulate two team quality scores
    scores = iter([90.0, 70.0])

    # Replace metric and scoring functions for this test
    monkeypatch.setattr(
        "agents.team_formation_agent.calculate_team_metrics",
        lambda team, project: {}
    )

    monkeypatch.setattr(
        "agents.team_formation_agent.calculate_team_score",
        lambda metrics: next(scores)
    )

    teams = [
        [{"student_id": "S001"}],
        [{"student_id": "S002"}]
    ]

    project = {}

    result = calculate_objective_score(
        teams,
        project,
        lambda_value=0.5
    )

    # Mean = 80, standard deviation = 10
    # Objective = 80 - (0.5 * 10) = 75
    assert result == 75.0


def test_calculate_objective_score_with_empty_teams():

    result = calculate_objective_score(
        [],
        {},
        lambda_value=0.5
    )

    assert result == 0


def test_create_candidate_teams():

    teams = [
        [{"student_id": "S001"}, {"student_id": "S002"}],
        [{"student_id": "S003"}, {"student_id": "S004"}]
    ]

    candidate = create_candidate_teams(teams)

    assert candidate == teams
    assert candidate is not teams
    assert candidate[0] is not teams[0]


def test_generate_student_swaps():

    teams = [
        [{"student_id": "S001"}, {"student_id": "S002"}],
        [{"student_id": "S003"}, {"student_id": "S004"}]
    ]

    swaps = generate_student_swaps(teams)

    assert len(swaps) == 4


def test_apply_student_swap():

    teams = [
        [{"student_id": "S001"}, {"student_id": "S002"}],
        [{"student_id": "S003"}, {"student_id": "S004"}]
    ]

    swap = {
        "team_a_index": 0,
        "team_b_index": 1,
        "student_a": teams[0][0],
        "student_b": teams[1][0]
    }

    candidate = apply_student_swap(teams, swap)

    assert candidate[0][0]["student_id"] == "S003"
    assert candidate[1][0]["student_id"] == "S001"

    # Original teams must remain unchanged
    assert teams[0][0]["student_id"] == "S001"
    assert teams[1][0]["student_id"] == "S003"

def test_optimise_teams_improves_quality(monkeypatch):

    teams = [
        [
            {"student_id": "S001"},
            {"student_id": "S002"}
        ],
        [
            {"student_id": "S003"},
            {"student_id": "S004"}
        ]
    ]

    swap = {
        "team_a_index": 0,
        "team_b_index": 1,
        "student_a": teams[0][1],
        "student_b": teams[1][1]
    }

    swap_calls = iter([[swap], []])

    monkeypatch.setattr(
        "agents.team_formation_agent.generate_student_swaps",
        lambda teams: next(swap_calls)
    )

    # Simulate team scores for the initial and swapped arrangements.
    score_mapping = {
        frozenset(["S001", "S002"]): 0.0,
        frozenset(["S003", "S004"]): 100.0,
        frozenset(["S001", "S004"]): 50.0,
        frozenset(["S002", "S003"]): 50.0
    }

    def fake_metrics(team, project):
        student_ids = frozenset(
            student["student_id"] for student in team
        )
        return {"score": score_mapping[student_ids]}

    monkeypatch.setattr(
        "agents.team_formation_agent.calculate_team_metrics",
        fake_metrics
    )

    monkeypatch.setattr(
        "agents.team_formation_agent.calculate_team_score",
        lambda metrics: metrics["score"]
    )

    result = optimise_teams(
        teams,
        {},
        max_iterations=100
    )

    assert result["initial_objective_score"] == 25.0
    assert result["final_objective_score"] == 50.0
    assert result["iterations"] == 1
    assert result["improved"] is True

    # Original teams remain unchanged.
    assert teams[0][1]["student_id"] == "S002"


def test_optimise_teams_stops_without_improvement(monkeypatch):

    teams = [
        [{"student_id": "S001"}],
        [{"student_id": "S002"}]
    ]

    swap = {
        "team_a_index": 0,
        "team_b_index": 1,
        "student_a": teams[0][0],
        "student_b": teams[1][0]
    }

    monkeypatch.setattr(
        "agents.team_formation_agent.generate_student_swaps",
        lambda teams: [swap]
    )

    monkeypatch.setattr(
        "agents.team_formation_agent.calculate_team_metrics",
        lambda team, project: {"score": 70.0}
    )

    monkeypatch.setattr(
        "agents.team_formation_agent.calculate_team_score",
        lambda metrics: metrics["score"]
    )

    result = optimise_teams(
        teams,
        {},
        max_iterations=100
    )

    assert result["initial_objective_score"] == 70.0
    assert result["final_objective_score"] == 70.0
    assert result["iterations"] == 0
    assert result["improved"] is False


def test_optimise_teams_respects_iteration_limit(monkeypatch):

    teams = [
        [{"student_id": "S001"}],
        [{"student_id": "S002"}]
    ]

    # Generate a valid swap using the current team arrangement.
    def fake_generate_swaps(current_teams):
        return [{
            "team_a_index": 0,
            "team_b_index": 1,
            "student_a": current_teams[0][0],
            "student_b": current_teams[1][0]
        }]

    monkeypatch.setattr(
        "agents.team_formation_agent.generate_student_swaps",
        fake_generate_swaps
    )

    # Simulate increasing scores for successive iterations.
    scores = iter([10.0, 10.0, 20.0, 20.0, 30.0, 30.0])

    monkeypatch.setattr(
        "agents.team_formation_agent.calculate_team_metrics",
        lambda team, project: {"score": next(scores)}
    )

    monkeypatch.setattr(
        "agents.team_formation_agent.calculate_team_score",
        lambda metrics: metrics["score"]
    )

    result = optimise_teams(
        teams,
        {},
        max_iterations=2
    )

    assert result["iterations"] == 2
    assert result["improved"] is True
    assert result["initial_objective_score"] == 10.0
    assert result["final_objective_score"] == 30.0



def test_optimise_teams_rejects_negative_iterations():

    import pytest

    teams = [
        [{"student_id": "S001"}],
        [{"student_id": "S002"}]
    ]

    with pytest.raises(ValueError):
        optimise_teams(
            teams,
            {},
            max_iterations=-1
        )


def test_optimise_teams_rejects_negative_lambda():

    import pytest

    teams = [
        [{"student_id": "S001"}],
        [{"student_id": "S002"}]
    ]

    with pytest.raises(ValueError):
        optimise_teams(
            teams,
            {},
            lambda_value=-0.5
        )



# ==========================================================
# Tests for run_team_formation_agent()
# ==========================================================

import pytest

from agents.team_formation_agent import run_team_formation_agent


def create_integration_test_data():

    students = [
        {
            "student_id": "S001",
            "name": "Alex",
            "technical_skills": ["Python", "SQL"],
            "non_technical_skills": ["Teamwork"],
            "interests": ["AI", "Machine Learning"],
            "experience_level": "Advanced",
            "preferred_role": "Developer",
            "availability": {
                "Monday": 3,
                "Tuesday": 2,
                "Wednesday": 2,
                "Thursday": 2,
                "Friday": 2,
                "Saturday": 0,
                "Sunday": 0
            }
        },
        {
            "student_id": "S002",
            "name": "Sarah",
            "technical_skills": ["JavaScript", "HTML"],
            "non_technical_skills": ["Communication"],
            "interests": ["Web Development"],
            "experience_level": "Beginner",
            "preferred_role": "Designer",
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
            "student_id": "S003",
            "name": "David",
            "technical_skills": ["Python", "Machine Learning"],
            "non_technical_skills": ["Leadership"],
            "interests": ["AI", "Machine Learning"],
            "experience_level": "Intermediate",
            "preferred_role": "Researcher",
            "availability": {
                "Monday": 2,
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
            "non_technical_skills": ["Teamwork"],
            "interests": ["Database"],
            "experience_level": "Beginner",
            "preferred_role": "Database Developer",
            "availability": {
                "Monday": 2,
                "Tuesday": 2,
                "Wednesday": 2,
                "Thursday": 3,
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


def test_run_team_formation_agent_success():

    students, project = create_integration_test_data()

    result = run_team_formation_agent(
        students=students,
        project=project,
        max_team_size=3
    )

    assert result["success"] is True
    assert result["status"] in [
        "completed",
        "completed_with_warnings"
    ]
    assert result["total_students"] == 5
    assert result["total_teams"] == 2
    assert len(result["teams"]) == 2


def test_run_team_formation_assigns_every_student_once():

    students, project = create_integration_test_data()

    result = run_team_formation_agent(
        students=students,
        project=project,
        max_team_size=3
    )

    assigned_ids = [
        student_id
        for team in result["teams"]
        for student_id in team["student_ids"]
    ]

    original_ids = [
        student["student_id"]
        for student in students
    ]

    assert len(assigned_ids) == len(original_ids)
    assert len(set(assigned_ids)) == len(assigned_ids)
    assert set(assigned_ids) == set(original_ids)


def test_run_team_formation_respects_maximum_team_size():

    students, project = create_integration_test_data()

    result = run_team_formation_agent(
        students=students,
        project=project,
        max_team_size=3
    )

    for team in result["teams"]:
        assert team["team_size"] <= 3

    team_sizes = sorted(
        [team["team_size"] for team in result["teams"]],
        reverse=True
    )

    assert team_sizes == [3, 2]


def test_run_team_formation_returns_metrics_and_scores():

    students, project = create_integration_test_data()

    result = run_team_formation_agent(
        students=students,
        project=project,
        max_team_size=3
    )

    expected_metrics = [
        "technical_skill_coverage",
        "interest_alignment",
        "role_diversity",
        "experience_balance",
        "availability_compatibility",
        "non_technical_skill_diversity",
        "essential_skill_coverage",
        "preferred_skill_coverage"
    ]

    for team in result["teams"]:

        assert "overall_score" in team
        assert "metrics" in team
        assert "skill_coverage" in team

        for metric in expected_metrics:
            assert metric in team["metrics"]

        assert 0 <= team["overall_score"] <= 100


def test_run_team_formation_warns_about_missing_essential_skills():

    students, project = create_integration_test_data()

    project["essential_skills"] = ["Rust"]

    result = run_team_formation_agent(
        students=students,
        project=project,
        max_team_size=3
    )

    assert result["status"] == "completed_with_warnings"
    assert len(result["warnings"]) > 0

    for team in result["teams"]:
        assert "Rust" in team["missing_essential_skills"]


def test_run_team_formation_rejects_empty_students():

    _, project = create_integration_test_data()

    with pytest.raises(ValueError, match="At least one student"):
        run_team_formation_agent(
            students=[],
            project=project,
            max_team_size=3
        )
