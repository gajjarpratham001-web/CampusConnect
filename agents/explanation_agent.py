
def analyse_team_metrics(metrics):
    """
    Analyse team metrics and classify their performance.

    Strong: 80-100
    Moderate: 60-79.99
    Needs improvement: Below 60
    """

    required_metrics = [
        "technical_skill_coverage",
        "interest_alignment",
        "role_diversity",
        "experience_balance",
        "availability_compatibility",
        "non_technical_skill_diversity"
    ]

    if not isinstance(metrics, dict):
        raise ValueError("Metrics must be provided as a dictionary.")

    analysis = {}

    for metric in required_metrics:

        if metric not in metrics:
            raise ValueError(f"Missing metric: {metric}")

        score = metrics[metric]

        if (
            not isinstance(score, (int, float))
            or isinstance(score, bool)
            or not 0 <= score <= 100
        ):
            raise ValueError(
                f"{metric} must be a number between 0 and 100."
            )

        if score >= 80:
            classification = "Strong"

        elif score >= 60:
            classification = "Moderate"

        else:
            classification = "Needs improvement"

        analysis[metric] = {
            "score": score,
            "classification": classification
        }

    return analysis


def generate_team_strengths(metric_analysis):
    """
    Identify strong areas of a team.
    """

    strengths = []

    for metric, details in metric_analysis.items():

        if details["classification"] == "Strong":

            strengths.append({
                "metric": metric,
                "score": details["score"],
                "description": (
                    f"{metric.replace('_', ' ').title()} "
                    f"is strong with a score of {details['score']}%."
                )
            })

    return strengths


def generate_team_weaknesses(metric_analysis):
    """
    Identify areas where a team needs improvement.
    """

    weaknesses = []

    for metric, details in metric_analysis.items():

        if details["classification"] == "Needs improvement":

            weaknesses.append({
                "metric": metric,
                "score": details["score"],
                "description": (
                    f"{metric.replace('_', ' ').title()} "
                    f"needs improvement with a score of "
                    f"{details['score']}%."
                )
            })

    return weaknesses


def generate_team_explanations(metric_analysis):
    """
    Generate understandable explanations for team performance.
    """

    explanations = []

    metric_names = {
        "technical_skill_coverage": "Technical skill coverage",
        "interest_alignment": "Interest alignment",
        "role_diversity": "Role diversity",
        "experience_balance": "Experience balance",
        "availability_compatibility": "Availability compatibility",
        "non_technical_skill_diversity": "Non-technical skill diversity"
    }

    for metric, details in metric_analysis.items():

        name = metric_names.get(
            metric,
            metric.replace("_", " ").title()
        )

        score = details["score"]
        classification = details["classification"]

        if classification == "Strong":
            explanation = (
                f"{name} is classified as Strong. The team achieved "
                f"{score}%, indicating good performance in this area."
            )

        elif classification == "Moderate":
            explanation = (
                f"{name} is classified as Moderate at {score}%. "
                f"There may be room for improvement."
            )

        else:
            explanation = (
                f"{name} is classified as Needs improvement. The team "
                f"achieved {score}% in this area."
            )

        explanations.append(explanation)

    return explanations


def analyse_missing_skills(team, project):
    """
    Identify essential project skills that are missing
    from a student team.
    """

    if not isinstance(team, list):
        raise ValueError("Team must be provided as a list.")

    if not isinstance(project, dict):
        raise ValueError("Project must be provided as a dictionary.")

    essential_skills = project.get("essential_skills", [])

    if not isinstance(essential_skills, list):
        raise ValueError("Essential skills must be provided as a list.")

    covered_skills = set()

    for student in team:

        if not isinstance(student, dict):
            raise ValueError("Every student must be a dictionary.")

        technical_skills = student.get("technical_skills", [])

        if not isinstance(technical_skills, list):
            continue

        for skill in technical_skills:

            if isinstance(skill, str) and skill.strip():
                covered_skills.add(skill.strip().lower())

    missing_skills = [
        skill.strip()
        for skill in essential_skills
        if (
            isinstance(skill, str)
            and skill.strip()
            and skill.strip().lower() not in covered_skills
        )
    ]

    return {
        "required_essential_skills": essential_skills,
        "covered_skills": sorted(covered_skills),
        "missing_essential_skills": missing_skills,
        "all_essential_skills_covered": len(missing_skills) == 0
    }


def generate_recommendations(metric_analysis, missing_skill_analysis):
    """
    Generate practical recommendations based on team weaknesses
    and missing essential skills.
    """

    if not isinstance(metric_analysis, dict):
        raise ValueError("Metric analysis must be a dictionary.")

    if not isinstance(missing_skill_analysis, dict):
        raise ValueError("Missing skill analysis must be a dictionary.")

    recommendations = []

    recommendation_rules = {
        "technical_skill_coverage": (
            "Consider providing additional technical support "
            "or training to improve the team's skill coverage."
        ),
        "interest_alignment": (
            "Review whether the project topic matches the "
            "interests of the team members."
        ),
        "role_diversity": (
            "Consider reviewing student role preferences to "
            "improve the diversity of responsibilities."
        ),
        "experience_balance": (
            "Consider providing mentoring or additional support "
            "to students with less experience."
        ),
        "availability_compatibility": (
            "Review the team's weekly workload and available "
            "hours to ensure sufficient project capacity."
        ),
        "non_technical_skill_diversity": (
            "Consider providing opportunities to strengthen "
            "communication, teamwork and other required soft skills."
        )
    }

    # Generate recommendations for weak metrics
    for metric, details in metric_analysis.items():

        if details["classification"] == "Needs improvement":

            recommendation = recommendation_rules.get(metric)

            if recommendation:
                recommendations.append({
                    "type": "metric_improvement",
                    "metric": metric,
                    "recommendation": recommendation
                })

    # Generate recommendations for missing essential skills
    missing_skills = missing_skill_analysis.get(
        "missing_essential_skills", []
    )

    if missing_skills:

        skill_names = ", ".join(missing_skills)

        recommendations.append({
            "type": "missing_essential_skills",
            "missing_skills": missing_skills,
            "recommendation": (
                f"The team is missing the following essential skills: "
                f"{skill_names}. Consider assigning additional technical "
                f"support, providing training, or reviewing whether a "
                f"suitable student can be reassigned to cover these skills."
            )
        })

    if not recommendations:
        recommendations.append({
            "type": "general",
            "recommendation": (
                "The team demonstrates satisfactory performance "
                "across the analysed areas. Continue monitoring "
                "team progress."
            )
        })

    return recommendations


def calculate_improvement_percentage(baseline_score, campusconnect_score):
    """
    Calculate the percentage improvement of CampusConnect
    compared with a baseline method.
    """

    if (
        not isinstance(baseline_score, (int, float))
        or isinstance(baseline_score, bool)
        or not 0 <= baseline_score <= 100
    ):
        raise ValueError("Baseline score must be between 0 and 100.")

    if (
        not isinstance(campusconnect_score, (int, float))
        or isinstance(campusconnect_score, bool)
        or not 0 <= campusconnect_score <= 100
    ):
        raise ValueError("CampusConnect score must be between 0 and 100.")

    if baseline_score == 0:
        return None

    improvement = (
        (campusconnect_score - baseline_score)
        / baseline_score
    ) * 100

    return round(improvement, 2)


def compare_formation_methods(method_results):
    """
    Compare the overall team quality produced by different
    team formation methods.
    """

    if not isinstance(method_results, dict):
        raise ValueError("Method results must be a dictionary.")

    required_methods = [
        "random",
        "skills_only",
        "campusconnect"
    ]

    comparison = {}

    for method in required_methods:

        if method not in method_results:
            raise ValueError(f"Missing results for method: {method}")

        score = method_results[method]

        if (
            not isinstance(score, (int, float))
            or isinstance(score, bool)
            or not 0 <= score <= 100
        ):
            raise ValueError(
                f"{method} score must be between 0 and 100."
            )

        comparison[method] = {
            "overall_team_quality": score
        }

    best_method = max(
        comparison,
        key=lambda method: comparison[method]["overall_team_quality"]
    )

    return {
        "comparison": comparison,
        "best_method": best_method,
        "highest_team_quality": comparison[best_method][
            "overall_team_quality"
        ]
    }


def calculate_experiment_statistics(scores):
    """
    Calculate the mean and standard deviation of scores
    across repeated experiment runs.
    """

    if not isinstance(scores, list) or len(scores) == 0:
        raise ValueError("Scores must be a non-empty list.")

    for score in scores:
        if (
            not isinstance(score, (int, float))
            or isinstance(score, bool)
            or not 0 <= score <= 100
        ):
            raise ValueError("Every score must be between 0 and 100.")

    mean_score = sum(scores) / len(scores)

    variance = sum(
        (score - mean_score) ** 2 for score in scores
    ) / len(scores)

    standard_deviation = variance ** 0.5

    return {
        "number_of_runs": len(scores),
        "mean_score": round(mean_score, 2),
        "standard_deviation": round(standard_deviation, 2),
        "minimum_score": min(scores),
        "maximum_score": max(scores)
    }


def generate_evaluation_summary(comparison, experiment_statistics):
    """
    Generate a readable summary of the experiment results.
    """

    if not isinstance(comparison, dict):
        raise ValueError("Comparison must be a dictionary.")

    if not isinstance(experiment_statistics, dict):
        raise ValueError("Experiment statistics must be a dictionary.")

    comparison_data = comparison.get("comparison")

    if not isinstance(comparison_data, dict) or not comparison_data:
        raise ValueError("Valid comparison results are required.")

    best_method = comparison.get("best_method")

    if best_method not in comparison_data:
        raise ValueError("Best method is missing from comparison results.")

    summaries = []

    for method, results in comparison_data.items():
        score = results.get("overall_team_quality")

        summaries.append(
            f"{method.replace('_', ' ').title()} achieved "
            f"an overall team quality score of {score}."
        )

    best_score = comparison_data[best_method]["overall_team_quality"]

    summary = (
        "Experiment Evaluation Summary\n"
        + "\n".join(summaries)
        + f"\n\nThe highest-scoring method was "
        f"{best_method.replace('_', ' ').title()} "
        f"with a score of {best_score}."
    )

    if "mean_score" in experiment_statistics:
        summary += (
            f"\n\nAcross {experiment_statistics.get('number_of_runs', 0)} "
            f"experiment runs, the mean score was "
            f"{experiment_statistics['mean_score']} and the standard "
            f"deviation was "
            f"{experiment_statistics.get('standard_deviation', 'N/A')}."
        )

    return summary


def evaluate_single_method(method_name, formation_result):
    """
    Calculate average team quality and metric scores
    for one team formation method.
    """

    if not isinstance(method_name, str) or not method_name.strip():
        raise ValueError("A valid method name is required.")

    if not isinstance(formation_result, dict):
        raise ValueError("Formation result must be a dictionary.")

    teams = formation_result.get("teams")

    if not isinstance(teams, list) or len(teams) == 0:
        raise ValueError("Formation result must contain at least one team.")

    metric_names = [
        "technical_skill_coverage",
        "interest_alignment",
        "role_diversity",
        "experience_balance",
        "availability_compatibility",
        "non_technical_skill_diversity"
    ]

    metric_totals = {metric: 0 for metric in metric_names}
    quality_scores = []

    for team in teams:
        if not isinstance(team, dict):
            raise ValueError("Every team must be a dictionary.")

        overall_score = team.get("overall_score")
        metrics = team.get("metrics")

        if (
            not isinstance(overall_score, (int, float))
            or isinstance(overall_score, bool)
            or not 0 <= overall_score <= 100
        ):
            raise ValueError("Every team must have a valid overall score.")

        if not isinstance(metrics, dict):
            raise ValueError("Every team must contain metric scores.")

        quality_scores.append(overall_score)

        for metric in metric_names:
            score = metrics.get(metric)

            if (
                not isinstance(score, (int, float))
                or isinstance(score, bool)
                or not 0 <= score <= 100
            ):
                raise ValueError(f"Invalid or missing metric: {metric}")

            metric_totals[metric] += score

    team_count = len(teams)

    average_metrics = {
        metric: round(total / team_count, 2)
        for metric, total in metric_totals.items()
    }

    return {
        "method": method_name,
        "total_teams": team_count,
        "average_overall_team_quality": round(
            sum(quality_scores) / team_count, 2
        ),
        "average_metrics": average_metrics
    }


def run_explanation_evaluation_agent(formation_result, project):
    """
    Main entry point for the Explanation and Evaluation Agent.
    Analyses generated teams and produces explanations,
    strengths, weaknesses, and recommendations.
    """

    if not isinstance(formation_result, dict):
        raise ValueError("Formation result must be a dictionary.")

    if not isinstance(project, dict):
        raise ValueError("Project details must be a dictionary.")

    if formation_result.get("success") is not True:
        raise ValueError("A successful team formation result is required.")

    teams = formation_result.get("teams")

    if not isinstance(teams, list) or len(teams) == 0:
        raise ValueError("No teams were provided for explanation.")

    team_reports = []

    for team in teams:
        if not isinstance(team, dict):
            raise ValueError("Every team must be a dictionary.")

        metrics = team.get("metrics")

        metric_analysis = analyse_team_metrics(metrics)
        strengths = generate_team_strengths(metric_analysis)
        weaknesses = generate_team_weaknesses(metric_analysis)
        explanations = generate_team_explanations(metric_analysis)

        team_students = team.get("students", [])

        if not isinstance(team_students, list):
            raise ValueError("Team students must be provided as a list.")

        missing_skill_analysis = analyse_missing_skills(
            team_students,
            project
        )

        recommendations = generate_recommendations(
            metric_analysis,
            missing_skill_analysis
        )

        team_reports.append({
            "team_id": team.get("team_id"),
            "student_ids": team.get("student_ids", []),
            "overall_score": team.get("overall_score"),
            "metric_analysis": metric_analysis,
            "strengths": strengths,
            "weaknesses": weaknesses,
            "explanations": explanations,
            "missing_skill_analysis": missing_skill_analysis,
            "recommendations": recommendations
        })

    return {
        "success": True,
        "agent": "Explanation and Evaluation Agent",
        "total_teams_analysed": len(team_reports),
        "team_reports": team_reports,
        "lecturer_review_required": True
    }
