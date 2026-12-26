from database.db import get_connection


def initialise_lecturer_review_tables():
    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS lecturer_reviews (
                review_id INTEGER PRIMARY KEY AUTOINCREMENT,
                project_id INTEGER NOT NULL,
                status TEXT NOT NULL DEFAULT 'draft',
                original_teams_json TEXT NOT NULL,
                review_notes TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (project_id)
                    REFERENCES projects(project_id),
                CHECK (status IN ('draft', 'approved', 'rejected'))
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS reviewed_teams (
                reviewed_team_id TEXT PRIMARY KEY,
                review_id INTEGER NOT NULL,
                team_size INTEGER NOT NULL,
                overall_score REAL,
                metrics_json TEXT,
                FOREIGN KEY (review_id)
                    REFERENCES lecturer_reviews(review_id)
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS reviewed_team_members (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                reviewed_team_id TEXT NOT NULL,
                student_id TEXT NOT NULL,
                FOREIGN KEY (reviewed_team_id)
                    REFERENCES reviewed_teams(reviewed_team_id),
                FOREIGN KEY (student_id)
                    REFERENCES students(student_id),
                UNIQUE(reviewed_team_id, student_id)
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS reviewed_evaluations (
                evaluation_id INTEGER PRIMARY KEY AUTOINCREMENT,
                reviewed_team_id TEXT NOT NULL,
                evaluation_json TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (reviewed_team_id)
                    REFERENCES reviewed_teams(reviewed_team_id)
            )
        """)

        connection.commit()
        print("Lecturer Review database tables created successfully!")

    finally:
        connection.close()