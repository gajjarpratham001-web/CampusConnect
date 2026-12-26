import json
from agents.student_data_agent import run_student_data_agent

students = [
    {
        "student_id": f"S{i:03d}",
        "name": name,
        "technical_skills": skills,
        "experience_level": "Intermediate",
        "availability": {
            "Monday": 4,
            "Tuesday": 3,
            "Wednesday": 4,
            "Thursday": 2,
            "Friday": 3,
            "Saturday": 2,
            "Sunday": 0
        }
    }
    for i, (name, skills) in enumerate([
        ("Alex Mercer", ["Python", "ML", "SQL"]),
        ("Sarah Chen", ["python", "ML", "HTML"]),
        ("James Wilson", ["SQL", "Java", "ML"]),
        ("Emily Davis", ["Python", "SQL", "Git"]),
        ("Daniel Kim", ["python", "ml", "sql"])
    ], start=1)
]

result = run_student_data_agent(students)

print("\n=== AGENT 1: STUDENT PROFILE VALIDATION ===\n")
print(json.dumps(result, indent=4))