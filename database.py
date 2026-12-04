import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).with_name("engineering_records.db")


def connect():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    with connect() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS subjects (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                semester INTEGER NOT NULL,
                subject_name TEXT NOT NULL,
                subject_code TEXT,
                credits INTEGER DEFAULT 0,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(semester, subject_code)
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS exam_attempts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                subject_id INTEGER NOT NULL,
                attempt_no INTEGER NOT NULL,
                exam_date TEXT,
                ese INTEGER DEFAULT 0,
                internal INTEGER DEFAULT 0,
                mid INTEGER DEFAULT 0,
                total INTEGER DEFAULT 0,
                grace INTEGER DEFAULT 0,
                result_status TEXT DEFAULT 'PENDING',
                remarks TEXT DEFAULT '',
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY(subject_id)
                    REFERENCES subjects(id) ON DELETE CASCADE
            )
        """)

        # Add missing columns to an older database.
        subject_columns = {
            row["name"]
            for row in conn.execute(
                "PRAGMA table_info(subjects)"
            ).fetchall()
        }

        if "subject_code" not in subject_columns:
            conn.execute(
                "ALTER TABLE subjects ADD COLUMN subject_code TEXT"
            )

        if "credits" not in subject_columns:
            conn.execute(
                "ALTER TABLE subjects ADD COLUMN credits INTEGER DEFAULT 0"
            )

        attempt_columns = {
            row["name"]
            for row in conn.execute(
                "PRAGMA table_info(exam_attempts)"
            ).fetchall()
        }

        required_columns = {
            "attempt_no": "INTEGER DEFAULT 1",
            "exam_date": "TEXT",
            "ese": "INTEGER DEFAULT 0",
            "internal": "INTEGER DEFAULT 0",
            "mid": "INTEGER DEFAULT 0",
            "total": "INTEGER DEFAULT 0",
            "grace": "INTEGER DEFAULT 0",
            "result_status": "TEXT DEFAULT 'PENDING'",
            "remarks": "TEXT DEFAULT ''",
            "created_at": "TEXT"
        }

        for column, definition in required_columns.items():
            if column not in attempt_columns:
                conn.execute(
                    f"ALTER TABLE exam_attempts "
                    f"ADD COLUMN {column} {definition}"
                )


def add_subject(semester, name, code="", credits=0):
    name = name.strip()
    code = code.strip()

    with connect() as conn:
        if code:
            existing = conn.execute("""
                SELECT id FROM subjects
                WHERE semester = ? AND subject_code = ?
            """, (int(semester), code)).fetchone()

            if existing:
                return False

        try:
            cursor = conn.execute("""
                INSERT INTO subjects
                (semester, subject_name, subject_code, credits)
                VALUES (?, ?, ?, ?)
            """, (
                int(semester),
                name,
                code if code else None,
                int(credits)
            ))

            return cursor.lastrowid

        except sqlite3.IntegrityError:
            return False


def get_subjects(semester=None):
    with connect() as conn:
        if semester is None:
            rows = conn.execute("""
                SELECT * FROM subjects
                ORDER BY semester, subject_name
            """).fetchall()
        else:
            rows = conn.execute("""
                SELECT * FROM subjects
                WHERE semester = ?
                ORDER BY subject_name
            """, (int(semester),)).fetchall()

        return [dict(row) for row in rows]


def get_subject(subject_id):
    with connect() as conn:
        row = conn.execute("""
            SELECT * FROM subjects WHERE id = ?
        """, (int(subject_id),)).fetchone()

        return dict(row) if row else None


def get_exam_attempts(subject_id):
    with connect() as conn:
        rows = conn.execute("""
            SELECT * FROM exam_attempts
            WHERE subject_id = ?
            ORDER BY attempt_no DESC, id DESC
        """, (int(subject_id),)).fetchall()

        return [dict(row) for row in rows]


def get_semester_grace_used(semester, exclude_subject_id=None):
    with connect() as conn:
        query = """
            SELECT COALESCE(SUM(
                COALESCE((
                    SELECT a.grace
                    FROM exam_attempts a
                    WHERE a.subject_id = s.id
                    ORDER BY a.attempt_no DESC, a.id DESC
                    LIMIT 1
                ), 0)
            ), 0)
            FROM subjects s
            WHERE s.semester = ?
        """

        params = [int(semester)]

        if exclude_subject_id is not None:
            query += " AND s.id != ?"
            params.append(int(exclude_subject_id))

        result = conn.execute(query, params).fetchone()[0]
        return int(result or 0)


def add_exam_attempt(
    subject_id,
    exam_date,
    ese,
    internal,
    mid,
    grace,
    result_status,
    remarks=""
):
    ese = int(ese)
    internal = int(internal)
    mid = int(mid)
    grace = int(grace)

    total = ese + internal + mid

    with connect() as conn:
        attempt_no = conn.execute("""
            SELECT COALESCE(MAX(attempt_no), 0) + 1
            FROM exam_attempts
            WHERE subject_id = ?
        """, (int(subject_id),)).fetchone()[0]

        conn.execute("""
            INSERT INTO exam_attempts (
                subject_id, attempt_no, exam_date,
                ese, internal, mid, total, grace,
                result_status, remarks
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            int(subject_id),
            int(attempt_no),
            str(exam_date),
            ese,
            internal,
            mid,
            total,
            grace,
            result_status,
            remarks.strip()
        ))


def get_statistics():
    with connect() as conn:
        subject_count = conn.execute("""
            SELECT COUNT(*) FROM subjects
        """).fetchone()[0]

        cleared = conn.execute("""
            SELECT COUNT(*) FROM subjects s
            WHERE (
                SELECT result_status
                FROM exam_attempts a
                WHERE a.subject_id = s.id
                ORDER BY a.attempt_no DESC, a.id DESC
                LIMIT 1
            ) = 'CLEARED'
        """).fetchone()[0]

        backlog = conn.execute("""
            SELECT COUNT(*) FROM subjects s
            WHERE (
                SELECT result_status
                FROM exam_attempts a
                WHERE a.subject_id = s.id
                ORDER BY a.attempt_no DESC, a.id DESC
                LIMIT 1
            ) = 'BACKLOG'
        """).fetchone()[0]

        credits = conn.execute("""
            SELECT COALESCE(SUM(s.credits), 0)
            FROM subjects s
            WHERE (
                SELECT result_status
                FROM exam_attempts a
                WHERE a.subject_id = s.id
                ORDER BY a.attempt_no DESC, a.id DESC
                LIMIT 1
            ) = 'CLEARED'
        """).fetchone()[0]

        return {
            "subjects": int(subject_count),
            "cleared": int(cleared),
            "backlog": int(backlog),
            "credits": int(credits)
        }


def delete_subject(subject_id):
    with connect() as conn:
        conn.execute("""
            DELETE FROM subjects WHERE id = ?
        """, (int(subject_id),))