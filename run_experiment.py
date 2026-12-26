
import pandas as pd

from data.generate_synthetic_students import generate_clean_dataset
from evaluation.experiment_runner import run_experiment


# Five different synthetic student populations
DATASET_SEEDS = [42, 100, 200, 300, 400]


# 1. Convert generated student records into the required format
def prepare_students(raw_students):

    students = []

    for row in raw_students:
        student = row.copy()

        # Convert comma-separated skills and interests into lists
        for field in [
            "technical_skills",
            "interests",
            "non_technical_skills",
        ]:
            student[field] = [
                item.strip()
                for item in str(student[field]).split(",")
                if item.strip()
            ]

        # Convert daily availability into a dictionary
        student["availability"] = {
            day: int(student[day])
            for day in [
                "Monday",
                "Tuesday",
                "Wednesday",
                "Thursday",
                "Friday",
                "Saturday",
                "Sunday",
            ]
        }

        students.append(student)

    return students


# 2. Define the project requirements
project = {
    "project_title": "AI-Based Healthcare Assistant",
    "description": (
        "A student project to develop an AI-powered "
        "healthcare assistant using machine learning."
    ),
    "essential_skills": [
        "Python",
        "Machine Learning",
        "Data Analysis",
    ],
    "preferred_skills": [
        "Pandas",
        "TensorFlow",
        "SQL",
        "Flask",
    ],
    "project_topics": [
        "Healthcare",
        "Artificial Intelligence",
        "Data Science",
    ],
    "required_non_technical_skills": [
        "Problem Solving",
        "Teamwork",
        "Communication",
        "Leadership",
    ],
    "required_weekly_hours": 15,
}


# 3. Run experiments across five different populations
def main():

    all_results = []
    optimisation_results = []

    print("\n========== MULTI-SEED EXPERIMENT ==========")

    for dataset_seed in DATASET_SEEDS:

        print("\n" + "=" * 55)
        print(f"EXPERIMENT FOR DATASET SEED: {dataset_seed}")
        print("=" * 55)

        # Generate a student population using the current seed
        raw_students = generate_clean_dataset(
            seed=dataset_seed,
            save=False,
        )

        # Prepare students for the team formation algorithms
        students = prepare_students(raw_students)

        # Run Random, Skills-only and CampusConnect
        experiment = run_experiment(
            students=students,
            project=project,
            max_team_size=5,
            random_seed=dataset_seed,
            max_iterations=100,
            lambda_value=0.5,
        )

        # Store results from all three methods
        for row in experiment["comparison"]:

            result_row = row.copy()
            result_row["dataset_seed"] = dataset_seed

            all_results.append(result_row)

        # Store CampusConnect optimisation information
        optimisation_results.append({
            "dataset_seed": dataset_seed,
            **experiment["proposed_optimisation"],
        })

        # Display results for the current population
        comparison_df = pd.DataFrame(
            experiment["comparison"]
        )

        print("\nMETHOD COMPARISON:")
        print(comparison_df.to_string(index=False))

        print("\nCAMPUSCONNECT OPTIMISATION:")
        print(experiment["proposed_optimisation"])

    # 4. Combine results from all five experiments
    results_df = pd.DataFrame(all_results)

    optimisation_df = pd.DataFrame(
        optimisation_results
    )

    # 5. Calculate mean and standard deviation for each method
    summary_df = (
        results_df.groupby("method")
        .agg(
            mean_overall_score=(
                "average_overall_score",
                "mean",
            ),
            std_overall_score=(
                "average_overall_score",
                "std",
            ),
        )
        .reset_index()
    )

    # Round summary values for readability
    summary_df[
        ["mean_overall_score", "std_overall_score"]
    ] = summary_df[
        ["mean_overall_score", "std_overall_score"]
    ].round(2)

    # 6. Save detailed experiment results
    results_df.to_csv(
        "data/multi_seed_experiment_results.csv",
        index=False,
    )

    # 7. Save average performance summary
    summary_df.to_csv(
        "data/multi_seed_experiment_summary.csv",
        index=False,
    )

    # 8. Save optimisation results
    optimisation_df.to_csv(
        "data/multi_seed_optimisation_results.csv",
        index=False,
    )

    # 9. Display final results
    print("\n" + "=" * 65)
    print("FINAL RESULTS: ALL FIVE EXPERIMENTS")
    print("=" * 65)

    print(results_df.to_string(index=False))

    print("\n" + "=" * 65)
    print("AVERAGE PERFORMANCE ACROSS FIVE POPULATIONS")
    print("=" * 65)

    print(summary_df.to_string(index=False))

    print("\n" + "=" * 65)
    print("CAMPUSCONNECT OPTIMISATION SUMMARY")
    print("=" * 65)

    print(optimisation_df.to_string(index=False))

    print("\nAll experiment results saved successfully!")

    print("\nGenerated files:")
    print("1. data/multi_seed_experiment_results.csv")
    print("2. data/multi_seed_experiment_summary.csv")
    print("3. data/multi_seed_optimisation_results.csv")


if __name__ == "__main__":
    main()
