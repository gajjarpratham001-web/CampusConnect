from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse

from agents.student_data_agent import run_student_data_agent
from agents.coordinator import run_campusconnect
from agents.lecturer_review_agent import move_student_between_teams

from database.db import initialise_database
from database.review_schema import initialise_lecturer_review_tables
from database.operations import (
    save_students,
    save_project,
    save_teams,
    save_team_members,
    save_evaluations
)

from database.review_operations import (
    save_lecturer_review,
    update_lecturer_review_status
)

from exports.csv_export import export_project_to_csv


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Create missing SQLite tables on first launch, preserving existing records."""
    initialise_database()
    initialise_lecturer_review_tables()
    yield


app = FastAPI(
    lifespan=lifespan,
    title="CampusConnect API",
    description="API for the CampusConnect multi-agent team formation system",
    version="1.0.0"
)


@app.get("/")
def home():
    return {
        "message": "Welcome to CampusConnect API",
        "status": "running"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }


# ============================================================
# STUDENT DATA AGENT
# ============================================================

@app.post("/api/v1/agents/student-data")
def student_data_agent_endpoint(payload: dict):

    students = payload.get("students")

    if not isinstance(students, list):
        raise HTTPException(
            status_code=400,
            detail="A students list is required."
        )

    if len(students) == 0:
        raise HTTPException(
            status_code=400,
            detail="At least one student is required."
        )

    result = run_student_data_agent(students)

    return result


# ============================================================
# CAMPUSCONNECT TEAM FORMATION
# ============================================================

@app.post("/api/v1/campusconnect/run")
def run_campusconnect_endpoint(payload: dict):

    students = payload.get("students")
    project = payload.get("project")
    max_team_size = payload.get("max_team_size")

    if not isinstance(students, list) or not students:
        raise HTTPException(
            status_code=400,
            detail="A non-empty students list is required."
        )

    if not isinstance(project, dict):
        raise HTTPException(
            status_code=400,
            detail="Project details must be provided as a dictionary."
        )

    if (
        not isinstance(max_team_size, int)
        or isinstance(max_team_size, bool)
        or max_team_size < 1
    ):
        raise HTTPException(
            status_code=400,
            detail="max_team_size must be a positive integer."
        )

    try:
        result = run_campusconnect(
            students=students,
            project=project,
            max_team_size=max_team_size,
            max_iterations=payload.get("max_iterations", 100),
            lambda_value=payload.get("lambda_value", 0.5)
        )

        return result

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )


# ============================================================
# LECTURER REVIEW - STUDENT REASSIGNMENT
# ============================================================

@app.post("/api/v1/lecturer-review/move-student")
def lecturer_move_student_endpoint(payload: dict):

    teams = payload.get("teams")
    project = payload.get("project")
    student_id = payload.get("student_id")
    source_team_id = payload.get("source_team_id")
    destination_team_id = payload.get("destination_team_id")
    max_team_size = payload.get("max_team_size")

    if not isinstance(teams, list) or not teams:
        raise HTTPException(
            status_code=400,
            detail="A non-empty teams list is required."
        )

    if not isinstance(project, dict):
        raise HTTPException(
            status_code=400,
            detail="Project details are required."
        )

    if not student_id or not source_team_id or not destination_team_id:
        raise HTTPException(
            status_code=400,
            detail=(
                "Student ID, source team and destination team "
                "are required."
            )
        )

    if (
        not isinstance(max_team_size, int)
        or isinstance(max_team_size, bool)
        or max_team_size < 1
    ):
        raise HTTPException(
            status_code=400,
            detail="Maximum team size must be a positive integer."
        )

    try:
        result = move_student_between_teams(
            teams=teams,
            student_id=student_id,
            source_team_id=source_team_id,
            destination_team_id=destination_team_id,
            project=project,
            max_team_size=max_team_size
        )

        return result

    except (ValueError, TypeError) as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )


# ============================================================
# LECTURER REVIEW - SAVE REVIEWED TEAMS
# ============================================================

@app.post("/api/v1/lecturer-review/save")
def save_lecturer_review_endpoint(payload: dict):

    project_id = payload.get("project_id")
    original_teams = payload.get("original_teams")
    reviewed_teams = payload.get("reviewed_teams")
    evaluation = payload.get("evaluation")
    review_notes = payload.get("review_notes", "")

    if (
        not isinstance(project_id, int)
        or isinstance(project_id, bool)
        or project_id < 1
    ):
        raise HTTPException(
            status_code=400,
            detail="A valid project ID is required."
        )

    try:
        result = save_lecturer_review(
            project_id=project_id,
            original_teams=original_teams,
            reviewed_teams=reviewed_teams,
            evaluation=evaluation,
            review_notes=review_notes
        )

        return result

    except (ValueError, TypeError) as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )


# ============================================================
# LECTURER REVIEW - APPROVE OR REJECT
# ============================================================

@app.patch("/api/v1/lecturer-review/{review_id}/status")
def update_lecturer_review_status_endpoint(
    review_id: int,
    payload: dict
):

    status = payload.get("status")

    try:
        result = update_lecturer_review_status(
            review_id=review_id,
            status=status
        )

        return result

    except (ValueError, TypeError) as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )


# ============================================================
# SAVE ORIGINAL CAMPUSCONNECT RESULTS
# ============================================================

@app.post("/api/v1/results/save")
def save_campusconnect_results(payload: dict):

    project = payload.get("project")
    result = payload.get("result")

    if not isinstance(project, dict):
        raise HTTPException(
            status_code=400,
            detail="Project details are required."
        )

    if not isinstance(result, dict) or result.get("success") is not True:
        raise HTTPException(
            status_code=400,
            detail="A successful CampusConnect result is required."
        )

    student_data = result.get("student_data_agent", {})
    formation_data = result.get("team_formation_agent", {})
    explanation_data = result.get("explanation_evaluation_agent", {})

    students = student_data.get("valid_students", [])
    teams = formation_data.get("teams", [])
    reports = explanation_data.get("team_reports", [])

    if not students or not teams or not reports:
        raise HTTPException(
            status_code=400,
            detail="Student, team and evaluation data must be available."
        )

    try:
        saved_students = save_students(students)

        project_id = save_project(project)

        database_teams = []

        for team in teams:
            updated_team = team.copy()
            updated_team["team_id"] = (
                f"PROJECT_{project_id}_{team['team_id']}"
            )
            database_teams.append(updated_team)

        database_reports = []

        for report in reports:
            updated_report = report.copy()
            updated_report["team_id"] = (
                f"PROJECT_{project_id}_{report['team_id']}"
            )
            database_reports.append(updated_report)

        saved_teams = save_teams(project_id, database_teams)

        saved_members = save_team_members(database_teams)

        saved_evaluations = save_evaluations(database_reports)

        return {
            "success": True,
            "message": "CampusConnect results saved successfully.",
            "project_id": project_id,
            "saved_students": saved_students,
            "saved_teams": saved_teams,
            "saved_team_members": saved_members,
            "saved_evaluations": saved_evaluations
        }

    except (KeyError, TypeError, ValueError) as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )


# ============================================================
# CSV EXPORT DOWNLOAD
# ============================================================

@app.get("/api/v1/exports/projects/{project_id}/csv")
def download_project_csv(project_id: int):

    try:
        result = export_project_to_csv(project_id)

        return FileResponse(
            path=result["file_path"],
            media_type="text/csv",
            filename=f"project_{project_id}_teams.csv"
        )

    except ValueError as error:
        raise HTTPException(
            status_code=404,
            detail=str(error)
        )

    except PermissionError:
        raise HTTPException(
            status_code=423,
            detail="The CSV file is currently locked. Close it and try again."
        )

    except OSError as error:
        raise HTTPException(
            status_code=500,
            detail=f"CSV export failed: {str(error)}"
        )
