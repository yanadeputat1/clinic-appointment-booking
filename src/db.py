import sqlite3
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
DB_PATH = DATA_DIR / "clinic.sqlite3"


def get_connection(db_path=DB_PATH):
    """Creates a database connection with enabled foreign keys."""
    db_path = Path(db_path)
    db_path.parent.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(db_path)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")

    return connection


def init_db(db_path=DB_PATH):
    """Creates all database tables and indexes."""
    connection = get_connection(db_path)

    try:
        connection.executescript("""
            CREATE TABLE IF NOT EXISTS patients (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                full_name TEXT NOT NULL,
                phone TEXT NOT NULL UNIQUE
            );

            CREATE TABLE IF NOT EXISTS doctors (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                full_name TEXT NOT NULL,
                specialty TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS appointments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                patient_id INTEGER NOT NULL,
                doctor_id INTEGER NOT NULL,
                appointment_datetime TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'Confirmed'
                    CHECK (status IN ('Confirmed', 'Cancelled', 'Completed')),
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (patient_id) REFERENCES patients(id),
                FOREIGN KEY (doctor_id) REFERENCES doctors(id)
            );

            CREATE UNIQUE INDEX IF NOT EXISTS uq_confirmed_doctor_slot
            ON appointments (doctor_id, appointment_datetime)
            WHERE status = 'Confirmed';

            CREATE TABLE IF NOT EXISTS notifications (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                appointment_id INTEGER NOT NULL,
                message TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'Pending'
                    CHECK (status IN ('Pending', 'Sent', 'Failed')),
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (appointment_id)
                    REFERENCES appointments(id)
                    ON DELETE CASCADE
            );
        """)

        connection.commit()
    finally:
        connection.close()


def seed_demo_data(db_path=DB_PATH):
    """Adds example patients and doctors for testing the application."""
    connection = get_connection(db_path)

    try:
        connection.executemany(
            """
            INSERT OR IGNORE INTO patients (id, full_name, phone)
            VALUES (?, ?, ?)
            """,
            [
                (1, "Олена Коваль", "+380501112233"),
                (2, "Іван Петренко", "+380502223344"),
            ],
        )

        connection.executemany(
            """
            INSERT OR IGNORE INTO doctors (id, full_name, specialty)
            VALUES (?, ?, ?)
            """,
            [
                (1, "Марія Шевченко", "Терапевт"),
                (2, "Андрій Мельник", "Кардіолог"),
            ],
        )

        connection.commit()
    finally:
        connection.close()


if __name__ == "__main__":
    init_db()
    seed_demo_data()
    print(f"Database initialized: {DB_PATH}")
