# CampusConnect

CampusConnect helps lecturers form student project teams, understand the trade-offs behind each allocation, and review changes before exporting a roster. It uses a **Streamlit** interface, a **FastAPI** backend, and a local **SQLite** database.

The team builder works without an API key. It starts with a greedy assignment and searches for student swaps that improve the average team score while reducing score differences between teams. Lecturers can inspect skill gaps, move students, and save a review separately from the original allocation.

[Architecture diagram](campusconnect_architecture_human.png) · [Workflow](campusconnect_workflow.png) · [Sample cohort](data/synthetic_students.csv) · [Experiment results](data/multi_seed_experiment_results.csv)

## Run locally

Use Python 3.12 and Git. The commands below use Windows PowerShell. On macOS or Linux, replace `py -3.12` with `python3.12` and `.venv\Scripts\python.exe` with `.venv/bin/python`.

### 1. Install the dependencies

```powershell
git clone https://github.com/gajjarpratham001-web/CampusConnect.git
Set-Location CampusConnect
py -3.12 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
```

### 2. Start the API

```powershell
.venv\Scripts\python.exe -m uvicorn api.main:app --host 127.0.0.1 --port 8000
```

The API creates missing tables automatically. Leave this terminal open and check [API health](http://127.0.0.1:8000/health) or browse the [interactive API docs](http://127.0.0.1:8000/docs).

### 3. Open the dashboard

In a second terminal **inside the CampusConnect folder**, run the following command.

```powershell
.venv\Scripts\python.exe -m streamlit run app.py --server.address 127.0.0.1 --server.port 8501
```

Open [http://127.0.0.1:8501](http://127.0.0.1:8501) and select **Check API connection**. Both terminals must stay open while you use the app. Press Ctrl+C in each to stop.

## Try the 60-student demo

1. In **Student Management**, upload `data/synthetic_students.csv` and select **Save student profiles**.
2. In **Project Configuration**, enter a title and description. For example, choose *Healthcare Assistant* and describe a tool that summarises appointment requests. Enter `Python, Machine Learning, Data Analysis` as essential skills, set the maximum team size to five, and save.
3. In **Team Formation**, select **Generate balanced teams**. The sample cohort fits into 12 teams of five.
4. Check skill gaps in **Team Evaluation**, try a change in **Lecturer Review**, and use **Exports** to save the results and download the CSV.

The sample data is synthetic. Keep the app local when handling personal information. The optional **AI Assistant** sends the question and team context, which can include student names, to the selected provider. Use synthetic or approved anonymised data with this feature. Supply a key in the interface or set the `GEMINI_API_KEY` environment variable locally. Keep API keys, the SQLite database, and student exports out of Git.

## Evaluation

The [five-seed experiment](data/multi_seed_experiment_summary.csv) compares three methods on synthetic cohorts. The score combines skill coverage, interests, experience, role diversity, availability, and non-technical skills.

| Assignment method | Mean team score out of 100 | Standard deviation across seeds |
| --- | ---: | ---: |
| CampusConnect | 97.03 | 0.63 |
| Skills only | 84.89 | 1.11 |
| Random | 81.29 | 1.88 |

These values measure fit under the project’s scoring rules. The experiment did not measure grades or real-world team performance.

Run the tests from the project root. The optional second command reruns the experiment and updates the multi-seed CSV files in `data/`.

```powershell
.venv\Scripts\python.exe -m pytest -q
.venv\Scripts\python.exe run_experiment.py
```

## Code guide

| Location | Responsibility |
| --- | --- |
| [app.py](app.py) and [api/](api/) | Lecturer dashboard and REST endpoints |
| [agents/](agents/) | Data validation, team formation, scoring explanations, and lecturer review |
| [database/](database/) and [exports/](exports/) | SQLite persistence and CSV downloads |
| [evaluation/](evaluation/) | Baselines, metrics, and experiment charts |
| [core/](core/) | Optional assistant configuration and provider clients |
| [tests/](tests/) | Automated checks for team formation, evaluation, review, and assistant behaviour |
