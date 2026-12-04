import sqlite3
from pathlib import Path
import streamlit as st

# =====================================================
# ENGINEERING OS - ARC EDITION
# =====================================================

st.set_page_config(
    page_title="Engineering OS",
    page_icon="⚡",
    layout="wide"
)

BASE_DIR = Path(__file__).parent
DB_PATH = BASE_DIR / "engineering_tracker_arc.db"

# -------------------- DESIGN -------------------------

st.markdown("""
<style>
.stApp {
    background-color: #071321;
    color: #e6f5ff;
}
[data-testid="stSidebar"] {
    background-color: #0b1c30;
    border-right: 1px solid #164969;
}
h1, h2, h3 {
    color: #50d9ff !important;
}
div[data-testid="stMetric"] {
    background: #102940;
    border: 1px solid #176080;
    border-radius: 12px;
    padding: 15px;
}
div[data-testid="stMetricValue"] {
    color: #50d9ff;
}
.stButton > button {
    background-color: #075078;
    color: white;
    border: 1px solid #39c9ff;
    border-radius: 8px;
}
.stButton > button:hover {
    background-color: #0879a8;
    color: white;
}
hr {
    border-color: #164969;
}
</style>
""", unsafe_allow_html=True)


# -------------------- DATABASE ----------------------

def db():
    return sqlite3.connect(DB_PATH)


def setup_database():
    with db() as con:
        cur = con.cursor()

        cur.execute("""
        CREATE TABLE IF NOT EXISTS semesters (
            semester INTEGER PRIMARY KEY,
            target INTEGER
        )
        """)

        cur.execute("PRAGMA table_info(semesters)")
        semester_cols = [col[1] for col in cur.fetchall()]
        if "target" not in semester_cols:
            cur.execute("ALTER TABLE semesters ADD COLUMN target INTEGER")

        cur.execute("""
        CREATE TABLE IF NOT EXISTS subjects (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            semester INTEGER NOT NULL,
            name TEXT NOT NULL,
            code TEXT DEFAULT '',
            credits INTEGER NOT NULL,
            UNIQUE(semester, name)
        )
        """)

        cur.execute("""
        CREATE TABLE IF NOT EXISTS marks (
            subject_id INTEGER PRIMARY KEY,
            ese INTEGER DEFAULT 0,
            internal INTEGER DEFAULT 0,
            midsem INTEGER DEFAULT 0,
            grace INTEGER DEFAULT 0,
            declared INTEGER DEFAULT 0
        )
        """)

        cur.execute("""
        CREATE TABLE IF NOT EXISTS attempts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            subject_id INTEGER,
            ese INTEGER,
            internal INTEGER,
            midsem INTEGER,
            grace INTEGER,
            total INTEGER,
            status TEXT,
            saved_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
        """)

        targets = {
            1: 21,
            2: 23,
            3: 22,
            4: 22,
            5: None,
            6: None,
            7: None,
            8: None
        }

        for sem, target in targets.items():
            cur.execute("""
                INSERT OR IGNORE INTO semesters(semester, target)
                VALUES (?, ?)
            """, (sem, target))

        con.commit()


# -------------------- INITIAL SUBJECTS ---------------

# semester, name, code, credits, ESE, internal, mid,
# grace, declared

INITIAL_SUBJECTS = [
    # SEMESTER 1 (Result Sheet + Exam Slip)
    (1, "Engineering Mathematics-I", "24AF1000BS101", 3, 25, 15, 5, 0, 1),
    (1, "Engineering Chemistry", "24AF1CHEBS102", 3, 21, 16, 4, 0, 1),
    (1, "Engineering Chemistry Lab", "24AF1CHEBS103L", 1, 34, 55, 0, 0, 1),
    (1, "Engineering Mechanics", "24AF1EMES104", 3, 31, 15, 5, 0, 1),
    (1, "Engineering Mechanics Lab", "24AF1EMES105L", 1, 30, 40, 0, 0, 1),
    (1, "Programming for Problem Solving", "24AF1000ES106", 2, 20, 16, 5, 4, 1),
    (1, "Programming for Problem Solving Lab", "24AF1000ES107L", 1, 30, 49, 0, 0, 1),
    (1, "Workshop Practices", "24AF1000VS108L", 2, 30, 48, 0, 0, 1),
    (1, "Communication Skills", "24AF1000VS109", 2, 21, 17, 6, 0, 1),
    (1, "Communication Skills Lab", "24AF1000VS110L", 1, 31, 42, 0, 0, 1),
    (1, "Yoga Education", "24AF1000CC111A", 2, 21, 40, 0, 0, 1),

    # SEMESTER 2 (Result Sheet + Exam Form)
    (2, "Engineering Mathematics - II", "24AF1000BS201", 3, 11, 19, 1, 0, 1),
    (2, "Integrated Personality Development", "24AF1000CC212A", 2, 32, 50, 0, 0, 1),
    (2, "Basic Electrical and Electronics Engineering", "24AF1000ES206A", 3, 24, 17, 4, 0, 1),
    (2, "Basic Civil and Mechanical Engineering", "24AF1000ES208", 3, 27, 16, 5, 0, 1),
    (2, "Basic Electrical and Electronics Engineering Lab", "24AF1000ESL207A", 1, 24, 44, 0, 0, 1),
    (2, "General Meteorology", "24AF1000IKS210B", 2, 34, 55, 0, 0, 1),
    (2, "Design Thinking", "24AF1000VS211", 2, 35, 57, 0, 0, 1),
    (2, "Energy and Environmental Engineering", "24AF1EEEES209", 0, 0, 0, 0, 0, 0),
    (2, "Engineering Graphics", "24AF1EGES204", 2, 28, 15, 13, 0, 1),
    (2, "Engineering Graphics Lab", "24AF1EGESL205", 1, 30, 45, 0, 0, 1),
    (2, "Engineering Physics", "24AF1PHYBS202", 3, 20, 16, 4, 2, 1),
    (2, "Engineering Physics Lab", "24AF1PHYBSL203", 1, 30, 40, 0, 0, 1),

    # SEMESTER 3 (Result Sheet + Exam Form)
    (3, "Engineering Mathematics III", "25AF1000BS301", 3, 23, 14, 8, 0, 1),
    (3, "Life of Chhatrapati Shivaji Maharaj", "25AF1000VE310A", 1, 38, 58, 0, 0, 1),
    (3, "Modern Indian Language (Marathi)", "25AF1246AEL308A", 1, 29, 55, 0, 0, 1),
    (3, "Community Engagement Project", "25AF1246CP311", 2, 35, 53, 0, 0, 1),
    (3, "ITPM", "25AF1246HM309", 2, 21, 12, 8, 0, 1),
    (3, "Data Structures", "25AF1246PC302", 3, 22, 13, 8, 0, 1),
    (3, "Object Oriented Programming Using Java", "25AF1246PC304", 3, 0, 10, 8, 0, 1),
    (3, "Data Structures Lab", "25AF1246PCL303", 1, 20, 46, 0, 0, 1),
    (3, "Object Oriented Programming Using Java Lab", "25AF1246PCL307", 1, 35, 46, 0, 0, 1),
    (3, "Electronic Devices & Circuits", "25AF1928MD306", 2, 27, 14, 10, 0, 1),
    (3, "E-Business", "25AF1MACOEM05D", 3, 28, 16, 10, 0, 1),

    # SEMESTER 4
    (4, "Analysis of Algorithm", "25AF1246PC401", 3, 0, 14, 6, 0, 0),
    (4, "Computer Organization & Architecture", "25AF1246PC403", 3, 21, 15, 5, 0, 1),
    (4, "Discrete Mathematics", "25AF1246PC404", 3, 0, 11, 9, 0, 0),
    (4, "OE - Business Analytic Python", "25AF7MACOEM05B", 2, 0, 10, 12, 0, 0),
    (4, "Universal Human Values", "25AF1UHVVE407", 3, 21, 17, 15, 0, 1),
    (4, "MDM (Analog & Digital Communication)", "25AF1928MD406", 2, 20, 20, 5, 0, 1),

    # SEMESTER 5 (Winter 2026 Exam Form)
    (5, "Human Resource Development", "25AF1HAROEM05F", 0, 0, 0, 0, 0, 0),
    (5, "Mini Project-1", "26AF1246ELC510", 0, 0, 0, 0, 0, 0),
    (5, "Operating Systems", "26AF1246PC501", 0, 0, 0, 0, 0, 0),
    (5, "Database Management Systems", "26AF1246PC503", 0, 0, 0, 0, 0, 0),
    (5, "Compiler Design", "26AF1246PC507", 0, 0, 0, 0, 0, 0),
    (5, "Operating Systems Lab", "26AF1246PCL502", 0, 0, 0, 0, 0, 0),
    (5, "Database Management Systems Lab", "26AF1246PCL504", 0, 0, 0, 0, 0, 0),
    (5, "Data Science and Visualization", "26AF1246PE508A", 0, 0, 0, 0, 0, 0),
    (5, "Data Science and Visualization with Python Programming Lab", "26AF1246PEL509A", 0, 0, 0, 0, 0, 0),
    (5, "Wireless Communication", "26AF1928MD506", 0, 0, 0, 0, 0, 0),
]


def seed_subjects():
    with db() as con:
        cur = con.cursor()

        for item in INITIAL_SUBJECTS:
            sem, name, code, credits, ese, internal, mid, grace, declared = item

            cur.execute("""
                INSERT OR IGNORE INTO subjects
                (semester, name, code, credits)
                VALUES (?, ?, ?, ?)
            """, (sem, name, code, credits))

            if code:
                cur.execute("""
                    UPDATE subjects
                    SET code = ?
                    WHERE semester = ? AND name = ? AND (code IS NULL OR code = '')
                """, (code, sem, name))

            cur.execute("""
                SELECT id FROM subjects
                WHERE semester=? AND name=?
            """, (sem, name))

            subject_id = cur.fetchone()[0]

            cur.execute("""
                INSERT OR IGNORE INTO marks
                (subject_id, ese, internal, midsem, grace, declared)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (subject_id, ese, internal, mid, grace, declared))

        con.commit()


setup_database()
seed_subjects()


# -------------------- FUNCTIONS ----------------------

def get_semesters():
    with db() as con:
        return con.execute(
            "SELECT semester, target FROM semesters ORDER BY semester"
        ).fetchall()


def get_subjects(semester):
    with db() as con:
        return con.execute("""
            SELECT
                s.id, s.name, s.code, s.credits,
                m.ese, m.internal, m.midsem, m.grace, m.declared
            FROM subjects s
            LEFT JOIN marks m ON s.id = m.subject_id
            WHERE s.semester=?
            ORDER BY s.id
        """, (semester,)).fetchall()


def status_of(ese, internal, mid, grace, declared):
    if not declared:
        return "PENDING", None

    raw = ese + internal + mid
    final = raw + grace

    if final >= 40:
        return "CLEARED", raw

    return "BACKLOG", raw


def save_record(subject_id, ese, internal, mid, grace, declared):
    with db() as con:
        con.execute("""
            UPDATE marks
            SET ese=?, internal=?, midsem=?, grace=?, declared=?
            WHERE subject_id=?
        """, (ese, internal, mid, grace, int(declared), subject_id))

        status, raw = status_of(
            ese, internal, mid, grace, declared
        )

        final = raw + grace if declared else None

        con.execute("""
            INSERT INTO attempts
            (subject_id, ese, internal, midsem, grace, total, status)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            subject_id, ese, internal, mid, grace,
            final, status
        ))

        con.commit()


def add_new_subject(semester, name, code, credits):
    name = name.strip()

    if not name:
        return False, "Please enter a subject name."

    try:
        with db() as con:
            cur = con.cursor()

            cur.execute("""
                INSERT INTO subjects(semester, name, code, credits)
                VALUES (?, ?, ?, ?)
            """, (semester, name, code.strip(), credits))

            subject_id = cur.lastrowid

            cur.execute("""
                INSERT INTO marks(subject_id)
                VALUES (?)
            """, (subject_id,))

            con.commit()

        return True, "Subject added successfully."

    except sqlite3.IntegrityError:
        return False, "This subject already exists."


def set_target(semester, target):
    with db() as con:
        con.execute("""
            UPDATE semesters SET target=?
            WHERE semester=?
        """, (target, semester))
        con.commit()


def get_history(subject_id):
    with db() as con:
        return con.execute("""
            SELECT ese, internal, midsem, grace, total, status, saved_at
            FROM attempts
            WHERE subject_id=?
            ORDER BY id DESC
        """, (subject_id,)).fetchall()


# -------------------- SIDEBAR -------------------------

st.sidebar.title("⚡ ENGINEERING OS")
st.sidebar.caption("ARC Academic Control System")
st.sidebar.divider()

page = st.sidebar.radio(
    "MAIN MENU",
    [
        "Dashboard",
        "Semester Records",
        "Add Subject",
        "Settings"
    ]
)

st.sidebar.divider()
st.sidebar.success("LOCAL DATABASE CONNECTED")
st.sidebar.caption(DB_PATH.name)


# -------------------- DASHBOARD -----------------------

def show_dashboard():
    st.title("⚡ ENGINEERING OS")
    st.subheader("Academic Dashboard")
    st.caption("Your personal engineering academic control centre.")

    total = 0
    cleared = 0
    backlog = 0
    pending = 0
    earned = 0

    for sem, target in get_semesters():
        for row in get_subjects(sem):
            sid, name, code, credits, ese, internal, mid, grace, declared = row

            ese = ese or 0
            internal = internal or 0
            mid = mid or 0
            grace = grace or 0

            status, raw = status_of(
                ese, internal, mid, grace, declared
            )

            total += 1

            if status == "CLEARED":
                cleared += 1
                earned += credits
            elif status == "BACKLOG":
                backlog += 1
            else:
                pending += 1

    a, b, c, d, e = st.columns(5)
    a.metric("Total Subjects", total)
    b.metric("Cleared", cleared)
    c.metric("Backlogs", backlog)
    d.metric("Pending", pending)
    e.metric("Earned Credits", earned)

    st.divider()
    st.subheader("Semester Credit Progress")

    for sem, target in get_semesters():
        rows = get_subjects(sem)
        identified = sum(row[3] for row in rows)

        sem_earned = 0

        for row in rows:
            status, raw = status_of(
                row[4] or 0,
                row[5] or 0,
                row[6] or 0,
                row[7] or 0,
                row[8]
            )

            if status == "CLEARED":
                sem_earned += row[3]

        st.markdown(f"**SEMESTER {sem}**")

        if target is not None and target > 0:
            st.progress(min(sem_earned / target, 1.0))
            st.caption(
                f"{sem_earned} earned / {target} required credits "
                f"· {identified} identified"
            )
        else:
            st.caption(
                f"{sem_earned} earned credits · Target not set"
            )

    st.divider()
    st.subheader("Academic Rules")
    st.write("• ESE: 60 marks")
    st.write("• Internal: 20 marks")
    st.write("• Midsem: 20 marks")
    st.write("• Passing total: 40 / 100")
    st.write("• Grace is recorded separately.")
    st.write("• Pending results are not counted as backlogs.")


# -------------------- SEMESTER RECORDS ----------------

def show_semester_records():
    st.title("📚 Semester Records")

    semester = st.selectbox(
        "Choose Semester",
        list(range(1, 9)),
        format_func=lambda x: f"Semester {x}"
    )

    rows = get_subjects(semester)
    target = dict(get_semesters()).get(semester)

    identified = sum(row[3] for row in rows)

    col1, col2, col3 = st.columns(3)
    col1.metric("Credit Target", target if target else "Not set")
    col2.metric("Identified Credits", identified)
    col3.metric(
        "Credits Unaccounted",
        max(target - identified, 0) if target else "—"
    )

    st.divider()

    if not rows:
        st.info("No subjects found.")
        return

    total_grace = sum(row[7] or 0 for row in rows)
    st.caption(f"Semester grace used: {total_grace} / 5")

    for row in rows:
        sid, name, code, credits, ese, internal, mid, grace, declared = row

        ese = ese or 0
        internal = internal or 0
        mid = mid or 0
        grace = grace or 0

        status, raw = status_of(
            ese, internal, mid, grace, declared
        )

        with st.expander(
            f"{name}  |  {credits} Credits  |  {status}"
        ):
            if code:
                st.caption("Subject Code: " + code)

            with st.form(f"subject_{sid}"):
                st.markdown("### Exam Marks")

                declared_new = st.checkbox(
                    "Result declared",
                    value=bool(declared),
                    key=f"declared_{sid}"
                )

                c1, c2, c3 = st.columns(3)

                with c1:
                    ese_new = st.number_input(
                        "ESE / 60",
                        min_value=0,
                        max_value=60,
                        value=int(ese),
                        step=1,
                        key=f"ese_{sid}"
                    )

                with c2:
                    internal_new = st.number_input(
                        "Internal / 20",
                        min_value=0,
                        max_value=20,
                        value=int(internal),
                        step=1,
                        key=f"internal_{sid}"
                    )

                with c3:
                    mid_new = st.number_input(
                        "Midsem / 20",
                        min_value=0,
                        max_value=20,
                        value=int(mid),
                        step=1,
                        key=f"mid_{sid}"
                    )

                grace_new = st.number_input(
                    "Grace Marks",
                    min_value=0,
                    max_value=5,
                    value=int(grace),
                    step=1,
                    key=f"grace_{sid}"
                )

                raw_preview = int(ese_new + internal_new + mid_new)
                final_preview = raw_preview + int(grace_new)

                if declared_new:
                    st.write(f"Raw Total: **{raw_preview} / 100**")
                    st.write(f"Final Total: **{final_preview} / 100**")

                    if final_preview >= 40:
                        st.success("CLEARED")
                    else:
                        st.error("BACKLOG")
                else:
                    st.warning("RESULT PENDING")

                submitted = st.form_submit_button(
                    "SAVE RECORD",
                    use_container_width=True
                )

                if submitted:
                    if raw_preview > 100:
                        st.error("Total marks cannot exceed 100.")
                    else:
                        other_grace = sum(
                            (r[7] or 0)
                            for r in rows if r[0] != sid
                        )

                        if other_grace + int(grace_new) > 5:
                            st.error(
                                "Maximum grace allowance is 5 "
                                "marks per semester."
                            )
                        else:
                            save_record(
                                sid,
                                int(ese_new),
                                int(internal_new),
                                int(mid_new),
                                int(grace_new),
                                declared_new
                            )
                            st.success("Record saved!")
                            st.rerun()

            st.markdown("### Previous Attempts")
            history = get_history(sid)

            if history:
                for h in history[:5]:
                    st.write(
                        f"{h[6]} | ESE {h[0]} | Internal {h[1]} | "
                        f"Mid {h[2]} | Grace {h[3]} | "
                        f"Total {h[4] if h[4] is not None else '—'} | {h[5]}"
                    )
            else:
                st.caption("No previous attempts.")


# -------------------- ADD SUBJECT ---------------------

def show_add_subject():
    st.title("➕ Add Subject")
    st.caption("Add missing subjects and laboratories.")

    with st.form("new_subject"):
        semester = st.selectbox("Semester", list(range(1, 9)))
        name = st.text_input("Subject Name")
        code = st.text_input("Subject Code")
        credits = st.number_input(
            "Credits",
            min_value=0,
            max_value=20,
            value=2,
            step=1
        )

        submit = st.form_submit_button("ADD SUBJECT")

        if submit:
            success, message = add_new_subject(
                semester, name, code, int(credits)
            )

            if success:
                st.success(message)
            else:
                st.error(message)


# ----------