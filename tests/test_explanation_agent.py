
import pytest

from agents.explanation_agent import (
    analyse_missing_skills,
    analyse_team_metrics,
    generate_team_explanations,
    generate_team_strengths,
    generate_team_weaknesses,
    generate_recommendations,
    calculate_improvement_percentage,
    compare_formation_methods,
    calculate_experiment_statistics,
    generate_evaluation_summary,
    evaluate_single_method,
    run_explanation_evaluation_agent
)


# =========================================
# 1. TEAM METRIC ANALYSIS TESTS
# =========================================

def test_analyse_team_metrics():
    metrics = {
        "technical_skill_coverage": 90,
        "interest_alignment": 75,
        "role_diversity": 55,
        "experience_balance": 85,
        "availability_compatibility": 60,
        "non_technical_skill_diversity": 40
    }

    result = analyse_team_metrics(metrics)

    assert result["technical_skill_coverage"]["classification"] == "Strong"
    assert result["interest_alignment"]["classification"] == "Moderate"
    assert result["role_diversity"]["classification"] == "Needs improvement"
    assert result["experience_balance"]["score"] == 85


def test_analyse_team_metrics_rejects_missing_metric():
    metrics = {
        "technical_skill_coverage": 90
    }

    with pytest.raises(ValueError):
        analyse_team_metrics(metrics)


def test_analyse_team_metrics_rejects_invalid_score():
    metrics = {
        "technical_skill_coverage": 110,
        "interest_alignment": 75,
        "role_diversity": 55,
        "experience_balance": 85,
        "availability_compatibility": 60,
        "non_technical_skill_diversity": 40
    }

    with pytest.raises(ValueError):
        analyse_team_metrics(metrics)


# =========================================
# 2. TEAM STRENGTHS AND WEAKNESSES TESTS
# =========================================

def test_generate_team_strengths():
    metric_analysis = {
        "technical_skill_coverage": {
            "score": 90,
            "classification": "Strong"
        },
        "interest_alignment": {
            "score": 50,
            "classification": "Needs improvement"
        }
    }

    result = generate_team_strengths(metric_analysis)

    assert len(result) == 1
    assert result[0]["metric"] == "technical_skill_coverage"
    assert result[0]["score"] == 90


def test_generate_team_weaknesses():
    metric_analysis = {
        "technical_skill_coverage": {
            "score": 90,
            "classification": "Strong"
        },
        "interest_alignment": {
            "score": 40,
            "classification": "Needs improvement"
        }
    }

    result = generate_team_weaknesses(metric_analysis)

    assert len(result) == 1
    assert result[0]["metric"] == "interest_alignment"
    assert result[0]["score"] == 40


# =========================================
# 3. TEAM EXPLANATION TEST
# =========================================

def test_generate_team_explanations():
    metric_analysis = {
        "technical_skill_coverage": {
            "score": 90,
            "classification": "Strong"
        },
        "interest_alignment": {
            "score": 70,
            "classification": "Moderate"
        },
        "role_diversity": {
            "score": 40,
            "classification": "Needs improvement"
        }
    }

    result = generate_team_explanations(metric_analysis)

    assert len(result) == 3
    assert any("Strong" in explanation for explanation in result)
    assert any("Moderate" in explanation for explanation in result)
    assert any("Needs improvement" in explanation for explanation in result)


# =========================================
# 4. MISSING ESSENTIAL SKILLS TESTS
# =========================================

def test_analyse_missing_skills():
    team = [
        {
            "student_id": "S001",
            "technical_skills": ["Python", "SQL"]
        },
        {
            "student_id": "S002",
            "technical_skills": ["HTML", "CSS"]
        }
    ]

    project = {
        "essential_skills": ["Python", "SQL", "Machine Learning"]
    }

    result = analyse_missing_skills(team, project)

    assert result["all_essential_skills_covered"] is False
    assert result["missing_essential_skills"] == ["Machine Learning"]


def test_analyse_missing_skills_all_covered():
    team = [
        {
            "student_id": "S001",
            "technical_skills": ["Python", "SQL"]
        },
        {
            "student_id": "S002",
            "technical_skills": ["Machine Learning"]
        }
    ]

    project = {
        "essential_skills": ["Python", "SQL", "Machine Learning"]
    }

    result = analyse_missing_skills(team, project)

    assert result["all_essential_skills_covered"] is True
    assert result["missing_essential_skills"] == []


# =========================================
# 5. RECOMMENDATION TESTS
# =========================================

def test_generate_recommendations_for_weak_metrics():
    metric_analysis = {
        "technical_skill_coverage": {
            "score": 40,
            "classification": "Needs improvement"
        },
        "interest_alignment": {
            "score": 85,
            "classification": "Strong"
        }
    }

    missing_skill_analysis = {
        "missing_essential_skills": [],
        "all_essential_skills_covered": True
    }

    result = generate_recommendations(
        metric_analysis,
        missing_skill_analysis
    )

    assert len(result) >= 1
    assert any(
        "technical" in item["recommendation"].lower()
        for item in result
    )


def test_generate_recommendations_for_missing_skills():
    metric_analysis = {
        "technical_skill_coverage": {
            "score": 90,
            "classification": "Strong"
        }
    }

    missing_skill_analysis = {
        "missing_essential_skills": ["Python"],
        "all_essential_skills_covered": False
    }

    result = generate_recommendations(
        metric_analysis,
        missing_skill_analysis
    )

    assert len(result) >= 1
    assert any(
        "python" in item["recommendation"].lower()
        for item in result
    )


# =========================================
# 6. IMPROVEMENT PERCENTAGE TESTS
# =========================================

def test_calculate_improvement_percentage():
    result = calculate_improvement_percentage(60, 75)

    assert result == 25.0


def test_calculate_negative_improvement():
    result = calculate_improvement_percentage(80, 60)

    assert result == -25.0


def test_calculate_improvement_with_zero_baseline():
    result = calculate_improvement_percentage(0, 75)

    assert result is None


def test_calculate_improvement_rejects_invalid_baseline_score():
    with pytest.raises(ValueError):
        calculate_improvement_percentage(150, 75)


def test_calculate_improvement_rejects_invalid_campusconnect_score():
    with pytest.raises(ValueError):
        calculate_improvement_percentage(60, 150)


# =========================================
# 7. FORMATION METHOD COMPARISON TESTS
# =========================================

def test_compare_formation_methods():
    method_results = {
        "random": 55,
        "skills_only": 68,
        "campusconnect": 82
    }

    result = compare_formation_methods(method_results)

    assert result["best_method"] == "campusconnect"
    assert result["highest_team_quality"] == 82
    assert len(result["comparison"]) == 3


def test_compare_formation_methods_rejects_missing_method():
    method_results = {
        "random": 55,
        "skills_only": 68
    }

    with pytest.raises(ValueError):
        compare_formation_methods(method_results)


# =========================================
# 8. EXPERIMENT STATISTICS TESTS
# =========================================

def test_calculate_experiment_statistics():
    scores = [70, 75, 72, 78, 75]

    result = calculate_experiment_statistics(scores)

    assert result["number_of_runs"] == 5
    assert result["mean_score"] == 74
    assert result["minimum_score"] == 70
    assert result["maximum_score"] == 78
    assert result["standard_deviation"] > 0


def test_calculate_experiment_statistics_rejects_empty_list():
    with pytest.raises(ValueError):
        calculate_experiment_statistics([])


def test_calculate_experiment_statistics_rejects_invalid_score():
    with pytest.raises(ValueError):
        calculate_experiment_statistics([70, 85, 120])


# =========================================
# 9. EVALUATION SUMMARY TEST
# =========================================

def test_generate_evaluation_summary():
    comparison = {
        "comparison": {
            "random": {
                "overall_team_quality": 55
            },
            "skills_only": {
                "overall_team_quality": 68
            },
            "campusconnect": {
                "overall_team_quality": 82
            }
        },
        "best_method": "campusconnect",
        "highest_team_quality": 82
    }

    experiment_statistics = {
        "number_of_runs": 5,
        "mean_score": 75,
        "standard_deviation": 3.5
    }

    result = generate_evaluation_summary(
        comparison,
        experiment_statistics
    )

    assert isinstance(result, str)
    assert "Campusconnect" in result
    assert "82" in result
    assert "standard deviation" in result


# =========================================
# 10. SINGLE METHOD EVALUATION TESTS
# =========================================

def test_evaluate_single_method():
    formation_result = {
        "teams": [
            {
                "team_id": "T001",
                "overall_score": 80,
                "metrics": {
                    "technical_skill_coverage": 90,
                    "interest_alignment": 80,
                    "role_diversity": 70,
                    "experience_balance": 80,
                    "availability_compatibility": 85,
                    "non_technical_skill_diversity": 75
                }
            },
            {
                "team_id": "T002",
                "overall_score": 70,
                "metrics": {
                    "technical_skill_coverage": 80,
                    "interest_alignment": 70,
                    "role_diversity": 60,
                    "experience_balance": 70,
                    "availability_compatibility": 75,
                    "non_technical_skill_diversity": 65
                }
            }
        ]
    }

    result = evaluate_single_method(
        "campusconnect",
        formation_result
    )

    assert result["method"] == "campusconnect"
    assert result["total_teams"] == 2
    assert result["average_overall_team_quality"] == 75
    assert result["average_metrics"]["technical_skill_coverage"] == 85


def test_evaluate_single_method_rejects_empty_teams():
    formation_result = {
        "teams": []
    }

    with pytest.raises(ValueError):
        evaluate_single_method(
            "campusconnect",
            formation_result
        )


# =========================================
# 11. MAIN AGENT 3 INTEGRATION TEST
# =========================================

def test_run_explanation_evaluation_agent():
    formation_result = {
        "success": True,
        "teams": [
            {
                "team_id": "T001",
                "student_ids": ["S001", "S002"],
                "students": [
                    {
                        "student_id": "S001",
                        "technical_skills": ["Python", "SQL"]
                    },
                    {
                        "student_id": "S002",
                        "technical_skills": ["Machine Learning"]
                    }
                ],
                "overall_score": 85,
                "metrics": {
                    "technical_skill_coverage": 90,
                    "interest_alignment": 80,
                    "role_diversity": 70,
                    "experience_balance": 80,
                    "availability_compatibility": 85,
                    "non_technical_skill_diversity": 75
                }
            }
        ]
    }

    project = {
        "essential_skills": [
            "Python",
            "SQL",
            "Machine Learning"
        ]
    }

    result = run_explanation_evaluation_agent(
        formation_result,
        project
    )

    assert result["success"] is True
    assert result["total_teams_analysed"] == 1
    assert result["lecturer_review_required"] is True

    team_report = result["team_reports"][0]

    assert team_report["team_id"] == "T001"
    assert team_report["overall_score"] == 85
    assert team_report["missing_skill_analysis"][
        "all_essential_skills_covered"
    ] is True
