
import csv
import random
from pathlib import Path


OUTPUT_DIR = Path(__file__).resolve().parent

STUDENT_COUNT = 60

FIRST_NAMES = [
    "Alex", "Sarah", "David", "Emma", "John", "Olivia",
    "James", "Sophia", "Daniel", "Mia", "Noah", "Ava",
    "Ethan", "Isabella", "Lucas", "Amelia", "Liam", "Grace",
    "Ryan", "Chloe", "Henry", "Ella", "Leo", "Lily"
]

LAST_NAMES = [
    "Smith", "Brown", "Wilson", "Taylor", "Patel",
    "Shah", "Jones", "Thomas", "Walker", "White",
    "Green", "Hall", "Clark", "Lewis", "Young"
]

TECHNICAL_SKILLS = [
    "Python", "Java", "JavaScript", "SQL", "Machine Learning",
    "HTML", "CSS", "Pandas", "TensorFlow", "Flask",
    "MySQL", "Data Analysis", "C++", "React", "NumPy"
]

NON_TECHNICAL_SKILLS = [
    "Communication", "Leadership", "Teamwork",
    "Problem Solving", "Creativity", "Time Management",
    "Organisation", "Critical Thinking"
]

INTERESTS = [
    "Artificial Intelligence", "Healthcare",
    "Web Development", "Data Science",
    "Cybersecurity", "Finance", "Education",
    "Machine Learning", "Business"
]

PREFERRED_ROLES = [
    "ML Developer", "Frontend Developer",
    "Backend Developer", "Data Analyst",
    "Database Developer", "Team Leader",
    "UI/UX Designer", "Researcher"
]

EXPERIENCE_LEVELS = [
    "Beginner", "Intermediate", "Advanced"
]

DAYS = [
    "Monday", "Tuesday", "Wednesday",
    "Thursday", "Friday", "Saturday", "Sunday"
]


def create_student(student_number, rng):
    """Generate one realistic synthetic student profile."""

    first_name = rng.choice(FIRST_NAMES)
    last_name = rng.choice(LAST_NAMES)

    technical_skills = rng.sample(
        TECHNICAL_SKILLS,
        rng.randint(2, 5)
    )

    non_technical_skills = rng.sample(
        NON_TECHNICAL_SKILLS,
        rng.randint(2, 4)
    )

    interests = rng.sample(
        INTERESTS,
        rng.randint(1, 3)
    )

    availability = {
        day: rng.randint(0, 4)
        for day in DAYS
    }

    return {
        "student_id": f"S{student_number:03d}",
        "name": f"{first_name} {last_name}",
        "technical_skills": ", ".join(technical_skills),
        "experience_level": rng.choice(EXPERIENCE_LEVELS),
        "interests": ", ".join(interests),
        "preferred_role": rng.choice(PREFERRED_ROLES),
        "non_technical_skills": ", ".join(non_technical_skills),
        **availability
    }


def generate_clean_dataset(seed=42, save=True):
    """
    Generate 60 valid student profiles.

    The seed controls reproducibility:
    the same seed produces the same dataset.
    """

    rng = random.Random(seed)

    students = [
        create_student(number, rng)
        for number in range(1, STUDENT_COUNT + 1)
    ]

    if save:
        output_file = OUTPUT_DIR / "synthetic_students.csv"

        fieldnames = list(students[0].keys())

        with output_file.open(
            "w",
            newline="",
            encoding="utf-8"
        ) as file:
            writer = csv.DictWriter(
                file,
                fieldnames=fieldnames
            )
            writer.writeheader()
            writer.writerows(students)

        print(f"Clean dataset created: {output_file}")

    print(f"Dataset seed: {seed}")
    print(f"Total students: {len(students)}")

    return students


def generate_messy_dataset(clean_students):
    """Create a separate dataset containing deliberate data issues."""

    messy_students = [
        student.copy()
        for student in clean_students
    ]

    # Add whitespace and inconsistent capitalisation.
    messy_students[0]["name"] = "  " + messy_students[0]["name"] + "  "
    messy_students[1]["experience_level"] = "beginner"

    # Add missing information.
    messy_students[2]["name"] = ""
    messy_students[3]["technical_skills"] = ""

    # Add an inconsistent skill spelling.
    messy_students[4]["technical_skills"] = "Python, My SQL"

    # Add a duplicate student record.
    duplicate = messy_students[5].copy()
    messy_students.append(duplicate)

    output_file = OUTPUT_DIR / "messy_synthetic_students.csv"

    fieldnames = list(messy_students[0].keys())

    with output_file.open(
        "w",
        newline="",
        encoding="utf-8"
    ) as file:
        writer = csv.DictWriter(
            file,
            fieldnames=fieldnames
        )
        writer.writeheader()
        writer.writerows(messy_students)

    print(f"Messy dataset created: {output_file}")
    print(f"Total records: {len(messy_students)}")


if __name__ == "__main__":
    clean_students = generate_clean_dataset(seed=42)
    generate_messy_dataset(clean_students)

    print("\nSynthetic data generation completed!")
