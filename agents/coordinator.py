
"""
CampusConnect Coordinator

Coordinates the execution of:
1. Student Data Agent
2. Team Formation Agent
3. Explanation and Evaluation Agent
"""

from agents.student_data_agent import run_student_data_agent
from agents.team_formation_agent import run_team_formation_agent
from agents.explanation_agent import run_explanation_evaluation_agent
from evaluation.metrics import evaluate_teams


def run_campusconnect(
    students,
    project,
    max_team_size,
    max_iterations=100,
    lambda_value=0.5
):
    """
    Run the complete CampusConnect multi-agent workflow.

    Agent 1:
        Validates and standardises student data.

    Agent 2:
        Forms and optimises student teams.

    Agent 3:
        Explains and evaluates the generated teams.

    Returns:
        A dictionary containing the results from all three agents.
    """

    # --------------------------------------------------
    # 1. Validate the input
    # --------------------------------------------------

    if not isinstance(students, list) or not students:
        raise ValueError("A non-empty students list is required.")

    if not isinstance(project, dict):
        raise ValueError("Project details must be a dictionary.")

    if (
        not isinstance(max_team_size, int)
        or isinstance(max_team_size, bool)
        or max_team_size < 1
    ):
        raise ValueError("Maximum team size must be a positive integer.")

    if len(students) < 1:
        raise ValueError("At least one student is required.")

    # --------------------------------------------------
    # 2. Run Agent 1 - Student Data Agent
    # --------------------------------------------------

    student_data_result = run_student_data_agent(students)

    if not student_data_result["success"]:
        return {
            "success": False,
            "status": "student_data_validation_failed",
            "agent": "Student Data Agent",
            "student_data_result": student_data_result
        }

    valid_students = student_data_result["valid_students"]

    if not valid_students:
        return {
            "success": False,
            "status": "no_valid_students",
            "student_data_result": student_data_result
        }

    # --------------------------------------------------
    # 3. Run Agent 2 - Team Formation Agent
    # --------------------------------------------------

    formation_result = run_team_formation_agent(
        students=valid_students,
        project=project,
        max_team_size=max_team_size,
        max_iterations=max_iterations,
        lambda_value=lambda_value
    )

    if not formation_result.get("success"):
        return {
            "success": False,
            "status": "team_formation_failed",
            "student_data_result": student_data_result,
            "formation_result": formation_result
        }

    # --------------------------------------------------
    # 4. Run Agent 3 - Explanation and Evaluation Agent
    # --------------------------------------------------

    explanation_result = run_explanation_evaluation_agent(
        formation_result=formation_result,
        project=project
    )

    # --------------------------------------------------
    # 5. Calculate team evaluations
    # --------------------------------------------------

    evaluation_result = evaluate_teams(
        formation_result.get("teams", []),
        project
    )

    # --------------------------------------------------
    # 6. Determine final workflow status
    # --------------------------------------------------

    has_warnings = (
        student_data_result["status"] == "completed_with_warnings"
        or formation_result.get("status") == "completed_with_warnings"
    )

    final_status = (
        "completed_with_warnings"
        if has_warnings
        else "completed"
    )

    # --------------------------------------------------
    # 7. Return complete results
    # --------------------------------------------------

    return {
        "success": True,
        "status": final_status,
        "coordinator": "CampusConnect Coordinator",

        "student_data_agent": student_data_result,

        "team_formation_agent": formation_result,

        "explanation_evaluation_agent": explanation_result,

        "evaluation": evaluation_result,

        "summary": {
            "total_students_received": len(students),
            "valid_students": len(valid_students),
            "invalid_students": len(
                student_data_result["invalid_students"]
            ),
            "total_teams": formation_result["total_teams"],
            "lecturer_review_required": True
        }
    }


