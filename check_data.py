
import pandas as pd
import json

from agents.student_data_agent import (
    standardise_student_skills,
    generate_data_quality_report
)


# 1. Read the messy student dataset
df = pd.read_csv("data/messy_students.csv")


# 2. Display the original dataset
print("\nSTUDENT DATA:")
print(df)


# 3. Display column names
print("\nCOLUMN NAMES:")
print(df.columns.tolist())


# 4. Display dataset information
print("\nDATASET INFORMATION:")
df.info()


# 5. Display dataset shape
print("\nDATASET SHAPE:")
print(df.shape)


# 6. Check missing values
print("\nMISSING VALUES:")
print(df.isnull().sum())


# 7. Check duplicate student IDs
print("\nDUPLICATE STUDENT IDs:")
print(df["student_id"].duplicated().sum())


# 8. Display records with duplicate IDs
print("\nDUPLICATE STUDENT RECORDS:")
print(df[df["student_id"].duplicated(keep=False)])


# 9. Check exact duplicate rows
print("\nEXACT DUPLICATE ROWS:")
print(df.duplicated().sum())


# 10. Display exact duplicate rows
print("\nDUPLICATE ROW DETAILS:")
print(df[df.duplicated(keep=False)])


# 11. Check unique experience levels
print("\nUNIQUE EXPERIENCE LEVELS:")
print(df["experience_level"].unique())


# 12. Inspect student names
print("\nSTUDENT NAME FORMATTING:")
print(df["name"].tolist())


# 13. Inspect technical skills
print("\nTECHNICAL SKILLS FORMATTING:")
print(df["technical_skills"].tolist())


# 14. Convert technical skills into lists safely
df["technical_skills"] = df["technical_skills"].apply(
    lambda skills: [
        skill.strip()
        for skill in skills.split(",")
        if skill.strip()
    ] if isinstance(skills, str) else []
)

print("\nTECHNICAL SKILLS AFTER CONVERSION:")
print(df["technical_skills"])


# 15. Check the resulting data type
print("\nTECHNICAL SKILLS DATA TYPE:")
if not df.empty:
    print(type(df["technical_skills"].iloc[0]))


# 16. Standardise technical skills and collect warnings
skill_results = df["technical_skills"].apply(
    standardise_student_skills
)


# 17. Store standardised technical skills
df["technical_skills"] = skill_results.apply(
    lambda result: result["skills"]
)

print("\nSTANDARDISED TECHNICAL SKILLS:")
print(df["technical_skills"])


# 18. Store technical skill warnings
df["technical_skill_warnings"] = skill_results.apply(
    lambda result: result["warnings"]
)

print("\nTECHNICAL SKILL WARNINGS:")
print(df["technical_skill_warnings"])


# 19. Clean student names
df["name"] = df["name"].str.strip()

print("\nCLEANED STUDENT NAMES:")
print(df["name"])


# 20. Standardise experience-level formatting
df["experience_level"] = (
    df["experience_level"].str.strip().str.title()
)

print("\nSTANDARDISED EXPERIENCE LEVELS:")
print(df["experience_level"].unique())


# 21. Define allowed experience levels
valid_levels = ["Beginner", "Intermediate", "Advanced"]


# 22. Identify invalid experience levels
invalid_experience = df[
    ~df["experience_level"].isin(valid_levels)
]

print("\nINVALID EXPERIENCE LEVEL RECORDS:")
print(
    invalid_experience[
        ["student_id", "name", "experience_level"]
    ]
)


# 23. Identify duplicate student IDs
duplicate_ids = df["student_id"].duplicated(keep=False)


# 24. Identify all invalid student records
invalid_records = (
    df["student_id"].isna()
    | df["name"].isna()
    | df["technical_skills"].apply(lambda skills: len(skills) == 0)
    | ~df["experience_level"].isin(valid_levels)
    | duplicate_ids
)


# 25. Display students requiring review
print("\nSTUDENTS REQUIRING REVIEW:")
print(df.loc[invalid_records])

print("\nTOTAL STUDENTS REQUIRING REVIEW:")
print(invalid_records.sum())


# 26. Separate valid and invalid student records
valid_students = df[~invalid_records].copy()

invalid_students = df[invalid_records].copy()


# 27. Display valid students
print("\nVALID STUDENTS:")
print(valid_students)


# 28. Display invalid students
print("\nINVALID STUDENTS:")
print(invalid_students)


# 29. Display final counts
print("\nVALID STUDENT COUNT:")
print(len(valid_students))

print("\nINVALID STUDENT COUNT:")
print(len(invalid_students))


# 30. Save valid student records
valid_students.to_csv(
    "data/processed/valid_students.csv",
    index=False
)


# 31. Save invalid student records
invalid_students.to_csv(
    "data/processed/invalid_students.csv",
    index=False
)

print("\nDATASETS SAVED SUCCESSFULLY!")


# 32. Generate data quality report using Student Data Agent

data_quality_report = generate_data_quality_report(
    students=df.to_dict(orient="records"),
    valid_students=valid_students.to_dict(orient="records"),
    invalid_students=invalid_students.to_dict(orient="records")
)

print("\nDATA QUALITY REPORT:")
print(data_quality_report)


# 33. Export data quality report as JSON

with open(
    "data/processed/data_quality_report.json",
    "w"
) as file:
    json.dump(
        data_quality_report,
        file,
        indent=4
    )

print("\nDATA QUALITY REPORT EXPORTED SUCCESSFULLY!")
