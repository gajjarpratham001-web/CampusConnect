
import statistics
import math


# ============================================================
# 1. STUDENT-LEVEL METRICS
# ============================================================

def calculate_technical_skill_coverage(student, project):
    """
    Calculate how many project-required technical skills
    are covered by a student's technical skills.
    """
    student_skills = {
        skill.strip().lower()
        for skill in student.get("technical_skills", [])
    }

    essential_skills = {
        skill.strip().lower()
        for skill in project.get("essential_skills", [])
    }

    preferred_skills = {
        skill.strip().lower()
        for skill in project.get("preferred_skills", [])
    }

    required_skills = essential_skills | preferred_skills

    if not required_skills:
        return 0

    matched_skills = student_skills & required_skills
    coverage = (len(matched_skills) / len(required_skills)) * 100

    return round(coverage, 2)


def calculate_interest_alignment(student, project):
    """
    Calculate how closely a student's interests
    match the lecturer's project topics.
    """
    student_interests = {
        interest.strip().lower()
        for interest in student.get("interests", [])
    }

    project_topics = {
        topic.strip().lower()
        for topic in project.get("project_topics", [])
    }

    if not project_topics:
        return 0

    matching_interests = student_interests & project_topics
    alignment = (len(matching_interests) / len(project_topics)) * 100

    return round(alignment, 2)


def calculate_student_project_compatibility(student, project):
    """
    Calculate a student's compatibility with a project
    using technical skills and interests.
    """
    technical_score = calculate_technical_skill_coverage(
        student, project
    )

    interest_score = calculate_interest_alignment(
        student, project
    )

    return {
        "student_id": student.get("student_id"),
        "technical_skill_coverage": technical_score,
        "interest_alignment": interest_score
    }


# ============================================================
# 2. TEAM-LEVEL METRICS
# ============================================================

def calculate_team_skill_coverage(team, project):
    """
    Calculate the percentage of project-required
    technical skills covered by the entire team.
    """
    team_skills = set()

    for student in team:
        for skill in student.get("technical_skills", []):
            team_skills.add(skill.strip().lower())

    essential_skills = {
        skill.strip().lower()
        for skill in project.get("essential_skills", [])
    }

    preferred_skills = {
        skill.strip().lower()
        for skill in project.get("preferred_skills", [])
    }

    required_skills = essential_skills | preferred_skills

    if not required_skills:
        return 0

    matched_skills = team_skills & required_skills
    coverage = (len(matched_skills) / len(required_skills)) * 100

    return round(coverage, 2)


def calculate_essential_skill_coverage(team, project):
    """
    Calculate the percentage of essential project skills
    covered by the entire team.
    """
    team_skills = set()

    for student in team:
        for skill in student.get("technical_skills", []):
            team_skills.add(skill.strip().lower())

    essential_skills = {
        skill.strip().lower()
        for skill in project.get("essential_skills", [])
    }

    if not essential_skills:
        return 100.0

    matched_skills = team_skills & essential_skills
    coverage = (len(matched_skills) / len(essential_skills)) * 100

    return round(coverage, 2)


def calculate_preferred_skill_coverage(team, project):
    """
    Calculate the percentage of preferred project skills
    covered by the entire team.
    """
    team_skills = set()

    for student in team:
        for skill in student.get("technical_skills", []):
            team_skills.add(skill.strip().lower())

    preferred_skills = {
        skill.strip().lower()
        for skill in project.get("preferred_skills", [])
    }

    if not preferred_skills:
        return 100.0

    matched_skills = team_skills & preferred_skills
    coverage = (len(matched_skills) / len(preferred_skills)) * 100

    return round(coverage, 2)


def calculate_team_interest_alignment(team, project):
    """
    Calculate how well the team's combined interests
    match the lecturer's project topics.
    """
    team_interests = set()

    for student in team:
        for interest in student.get("interests", []):
            team_interests.add(interest.strip().lower())

    project_topics = {
        topic.strip().lower()
        for topic in project.get("project_topics", [])
    }

    if not project_topics:
        return 0

    matching_topics = team_interests & project_topics
    alignment = (len(matching_topics) / len(project_topics)) * 100

    return round(alignment, 2)


def calculate_role_diversity(team):
    """
    Calculate the percentage of distinct preferred
    roles represented in the team.
    """
    team_roles = set()

    for student in team:
        role = student.get("preferred_role")

        if role and role.strip():
            team_roles.add(role.strip().lower())

    if not team:
        return 0

    diversity = (len(team_roles) / len(team)) * 100

    return round(diversity, 2)


def calculate_experience_balance(team):
    """
    Measure the representation of the three recognised
    experience levels in the team.
    """
    valid_levels = {
        "beginner",
        "intermediate",
        "advanced"
    }

    team_levels = set()

    for student in team:
        level = student.get("experience_level")

        if level:
            normalised_level = level.strip().lower()

            if normalised_level in valid_levels:
                team_levels.add(normalised_level)

    if not team:
        return 0

    balance = (len(team_levels) / len(valid_levels)) * 100

    return round(balance, 2)


def calculate_availability_compatibility(team, project):
    """
    Compare aggregate weekly available hours with
    the project's estimated weekly hour requirement.

    This measures weekly capacity, not overlapping
    availability at the same time.
    """
    total_available_hours = 0

    for student in team:
        availability = student.get("availability", {})

        if not isinstance(availability, dict):
            continue

        student_hours = 0

        for hours in availability.values():
            if (
                isinstance(hours, (int, float))
                and not isinstance(hours, bool)
                and math.isfinite(hours)
                and 0 <= hours <= 24
            ):
                student_hours += hours

        total_available_hours += student_hours

    required_hours = project.get("required_weekly_hours", 0)

    if (
        isinstance(required_hours, bool)
        or not isinstance(required_hours, (int, float))
        or not math.isfinite(required_hours)
        or required_hours <= 0
    ):
        return 0

    compatibility = (
        total_available_hours / required_hours
    ) * 100

    return round(min(compatibility, 100), 2)


def calculate_non_technical_skill_diversity(team, project):
    """
    Measure the coverage of required non-technical skills
    represented across the team.
    """
    team_skills = set()

    for student in team:
        skills = student.get("non_technical_skills", [])

        for skill in skills:
            if skill and skill.strip():
                team_skills.add(skill.strip().lower())

    required_categories = {
        skill.strip().lower()
        for skill in project.get("required_non_technical_skills", [])
        if skill and skill.strip()
    }

    if not required_categories:
        return 0

    matching_skills = team_skills & required_categories
    diversity = (
        len(matching_skills) / len(required_categories)
    ) * 100

    return round(diversity, 2)


def calculate_team_metrics(team, project):
    """
    Calculate all main team quality metrics
    and additional skill coverage measurements.
    """
    metrics = {
        "technical_skill_coverage":
            calculate_team_skill_coverage(team, project),

        "essential_skill_coverage":
            calculate_essential_skill_coverage(team, project),

        "preferred_skill_coverage":
            calculate_preferred_skill_coverage(team, project),

        "interest_alignment":
            calculate_team_interest_alignment(team, project),

        "role_diversity":
            calculate_role_diversity(team),

        "experience_balance":
            calculate_experience_balance(team),

        "availability_compatibility":
            calculate_availability_compatibility(team, project),

        "non_technical_skill_diversity":
            calculate_non_technical_skill_diversity(team, project)
    }

    return metrics


def calculate_team_score(metrics):
    """
    Calculate the weighted overall team quality score.
    """
    weights = {
        "technical_skill_coverage": 0.30,
        "interest_alignment": 0.20,
        "role_diversity": 0.15,
        "experience_balance": 0.15,
        "availability_compatibility": 0.10,
        "non_technical_skill_diversity": 0.10
    }

    total_score = 0

    for metric, weight in weights.items():
        score = metrics.get(metric, 0)
        total_score += score * weight

    return round(total_score, 2)


# ============================================================
# 3. TEAM VALIDATION
# ============================================================

def validate_teams(teams, required_team_size):
    """
    Validate team sizes and check for duplicate
    or missing student IDs.
    """
    errors = []
    assigned_student_ids = set()

    for team_number, team in enumerate(teams, start=1):

        if len(team) != required_team_size:
            errors.append(
                f"Team {team_number} has {len(team)} students. "
                f"Expected {required_team_size}."
            )

        for student in team:
            student_id = student.get("student_id")

            if not student_id:
                errors.append(
                    f"Team {team_number} contains a student "
                    "without a student ID."
                )
                continue

            if student_id in assigned_student_ids:
                errors.append(
                    f"Student {student_id} is assigned more than once."
                )
            else:
                assigned_student_ids.add(student_id)

    return {
        "valid": len(errors) == 0,
        "errors": errors
    }


# ============================================================
# 4. GREEDY INITIAL TEAM FORMATION
# ============================================================

def calculate_student_priority(student, project):
    """
    Calculate initial individual priority using
    technical skills and project interests.
    """
    compatibility = calculate_student_project_compatibility(
        student, project
    )

    priority = (
        compatibility["technical_skill_coverage"] * 0.60
        +
        compatibility["interest_alignment"] * 0.40
    )

    return priority


def create_initial_teams(students, project, max_team_size):
    """
    Create initial student teams using a greedy approach.

    Students are prioritised by individual compatibility.
    Each team is filled by selecting the remaining student
    who provides the greatest improvement to its score.
    """
    if not isinstance(students, list):
        raise ValueError("Students must be provided as a list.")

    if not students:
        return []

    if (
        isinstance(max_team_size, bool)
        or not isinstance(max_team_size, int)
        or max_team_size <= 0
    ):
        raise ValueError(
            "Maximum team size must be a positive integer."
        )

    total_students = len(students)

    # Calculate the number of teams required
    number_of_teams = (
        total_students + max_team_size - 1
    ) // max_team_size

    # Calculate balanced target team sizes
    base_size, extra_students = divmod(
        total_students, number_of_teams
    )

    target_sizes = [
        base_size + (1 if i < extra_students else 0)
        for i in range(number_of_teams)
    ]

    remaining_students = students.copy()

    # Sort students by project compatibility
    remaining_students.sort(
        key=lambda student: calculate_student_priority(
            student, project
        ),
        reverse=True
    )

    teams = [[] for _ in range(number_of_teams)]

    # Assign students using the greedy approach
    for team_index, target_size in enumerate(target_sizes):

        while len(teams[team_index]) < target_size:

            current_metrics = calculate_team_metrics(
                teams[team_index], project
            )

            current_score = calculate_team_score(
                current_metrics
            )

            best_student = None
            best_improvement = float("-inf")

            # Evaluate every remaining student
            for student in remaining_students:

                candidate_team = (
                    teams[team_index] + [student]
                )

                candidate_metrics = calculate_team_metrics(
                    candidate_team, project
                )

                candidate_score = calculate_team_score(
                    candidate_metrics
                )

                improvement = candidate_score - current_score

                if improvement > best_improvement:
                    best_improvement = improvement
                    best_student = student

            if best_student is None:
                break

            teams[team_index].append(best_student)
            remaining_students.remove(best_student)

    return teams


# ============================================================
# 5. OBJECTIVE FUNCTION
# ============================================================

def calculate_objective_score(
    teams,
    project,
    lambda_value=0.5
):
    """
    Calculate overall team quality while penalising
    differences between team scores.

    Objective = Mean team score - lambda * population SD
    """
    if not teams:
        return 0

    team_scores = []

    for team in teams:
        metrics = calculate_team_metrics(team, project)
        score = calculate_team_score(metrics)
        team_scores.append(score)

    mean_score = statistics.mean(team_scores)
    std_score = statistics.pstdev(team_scores)

    objective_score = (
        mean_score - lambda_value * std_score
    )

    return round(objective_score, 2)


# ============================================================
# 6. HILL CLIMBING SUPPORT FUNCTIONS
# ============================================================

def create_candidate_teams(teams):
    """
    Create a separate copy of the team lists.
    """
    return [
        team.copy()
        for team in teams
    ]


def generate_student_swaps(teams):
    """
    Generate every possible swap between students
    belonging to different teams.
    """
    possible_swaps = []

    for i in range(len(teams)):

        for j in range(i + 1, len(teams)):

            for student_a in teams[i]:

                for student_b in teams[j]:

                    possible_swaps.append({
                        "team_a_index": i,
                        "team_b_index": j,
                        "student_a": student_a,
                        "student_b": student_b
                    })

    return possible_swaps


def apply_student_swap(teams, swap):
    """
    Exchange two students between different teams
    without modifying the original team lists.
    """
    candidate_teams = create_candidate_teams(teams)

    team_a_index = swap["team_a_index"]
    team_b_index = swap["team_b_index"]

    student_a = swap["student_a"]
    student_b = swap["student_b"]

    student_a_index = candidate_teams[team_a_index].index(
        student_a
    )

    student_b_index = candidate_teams[team_b_index].index(
        student_b
    )

    candidate_teams[team_a_index][student_a_index] = student_b
    candidate_teams[team_b_index][student_b_index] = student_a

    return candidate_teams


# ============================================================
# 7. OPTIMISED BEST-IMPROVEMENT HILL CLIMBING
# ============================================================

def optimise_teams(
    teams,
    project,
    max_iterations=100,
    lambda_value=0.5
):
    """
    Improve team quality using Best-Improvement Hill Climbing.

    Performance improvement:
    Only the two teams involved in each proposed swap
    have their metrics recalculated.

    All other team scores are reused.

    The algorithm still evaluates every possible swap
    and accepts the best improving candidate.
    """

    # Validate configuration
    if not isinstance(teams, list):
        raise ValueError("Teams must be provided as a list.")

    if not isinstance(project, dict):
        raise ValueError("Project must be provided as a dictionary.")

    if (
        isinstance(max_iterations, bool)
        or not isinstance(max_iterations, int)
        or max_iterations < 0
    ):
        raise ValueError(
            "max_iterations must be a non-negative integer."
        )

    if (
        isinstance(lambda_value, bool)
        or not isinstance(lambda_value, (int, float))
        or not math.isfinite(lambda_value)
        or lambda_value < 0
    ):
        raise ValueError(
            "lambda_value must be a finite, non-negative number."
        )

    # Create a safe copy of the starting teams
    current_teams = create_candidate_teams(teams)

    # Calculate each team's score once
    current_team_scores = [
        calculate_team_score(
            calculate_team_metrics(team, project)
        )
        for team in current_teams
    ]

    # Calculate objective from already calculated team scores
    def objective_from_scores(scores):

        if not scores:
            return 0

        mean_score = statistics.mean(scores)
        std_score = statistics.pstdev(scores)

        objective_score = (
            mean_score - lambda_value * std_score
        )

        return round(objective_score, 2)

    # Calculate initial objective
    current_score = objective_from_scores(
        current_team_scores
    )

    initial_score = current_score

    iterations = 0
    improved = False

    # Start Hill Climbing
    while iterations < max_iterations:

        # Generate all possible swaps
        possible_swaps = generate_student_swaps(
            current_teams
        )

        best_swap = None
        best_score = current_score
        best_team_scores = None

        # Evaluate every possible swap
        for swap in possible_swaps:

            team_a_index = swap["team_a_index"]
            team_b_index = swap["team_b_index"]

            # Copy only the two affected teams
            team_a = current_teams[team_a_index].copy()
            team_b = current_teams[team_b_index].copy()

            student_a = swap["student_a"]
            student_b = swap["student_b"]

            # Find the positions of the two students
            student_a_index = team_a.index(student_a)
            student_b_index = team_b.index(student_b)

            # Perform the proposed exchange
            team_a[student_a_index] = student_b
            team_b[student_b_index] = student_a

            # Reuse scores of unaffected teams
            candidate_team_scores = current_team_scores.copy()

            # Recalculate only the affected teams
            candidate_team_scores[team_a_index] = (
                calculate_team_score(
                    calculate_team_metrics(team_a, project)
                )
            )

            candidate_team_scores[team_b_index] = (
                calculate_team_score(
                    calculate_team_metrics(team_b, project)
                )
            )

            # Calculate candidate objective
            candidate_score = objective_from_scores(
                candidate_team_scores
            )

            # Keep the best improving candidate
            if candidate_score > best_score:

                best_score = candidate_score
                best_swap = swap
                best_team_scores = candidate_team_scores

        # Stop if no improving swap exists
        if best_swap is None:
            break

        # Apply the best accepted swap
        current_teams = apply_student_swap(
            current_teams,
            best_swap
        )

        # Update cached team scores
        current_team_scores = best_team_scores

        current_score = best_score

        improved = True
        iterations += 1

    return {
        "teams": current_teams,
        "initial_objective_score": initial_score,
        "final_objective_score": current_score,
        "iterations": iterations,
        "improved": improved
    }


# ============================================================
# 8. MAIN TEAM FORMATION AGENT
# ============================================================

def run_team_formation_agent(
    students,
    project,
    max_team_size,
    max_iterations=100,
    lambda_value=0.5
):
    """
    Main function that runs the complete team formation process.

    Steps:
    1. Validate input data.
    2. Create initial teams using Greedy.
    3. Optimise teams using Hill Climbing.
    4. Calculate final team metrics and scores.
    5. Generate warnings and return results.
    """

    # --------------------------------------------------------
    # 1. Validate inputs
    # --------------------------------------------------------

    if not isinstance(students, list):
        raise ValueError("Students must be provided as a list.")

    if len(students) == 0:
        raise ValueError("At least one student is required.")

    if not isinstance(project, dict):
        raise ValueError("Project must be provided as a dictionary.")

    if (
        not isinstance(max_team_size, int)
        or isinstance(max_team_size, bool)
        or max_team_size <= 0
    ):
        raise ValueError(
            "Maximum team size must be a positive integer."
        )

    if (
        not isinstance(max_iterations, int)
        or isinstance(max_iterations, bool)
        or max_iterations < 0
    ):
        raise ValueError(
            "Maximum iterations must be a non-negative integer."
        )

    if (
        not isinstance(lambda_value, (int, float))
        or isinstance(lambda_value, bool)
        or not math.isfinite(lambda_value)
        or lambda_value < 0
    ):
        raise ValueError(
            "Lambda value must be a finite, non-negative number."
        )

    # Validate individual student records
    for student in students:

        if not isinstance(student, dict):
            raise ValueError(
                "Every student must be a dictionary."
            )

        if not student.get("student_id"):
            raise ValueError(
                "Every student must have a student_id."
            )

    student_ids = [
        student["student_id"]
        for student in students
    ]

    if len(student_ids) != len(set(student_ids)):
        raise ValueError(
            "Duplicate student IDs are not allowed."
        )

    # --------------------------------------------------------
    # 2. Create initial teams using Greedy
    # --------------------------------------------------------

    initial_teams = create_initial_teams(
        students=students,
        project=project,
        max_team_size=max_team_size
    )

    if not initial_teams:
        raise ValueError(
            "Greedy algorithm could not create teams."
        )

    # --------------------------------------------------------
    # 3. Optimise teams using Hill Climbing
    # --------------------------------------------------------

    optimisation_result = optimise_teams(
        teams=initial_teams,
        project=project,
        max_iterations=max_iterations,
        lambda_value=lambda_value
    )

    final_teams = optimisation_result["teams"]

    # --------------------------------------------------------
    # 4. Validate final team assignments
    # --------------------------------------------------------

    assigned_ids = [
        student["student_id"]
        for team in final_teams
        for student in team
    ]

    if len(assigned_ids) != len(student_ids):
        raise ValueError(
            "Team formation failed: some students were not assigned."
        )

    if len(set(assigned_ids)) != len(assigned_ids):
        raise ValueError(
            "Team formation failed: a student was assigned more than once."
        )

    if set(assigned_ids) != set(student_ids):
        raise ValueError(
            "Team formation failed: team assignments do not match input students."
        )

    for team in final_teams:

        if len(team) > max_team_size:
            raise ValueError(
                "Team formation failed: a team exceeds the maximum team size."
            )

    # --------------------------------------------------------
    # 5. Calculate final team metrics and scores
    # --------------------------------------------------------

    team_results = []
    warnings = []

    essential_skills = [
        skill.strip()
        for skill in project.get("essential_skills", [])
        if isinstance(skill, str) and skill.strip()
    ]

    for index, team in enumerate(final_teams, start=1):

        metrics = calculate_team_metrics(team, project)

        team_score = calculate_team_score(metrics)

        covered_essential = {
            skill.strip().lower()
            for student in team
            for skill in student.get("technical_skills", [])
            if isinstance(skill, str) and skill.strip()
        }

        missing_essential = [
            skill
            for skill in essential_skills
            if skill.lower() not in covered_essential
        ]

        team_warnings = []

        if missing_essential:

            warning = (
                f"Team {index} is missing essential skills: "
                f"{', '.join(missing_essential)}"
            )

            team_warnings.append(warning)
            warnings.append(warning)

        team_results.append({
            "team_id": f"TEAM_{index:03}",
            "team_size": len(team),
            "student_ids": [
                student["student_id"]
                for student in team
            ],
            "students": team,
            "overall_score": team_score,
            "metrics": metrics,
            "skill_coverage": {
                "essential": metrics["essential_skill_coverage"],
                "preferred": metrics["preferred_skill_coverage"],
                "overall": metrics["technical_skill_coverage"]
            },
            "missing_essential_skills": missing_essential,
            "warnings": team_warnings
        })

    # --------------------------------------------------------
    # 6. Prepare optimisation information
    # --------------------------------------------------------

    optimisation_summary = {
        "method": "Greedy + Best-Improvement Hill Climbing",

        "initial_objective_score": (
            optimisation_result["initial_objective_score"]
        ),

        "final_objective_score": (
            optimisation_result["final_objective_score"]
        ),

        "iterations": optimisation_result["iterations"],

        "improved": optimisation_result["improved"],

        "lambda_value": lambda_value,

        "maximum_iterations": max_iterations
    }

    # --------------------------------------------------------
    # 7. Return complete results
    # --------------------------------------------------------

    return {
        "success": True,

        "status": (
            "completed_with_warnings"
            if warnings
            else "completed"
        ),

        "method": "Greedy + Best-Improvement Hill Climbing",

        "total_students": len(students),

        "total_teams": len(final_teams),

        "maximum_team_size": max_team_size,

        "metric_notes": {
            "experience_balance": (
                "Measures representation of experience levels, "
                "not equal distribution."
            ),

            "availability_compatibility": (
                "Measures aggregate weekly available hours, "
                "not overlapping time slots."
            )
        },

        "teams": team_results,

        "optimisation": optimisation_summary,

        "warnings": warnings
    }
