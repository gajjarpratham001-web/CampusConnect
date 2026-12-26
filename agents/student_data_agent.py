
def validate_student(student):
    errors = []

    if not student.get("student_id"):
        errors.append("Missing student ID")

    if not student.get("name"):
        errors.append("Missing student name")

    if not student.get("technical_skills"):
        errors.append("Missing technical skills")

    technical_skills = student.get("technical_skills")

    if technical_skills and not isinstance(technical_skills, list):
        errors.append("Technical skills must be a list")

    valid_levels = ["Beginner", "Intermediate", "Advanced"]

    if not student.get("experience_level"):
        errors.append("Missing experience level")

    experience = student.get("experience_level")

    if experience and experience not in valid_levels:
        errors.append("Invalid experience level")

    # Weekly availability validation
    availability = student.get("availability")

    if not availability:
        errors.append("Missing availability")

    elif not isinstance(availability, dict):
        errors.append("Availability must be a dictionary")

    else:
        days = [
            "Monday", "Tuesday", "Wednesday",
            "Thursday", "Friday", "Saturday", "Sunday"
        ]

        for day in days:
            if day not in availability:
                errors.append(f"Missing availability for {day}")
                continue

            hours = availability[day]

            if isinstance(hours, bool) or not isinstance(hours, (int, float)):
                errors.append(f"Invalid availability hours for {day}")

            elif hours < 0 or hours > 24:
                errors.append(f"Invalid availability hours for {day}")

    return {
        "student_id": student.get("student_id"),
        "valid": len(errors) == 0,
        "errors": errors
    }


def find_duplicate_student_ids(students):
    student_ids = [
        student.get("student_id")
        for student in students
        if student.get("student_id")
    ]

    seen = set()
    duplicates = set()

    for student_id in student_ids:
        if student_id in seen:
            duplicates.add(student_id)
        else:
            seen.add(student_id)

    return sorted(duplicates)


def standardise_skill(skill):
    skill = skill.strip().lower()

    skill_mapping = {
        "python": "Python",
        "js": "JavaScript",
        "javascript": "JavaScript",
        "mysql": "MySQL",
        "my sql": "MySQL",
        "sql": "SQL",
        "html": "HTML",
        "css": "CSS",
        "machine learning": "Machine Learning",
        "ml": "Machine Learning"
    }

    return skill_mapping.get(skill, skill.title())


def standardise_student_skills(skills):
    standardised_skills = []
    warnings = []

    for skill in skills:

        if not isinstance(skill, str):
            warnings.append(f"Invalid skill value: {skill}")
            continue

        skill = skill.strip()

        if not skill:
            warnings.append("Empty skill value")
            continue

        standardised = standardise_skill(skill)

        if standardised not in standardised_skills:
            standardised_skills.append(standardised)

    return {
        "skills": standardised_skills,
        "warnings": warnings
    }


def standardise_student_profile(student):
    cleaned_student = student.copy()

    all_warnings = []

    # Standardise technical skills
    technical_skills = cleaned_student.get("technical_skills")

    if isinstance(technical_skills, list):
        result = standardise_student_skills(technical_skills)

        cleaned_student["technical_skills"] = result["skills"]

        for warning in result["warnings"]:
            all_warnings.append(
                f"Technical skills: {warning}"
            )

    # Standardise non-technical skills
    non_technical_skills = cleaned_student.get("non_technical_skills")

    if isinstance(non_technical_skills, list):
        result = standardise_student_skills(non_technical_skills)

        cleaned_student["non_technical_skills"] = result["skills"]

        for warning in result["warnings"]:
            all_warnings.append(
                f"Non-technical skills: {warning}"
            )

    cleaned_student["data_quality_warnings"] = all_warnings

    return cleaned_student


def standardise_students(students):
    standardised_students = []

    for student in students:
        cleaned_student = standardise_student_profile(student)
        standardised_students.append(cleaned_student)

    return standardised_students


def process_students(students):
    valid_students = []
    invalid_students = []

    duplicate_ids = find_duplicate_student_ids(students)

    for student in students:
        validation = validate_student(student)
        errors = validation["errors"].copy()

        student_id = student.get("student_id")

        if student_id in duplicate_ids:
            errors.append("Duplicate student ID")

        if errors:
            invalid_students.append({
                "student_id": student_id,
                "errors": errors
            })

        else:
            cleaned_student = standardise_student_profile(student)
            valid_students.append(cleaned_student)

    return {
        "valid_students": valid_students,
        "invalid_students": invalid_students,
        "duplicate_student_ids": duplicate_ids,
        "total_students": len(students)
    }


def generate_data_quality_report(
    students,
    valid_students,
    invalid_students
):
    duplicate_ids = find_duplicate_student_ids(students)

    missing_names = sum(
        1 for student in students
        if not student.get("name")
    )

    missing_technical_skills = sum(
        1 for student in students
        if not student.get("technical_skills")
    )

    valid_levels = ["Beginner", "Intermediate", "Advanced"]

    invalid_experience_levels = sum(
        1 for student in students
        if student.get("experience_level") not in valid_levels
    )

    total_skill_warnings = sum(
        len(student.get("data_quality_warnings", []))
        for student in valid_students
    )

    return {
        "total_students": len(students),
        "valid_students": len(valid_students),
        "invalid_students": len(invalid_students),
        "duplicate_student_ids": len(duplicate_ids),
        "missing_names": missing_names,
        "missing_technical_skills": missing_technical_skills,
        "invalid_experience_levels": invalid_experience_levels,
        "total_skill_warnings": total_skill_warnings
    }


def run_student_data_agent(students):
    # Step 1: Process and validate student records
    processed = process_students(students)

    # Step 2: Generate the data quality report
    report = generate_data_quality_report(
        students,
        processed["valid_students"],
        processed["invalid_students"]
    )

    # Step 3: Determine whether processing can continue
    success = len(processed["valid_students"]) > 0

    # Step 4: Return the complete Agent 1 response
    return {
        "success": success,
        "status": (
            "completed_with_warnings"
            if processed["invalid_students"]
            else "completed"
        ),
        "valid_students": processed["valid_students"],
        "invalid_students": processed["invalid_students"],
        "duplicate_student_ids": processed["duplicate_student_ids"],
        "data_quality_report": report
    }
