from agents.student_data_agent import (
    validate_student,
    find_duplicate_student_ids,
    standardise_skill,
    standardise_student_skills,
    standardise_student_profile,
    standardise_students,
    process_students,
    generate_data_quality_report,
    run_student_data_agent
)


VALID_AVAILABILITY = {
    "Monday": 2,
    "Tuesday": 3,
    "Wednesday": 0,
    "Thursday": 2,
    "Friday": 3,
    "Saturday": 0,
    "Sunday": 0
}


def test_valid_student():
    student = {
        "student_id": "S001",
        "name": "Alex",
        "technical_skills": ["Python", "SQL"],
        "experience_level": "Intermediate",
        "availability": VALID_AVAILABILITY
    }

    result = validate_student(student)

    assert result["valid"] is True
    assert result["errors"] == []


def test_missing_technical_skills():
    student = {
        "student_id": "S002",
        "name": "Sarah",
        "technical_skills": [],
        "experience_level": "Beginner",
        "availability": VALID_AVAILABILITY
    }

    result = validate_student(student)

    assert result["valid"] is False
    assert "Missing technical skills" in result["errors"]


def test_duplicate_student_ids():
    students = [
        {"student_id": "S001"},
        {"student_id": "S002"},
        {"student_id": "S001"},
    ]

    result = find_duplicate_student_ids(students)

    assert result == ["S001"]


def test_invalid_experience_level():
    student = {
        "student_id": "S004",
        "name": "David",
        "technical_skills": ["Python"],
        "experience_level": "Expert123",
        "availability": VALID_AVAILABILITY
    }

    result = validate_student(student)

    assert result["valid"] is False
    assert "Invalid experience level" in result["errors"]


def test_invalid_technical_skills_format():
    student = {
        "student_id": "S005",
        "name": "Michael",
        "technical_skills": "Python, SQL",
        "experience_level": "Intermediate",
        "availability": VALID_AVAILABILITY
    }

    result = validate_student(student)

    assert result["valid"] is False
    assert "Technical skills must be a list" in result["errors"]


def test_missing_availability():
    student = {
        "student_id": "S006",
        "name": "Emma",
        "technical_skills": ["Python"],
        "experience_level": "Beginner"
    }

    result = validate_student(student)

    assert result["valid"] is False
    assert "Missing availability" in result["errors"]


def test_invalid_availability_hours():
    availability = VALID_AVAILABILITY.copy()
    availability["Monday"] = 25

    student = {
        "student_id": "S007",
        "name": "John",
        "technical_skills": ["Python"],
        "experience_level": "Beginner",
        "availability": availability
    }

    result = validate_student(student)

    assert result["valid"] is False
    assert "Invalid availability hours for Monday" in result["errors"]


def test_missing_availability_day():
    availability = VALID_AVAILABILITY.copy()
    del availability["Monday"]

    student = {
        "student_id": "S008",
        "name": "Emma",
        "technical_skills": ["Python"],
        "experience_level": "Beginner",
        "availability": availability
    }

    result = validate_student(student)

    assert result["valid"] is False
    assert "Missing availability for Monday" in result["errors"]


def test_standardise_python():
    assert standardise_skill("python") == "Python"
    assert standardise_skill("PYTHON") == "Python"


def test_standardise_javascript():
    assert standardise_skill("JS") == "JavaScript"
    assert standardise_skill("javascript") == "JavaScript"


def test_standardise_mysql():
    assert standardise_skill("mysql") == "MySQL"
    assert standardise_skill("My SQL") == "MySQL"


def test_standardise_skill_with_spaces():
    assert standardise_skill("  PYTHON  ") == "Python"


def test_standardise_student_skills():
    skills = ["python", "PYTHON", "JS", "javascript", "mysql"]

    result = standardise_student_skills(skills)

    assert result == {
        "skills": ["Python", "JavaScript", "MySQL"],
        "warnings": []
    }


def test_standardise_empty_skill_list():
    result = standardise_student_skills([])

    assert result == {
        "skills": [],
        "warnings": []
    }


def test_standardise_invalid_skill_values():
    skills = ["Python", "SQL", None, 123, "JavaScript", ""]

    result = standardise_student_skills(skills)

    assert result["skills"] == [
        "Python",
        "SQL",
        "JavaScript"
    ]

    assert result["warnings"] == [
        "Invalid skill value: None",
        "Invalid skill value: 123",
        "Empty skill value"
    ]


def test_standardise_student_profile():
    student = {
        "student_id": "S001",
        "name": "Alex",
        "technical_skills": ["python", "PYTHON", "JS"]
    }

    result = standardise_student_profile(student)

    assert result["technical_skills"] == ["Python", "JavaScript"]
    assert result["student_id"] == "S001"
    assert result["data_quality_warnings"] == []


def test_standardise_profile_does_not_change_original():
    student = {
        "student_id": "S002",
        "name": "Sarah",
        "technical_skills": ["python", "PYTHON"]
    }

    result = standardise_student_profile(student)

    assert student["technical_skills"] == ["python", "PYTHON"]
    assert result["technical_skills"] == ["Python"]


def test_standardise_non_technical_skills():
    student = {
        "student_id": "S009",
        "name": "Alex",
        "technical_skills": ["python"],
        "non_technical_skills": [
            "teamwork",
            "TEAMWORK",
            "communication",
            "leadership"
        ]
    }

    result = standardise_student_profile(student)

    assert result["non_technical_skills"] == [
        "Teamwork",
        "Communication",
        "Leadership"
    ]


def test_standardise_both_skill_categories():
    student = {
        "student_id": "S010",
        "name": "Sarah",
        "technical_skills": ["python", "PYTHON"],
        "non_technical_skills": ["teamwork", "TEAMWORK"]
    }

    result = standardise_student_profile(student)

    assert result["technical_skills"] == ["Python"]
    assert result["non_technical_skills"] == ["Teamwork"]


def test_profile_records_skill_warnings():
    student = {
        "student_id": "S011",
        "name": "David",
        "technical_skills": ["Python", None, 123, ""],
        "non_technical_skills": ["Teamwork", None]
    }

    result = standardise_student_profile(student)

    assert result["technical_skills"] == ["Python"]
    assert result["non_technical_skills"] == ["Teamwork"]

    assert result["data_quality_warnings"] == [
        "Technical skills: Invalid skill value: None",
        "Technical skills: Invalid skill value: 123",
        "Technical skills: Empty skill value",
        "Non-technical skills: Invalid skill value: None"
    ]


def test_standardise_multiple_students():
    students = [
        {
            "student_id": "S001",
            "name": "Alex",
            "technical_skills": ["python", "PYTHON"],
            "non_technical_skills": ["teamwork"]
        },
        {
            "student_id": "S002",
            "name": "Sarah",
            "technical_skills": ["JS", "javascript"],
            "non_technical_skills": ["communication"]
        },
        {
            "student_id": "S003",
            "name": "David",
            "technical_skills": ["mysql"],
            "non_technical_skills": ["leadership"]
        }
    ]

    result = standardise_students(students)

    assert len(result) == 3
    assert result[0]["technical_skills"] == ["Python"]
    assert result[1]["technical_skills"] == ["JavaScript"]
    assert result[2]["technical_skills"] == ["MySQL"]


def test_standardise_empty_student_list():
    result = standardise_students([])

    assert result == []


def test_process_students():
    students = [
        {
            "student_id": "S001",
            "name": "Alex",
            "technical_skills": ["python", "PYTHON"],
            "experience_level": "Intermediate",
            "availability": VALID_AVAILABILITY,
            "non_technical_skills": ["teamwork"]
        },
        {
            "student_id": "S002",
            "name": "Sarah",
            "technical_skills": [],
            "experience_level": "Beginner",
            "availability": VALID_AVAILABILITY
        }
    ]

    result = process_students(students)

    assert result["total_students"] == 2
    assert len(result["valid_students"]) == 1
    assert len(result["invalid_students"]) == 1

    assert result["valid_students"][0]["technical_skills"] == ["Python"]

    assert "Missing technical skills" in (
        result["invalid_students"][0]["errors"]
    )


def test_process_students_with_duplicate_ids():
    students = [
        {
            "student_id": "S001",
            "name": "Alex",
            "technical_skills": ["Python"],
            "experience_level": "Intermediate",
            "availability": VALID_AVAILABILITY
        },
        {
            "student_id": "S001",
            "name": "Sarah",
            "technical_skills": ["JavaScript"],
            "experience_level": "Beginner",
            "availability": VALID_AVAILABILITY
        }
    ]

    result = process_students(students)

    assert result["duplicate_student_ids"] == ["S001"]
    assert len(result["valid_students"]) == 0
    assert len(result["invalid_students"]) == 2


def test_process_empty_student_list():
    result = process_students([])

    assert result["total_students"] == 0
    assert result["valid_students"] == []
    assert result["invalid_students"] == []


def test_process_students_preserves_warnings():
    student = {
        "student_id": "S020",
        "name": "Alex",
        "technical_skills": ["Python", None, 123],
        "experience_level": "Intermediate",
        "availability": VALID_AVAILABILITY
    }

    result = process_students([student])

    cleaned_student = result["valid_students"][0]

    assert cleaned_student["technical_skills"] == ["Python"]

    assert cleaned_student["data_quality_warnings"] == [
        "Technical skills: Invalid skill value: None",
        "Technical skills: Invalid skill value: 123"
    ]


def test_generate_data_quality_report():
    students = [
        {
            "student_id": "S001",
            "name": "Alex",
            "technical_skills": ["Python"],
            "experience_level": "Intermediate"
        },
        {
            "student_id": "S002",
            "name": None,
            "technical_skills": [],
            "experience_level": "Expert"
        }
    ]

    valid_students = [students[0]]
    invalid_students = [students[1]]

    result = generate_data_quality_report(
        students,
        valid_students,
        invalid_students
    )

    assert result["total_students"] == 2
    assert result["valid_students"] == 1
    assert result["invalid_students"] == 1
    assert result["duplicate_student_ids"] == 0
    assert result["missing_names"] == 1
    assert result["missing_technical_skills"] == 1
    assert result["invalid_experience_levels"] == 1
    assert result["total_skill_warnings"] == 0


def test_run_student_data_agent():
    students = [
        {
            "student_id": "S001",
            "name": "Alex",
            "technical_skills": ["python", "SQL"],
            "experience_level": "Intermediate",
            "availability": VALID_AVAILABILITY,
            "non_technical_skills": ["teamwork"]
        },
        {
            "student_id": "S002",
            "name": "Sarah",
            "technical_skills": [],
            "experience_level": "Beginner",
            "availability": VALID_AVAILABILITY
        }
    ]

    result = run_student_data_agent(students)

    assert result["success"] is True

    assert result["status"] == "completed_with_warnings"

    assert len(result["valid_students"]) == 1

    assert len(result["invalid_students"]) == 1

    assert result["valid_students"][0]["technical_skills"] == [
        "Python",
        "SQL"
    ]

    assert result["data_quality_report"]["total_students"] == 2

    assert result["data_quality_report"]["valid_students"] == 1

    assert result["data_quality_report"]["invalid_students"] == 1
