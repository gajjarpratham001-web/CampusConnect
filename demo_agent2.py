import logging
import time

from agents.team_formation_agent import (
    create_initial_teams,
    optimise_teams
)

from data.generate_synthetic_students import generate_clean_dataset
from run_experiment import prepare_students, project

logging.basicConfig(
    level=logging.INFO,
    format="[%(asctime)s] [%(levelname)s] [%(name)s]: %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)

logger = logging.getLogger("Agent2_Optimizer")

# Generate synthetic student profiles
students = prepare_students(
    generate_clean_dataset(seed=42, save=False)
)

start_time = time.perf_counter()

logger.info("Total student profiles: %d", len(students))

# Phase A: Greedy initialisation
logger.info("Executing Phase A: Greedy Initialisation")

initial_teams = create_initial_teams(
    students=students,
    project=project,
    max_team_size=5
)

for index, team in enumerate(initial_teams, start=1):
    student_ids = [student["student_id"] for student in team]

    logger.info(
        "Team_%02d populated with %s",
        index,
        student_ids
    )

# Phase B: Hill Climbing
logger.info("Executing Phase B: Pairwise-Swap Hill Climbing")

result = optimise_teams(
    teams=initial_teams,
    project=project,
    max_iterations=100,
    lambda_value=0.5
)

initial = result["initial_objective_score"]
final = result["final_objective_score"]
iterations = result["iterations"]

logger.info("Initial Objective J(P) = %.2f", initial)

if iterations < 100:
    logger.info(
        "Pairwise search converged after %d iterations",
        iterations
    )
else:
    logger.info("Maximum iteration limit reached")

logger.info("Final Objective J(P) = %.2f", final)
logger.info("Objective Improvement = %.2f", final - initial)
logger.info("Lambda coefficient = 0.5")

logger.info(
    "Execution Time = %.4f seconds",
    time.perf_counter() - start_time
)

logger.info("Agent 2 execution completed successfully")