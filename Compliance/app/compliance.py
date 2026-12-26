import os
import sqlite3
from datetime import datetime, date

# ============================================================
# DATABASE PATH
# ============================================================

BASE_DIR = os.path.dirname(
    os.path.dirname(
        os.path.abspath(__file__)
    )
)

DATA_DIR = os.path.join(
    BASE_DIR,
    "data"
)

os.makedirs(
    DATA_DIR,
    exist_ok=True
)

DATABASE_PATH = os.path.join(
    DATA_DIR,
    "compliance.db"
)

# ============================================================
# CONNECT TO DATABASE
# ============================================================

def get_connection():

    connection = sqlite3.connect(
        DATABASE_PATH
    )

    connection.row_factory = sqlite3.Row

    return connection


# ============================================================
# INITIALIZE COMPLIANCE TABLE
# ============================================================

def initialize_compliance_database():

    connection = get_connection()

    cursor = connection.cursor()

    # --------------------------------------------------------
    # CREATE TABLE
    # --------------------------------------------------------

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS compliances (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            client_id INTEGER,
            compliance_type TEXT NOT NULL,
            title TEXT NOT NULL,
            period TEXT NOT NULL,
            due_date TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'Pending',
            priority TEXT NOT NULL DEFAULT 'Medium',
            notes TEXT,
            created_at TEXT NOT NULL
        )
    """)
    # --------------------------------------------------------
    # MIGRATE OLD TABLE
    # Add client_id if it does not already exist.
    # --------------------------------------------------------

    cursor.execute("""
        PRAGMA table_info(compliances)
    """)

    columns = [
        row["name"]
        for row in cursor.fetchall()
    ]

    if "client_id" not in columns:

        cursor.execute("""
            ALTER TABLE compliances
            ADD COLUMN client_id INTEGER
        """)

    connection.commit()

    connection.close()

# ============================================================
# ADD COMPLIANCE
# ============================================================

def add_compliance(
    compliance_type,
    title,
    period,
    due_date,
    status="Pending",
    notes="",
    client_id=None
):

    initialize_compliance_database()

    connection = get_connection()

    cursor = connection.cursor()

    # --------------------------------------------------------
    # DETERMINE PRIORITY
    # --------------------------------------------------------
    try:
        due = datetime.strptime(
            due_date,
            "%Y-%m-%d"
        ).date()
        
        today = date.today()
        days_left = (
            due - today
        ).days

        if days_left < 0:

            priority = "Overdue"

        elif days_left <= 7:

            priority = "High"

        elif days_left <= 30:

            priority = "Medium"

        else:

            priority = "Low"

    except ValueError:

        priority = "Medium"

    # --------------------------------------------------------
    # INSERT
    # --------------------------------------------------------

    cursor.execute("""
        INSERT INTO compliances
        (
            client_id,
            compliance_type,
            title,
            period,
            due_date,
            status,
            priority,
            notes,
            created_at
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        client_id,
        compliance_type,
        title,
        period,
        due_date,
        status,
        priority,
        notes,
        datetime.now().strftime(
            "%Y-%m-%d %H:%M:%S"
        )
    ))

    connection.commit()
    connection.close()

# ============================================================
# CALCULATE DISPLAY STATUS
# ============================================================

def _add_display_status(
    compliance
):
    today = date.today()
    
    try:
        
        due = datetime.strptime(
            compliance["due_date"],
            "%Y-%m-%d"
        ).date()

        days_left = (
            due - today
        ).days

    except (
        ValueError,
        TypeError
    ):

        days_left = 0

    compliance["days_left"] = (
        days_left
    )

    if compliance["status"] == "Completed":

        compliance["display_status"] = (
            "Completed"
        )
        
    elif days_left < 0:

        compliance["display_status"] = (
            "Overdue"
        )

    elif days_left == 0:

        compliance["display_status"] = (
            "Due Today"
        )
    elif days_left <= 7:

        compliance["display_status"] = (
            "Due Soon"
        )

    else:

        compliance["display_status"] = (
            "Upcoming"
        )

    return compliance

# ============================================================
# GET ALL COMPLIANCES
# ============================================================

def get_all_compliances():

    initialize_compliance_database()

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute("""
        SELECT *
        FROM compliances
        ORDER BY due_date ASC
    """)
    
    rows = cursor.fetchall()

    connection.close()

    compliances = []

    for row in rows:

        compliance = dict(
            row
        )

        compliance = _add_display_status(
            compliance
        )

        compliances.append(
            compliance
        )

    return compliances

# ============================================================
# GET COMPLIANCES FOR CLIENT
# ============================================================

def get_compliances_for_client(
    client_id
):

    initialize_compliance_database()

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute("""
        SELECT *
        FROM compliances
        WHERE client_id = ?
        ORDER BY due_date ASC
    """, (
        client_id,
    ))

    rows = cursor.fetchall()

    connection.close()

    compliances = []

    for row in rows:

        compliance = dict(
            row
        )

        compliance = _add_display_status(
            compliance
        )

        compliances.append(
            compliance
        )

    return compliances


# ============================================================
# DELETE COMPLIANCE
# ============================================================

def delete_compliance(
    compliance_id
):

    initialize_compliance_database()

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute("""
        DELETE FROM compliances
        WHERE id = ?
    """, (
        compliance_id,
    ))

    connection.commit()

    connection.close()

# ============================================================
# UPDATE COMPLIANCE STATUS
# ============================================================

def update_compliance_status(
    compliance_id,
    status
):

    initialize_compliance_database()

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute("""
        UPDATE compliances
        SET status = ?
        WHERE id = ?
    """, (
        status,
        compliance_id
    ))

    connection.commit()

    connection.close()

# ============================================================
# GET COMPLIANCE SUMMARY
# ============================================================

def get_compliance_summary():

    compliances = (
        get_all_compliances()
    )

    total = len(
        compliances
    )

    completed = 0
    pending = 0
    overdue = 0
    due_soon = 0

    for item in compliances:

        status = item[
            "display_status"
        ]

        if status == "Completed":
            
            completed += 1

        elif status == "Overdue":

            overdue += 1

        elif status in (
            "Due Soon",
            "Due Today"
        ):

            due_soon += 1
        else:
            pending += 1

    return {

        "total":
            total,

        "completed":
            completed,

        "pending":
            pending,

        "overdue":
            overdue,

        "due_soon":
            due_soon
    }

# ============================================================
# GET CLIENT COMPLIANCE SUMMARY
# ============================================================

def get_client_compliance_summary(
    client_id
):
    compliances = (
        get_compliances_for_client(
            client_id
        )
    )
    
    total = len(
        compliances
    )
    
    completed = 0
    pending = 0
    overdue = 0
    due_soon = 0

    for item in compliances:

        status = item[
            "display_status"
        ]

        if status == "Completed":

            completed += 1

        elif status == "Overdue":

            overdue += 1

        elif status in (
            "Due Soon",
            "Due Today"
        ):

            due_soon += 1

        else:

            pending += 1

    return {

        "total":
            total,

        "completed":
            completed,

        "pending":
            pending,

        "overdue":
            overdue,

        "due_soon":
            due_soon
    }

# ============================================================
# INITIALIZE DATABASE WHEN FILE LOADS
# ============================================================

initialize_compliance_database()