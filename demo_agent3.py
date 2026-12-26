import logging

from agents.team_formation_agent import run_team_formation_agent
from agents.explanation_agent import run_explanation_evaluation_agent
from data.generate_synthetic_students import generate_clean_dataset
from run_experiment import prepare_students, project

logging.basicConfig(
    level=logging.INFO,
    format="[%(asctime)s] [%(levelname)s] [%(name)s]: %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)

logger = logging.getLogger("Agent3_Evaluator")

# Generate synthetic student profiles
students = prepare_students(
    generate_clean_dataset(seed=42, save=False)
)

# Execute Agent 2
formation_result = run_team_formation_agent(
    students=students,
    project=project,
    max_team_size=5,
    max_iterations=100,
    lambda_value=0.5
)

# Execute Agent 3
evaluation_result = run_explanation_evaluation_agent(
    formation_result=formation_result,
    project=project
)

# Select the first generated team
team = formation_result["teams"][0]
report = evaluation_result["team_reports"][0]
metrics = team["metrics"]

# Identify missing preferred skills
covered_skills = {
    skill.strip().lower()
    for student in team["students"]
    for skill in student["technical_skills"]
}

missing_preferred = [
    skill for skill in project["preferred_skills"]
    if skill.lower() not in covered_skills
]

# Generate console log
logger.info(
    "%s Score: %.2f/100. Essential Skill Coverage: %.2f%%. "
    "Missing Preferred: %s",
    team["team_id"],
    team["overall_score"],
    metrics["essential_skill_coverage"],
    missing_preferred
)

print("\n" + "=" * 70)
print("AGENT 3: WEIGHTED SCORING BREAKDOWN & DIAGNOSTICS")
print("=" * 70)

print("\nTEAM ALLOCATION & EVALUATION METRICS SUMMARY")
print("Target Team ID:", team["team_id"])
print("Assigned Project:", project["project_title"])

print("\nMembers Assigned:")

for student in team["students"]:
    print(f"  {student['student_id']} - {student['name']}")

print("\nSUB-METRIC SCORE BREAKDOWN")
print("-" * 70)

metric_labels = [
    ("technical_skill_coverage", "Technical Skill Coverage", 0.30),
    ("interest_alignment", "Interest Alignment", 0.20),
    ("experience_balance", "Experience Level Balance", 0.15),
    ("role_diversity", "Role Preference Diversity", 0.15),
    ("non_technical_skill_diversity", "Non-Tech Skill Coverage", 0.10),
    ("availability_compatibility", "Availability Compatibility", 0.10)
]

for key, label, weight in metric_labels:
    score = metrics[key]
    print(
        f"{label:<30} {score:>6.2f}% "
        f"| Weight: {weight * 100:.0f}% "
        f"| Contribution: {score * weight:.2f}"
    )

print("\nSKILL-GAP DIAGNOSTICS")
print("Essential Skill Coverage:",
      metrics["essential_skill_coverage"], "%")
print("Preferred Skill Coverage:",
      metrics["preferred_skill_coverage"], "%")
print("Missing Essential Skills:",
      report["missing_skill_analysis"]["missing_essential_skills"])
print("Missing Preferred Skills:", missing_preferred)

print("\n" + "=" * 70)
print(f"OVERALL WEIGHTED TEAM QUALITY SCORE: "
      f"{team['overall_score']:.2f} / 100")
print("=" * 70)

print("\nAGENT 3 EXPLANATIONS")

for explanation in report["explanations"]:
    print("-", explanation)

print("\nAgent 3 execution completed successfully.")