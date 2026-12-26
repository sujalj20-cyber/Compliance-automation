import sqlite3
import os


# ============================================================
# DATABASE PATH
# ============================================================

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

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
# INITIALIZE DATABASE
# ============================================================

def initialize_database():

    connection = sqlite3.connect(DATABASE_PATH)

    cursor = connection.cursor()

    # --------------------------------------------------------
    # USERS TABLE
    # --------------------------------------------------------

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            full_name TEXT NOT NULL,
            email TEXT,
            role TEXT NOT NULL DEFAULT 'client',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # --------------------------------------------------------
    # TRANSACTIONS TABLE
    # --------------------------------------------------------

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            client_id INTEGER,
            transaction_description TEXT NOT NULL,
            amount REAL NOT NULL,
            tax_category TEXT NOT NULL,
            confidence REAL NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # --------------------------------------------------------
    # MIGRATE EXISTING DATABASE
    # Add client_id if the old transactions table
    # was created before client support was added.
    # --------------------------------------------------------

    cursor.execute("""
        PRAGMA table_info(transactions)
    """)

    columns = [
        row[1]
        for row in cursor.fetchall()
    ]

    if "client_id" not in columns:

        cursor.execute("""
            ALTER TABLE transactions
            ADD COLUMN client_id INTEGER
        """)

    # --------------------------------------------------------
    # REVIEW DECISIONS TABLE
    # --------------------------------------------------------

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS review_decisions (
            transaction_id INTEGER PRIMARY KEY,
            final_category TEXT NOT NULL,
            action TEXT NOT NULL,
            reviewed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    connection.commit()

    connection.close()


# ============================================================
# SAVE TRANSACTION
# ============================================================

def save_transaction(
    transaction,
    amount,
    tax_category,
    confidence,
    client_id=None
):

    connection = sqlite3.connect(DATABASE_PATH)

    cursor = connection.cursor()

    cursor.execute("""
        INSERT INTO transactions
        (
            client_id,
            transaction_description,
            amount,
            tax_category,
            confidence
        )
        VALUES (?, ?, ?, ?, ?)
    """, (
        client_id,
        transaction,
        amount,
        tax_category,
        confidence
    ))

    connection.commit()

    connection.close()


# ============================================================
# GET TRANSACTION HISTORY
# ============================================================

def get_transactions():

    connection = sqlite3.connect(DATABASE_PATH)

    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            id,
            transaction_description,
            amount,
            tax_category,
            confidence,
            created_at
        FROM transactions
        ORDER BY id DESC
    """)

    transactions = cursor.fetchall()

    connection.close()

    return transactions


# ============================================================
# GET DASHBOARD STATISTICS
# ============================================================

def get_dashboard_stats():

    connection = sqlite3.connect(DATABASE_PATH)

    cursor = connection.cursor()

    # Total transactions
    cursor.execute("""
        SELECT COUNT(*)
        FROM transactions
    """)

    total_transactions = cursor.fetchone()[0]

    # Total amount
    cursor.execute("""
        SELECT COALESCE(SUM(amount), 0)
        FROM transactions
    """)

    total_amount = cursor.fetchone()[0]

    # Average confidence
    cursor.execute("""
        SELECT COALESCE(AVG(confidence), 0)
        FROM transactions
    """)

    average_confidence = cursor.fetchone()[0]

    # Most common tax category
    cursor.execute("""
        SELECT
            tax_category,
            COUNT(*)
        FROM transactions
        GROUP BY tax_category
        ORDER BY COUNT(*) DESC
        LIMIT 1
    """)

    most_common = cursor.fetchone()

    if most_common:

        most_common_category = most_common[0]

    else:

        most_common_category = "No transactions yet"

    connection.close()

    return {
        "total_transactions": total_transactions,
        "total_amount": round(total_amount, 2),
        "average_confidence": round(
            average_confidence,
            2
        ),
        "most_common_category": most_common_category
    }


# ============================================================
# GET TRANSACTIONS REQUIRING MANUAL REVIEW
# ============================================================

def get_review_transactions():

    connection = sqlite3.connect(DATABASE_PATH)

    connection.row_factory = sqlite3.Row

    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            id,
            transaction_description,
            amount,
            tax_category,
            confidence,
            created_at
        FROM transactions
        WHERE confidence < 80
          AND id NOT IN (
              SELECT transaction_id
              FROM review_decisions
          )
        ORDER BY confidence ASC
    """)

    rows = cursor.fetchall()

    connection.close()

    return [
        dict(row)
        for row in rows
    ]


# ============================================================
# MANUAL REVIEW SYSTEM
# ============================================================

def initialize_review_database():

    connection = sqlite3.connect(DATABASE_PATH)

    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS review_decisions (
            transaction_id INTEGER PRIMARY KEY,
            final_category TEXT NOT NULL,
            action TEXT NOT NULL,
            reviewed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    connection.commit()

    connection.close()


def get_transaction_by_id(
    transaction_id
):

    connection = sqlite3.connect(DATABASE_PATH)

    connection.row_factory = sqlite3.Row

    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            id,
            client_id,
            transaction_description,
            amount,
            tax_category,
            confidence
        FROM transactions
        WHERE id = ?
    """, (
        transaction_id,
    ))

    row = cursor.fetchone()

    connection.close()

    if row:

        return dict(row)

    return None


def save_review_decision(
    transaction_id,
    final_category,
    action
):

    initialize_review_database()

    connection = sqlite3.connect(DATABASE_PATH)

    cursor = connection.cursor()

    cursor.execute("""
        INSERT OR REPLACE INTO review_decisions
        (
            transaction_id,
            final_category,
            action
        )
        VALUES (?, ?, ?)
    """, (
        transaction_id,
        final_category,
        action
    ))

    connection.commit()

    connection.close()


def update_transaction_category(
    transaction_id,
    final_category
):

    connection = sqlite3.connect(DATABASE_PATH)

    cursor = connection.cursor()

    cursor.execute("""
        UPDATE transactions
        SET
            tax_category = ?,
            confidence = 100
        WHERE id = ?
    """, (
        final_category,
        transaction_id
    ))

    connection.commit()

    connection.close()


# ============================================================
# USER / CLIENT AUTHENTICATION
# ============================================================

def initialize_users_database():

    connection = sqlite3.connect(DATABASE_PATH)

    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            full_name TEXT NOT NULL,
            email TEXT,
            role TEXT NOT NULL DEFAULT 'client',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    connection.commit()

    connection.close()


def create_user(
    username,
    password_hash,
    full_name,
    email,
    role="client"
):

    initialize_users_database()

    connection = sqlite3.connect(DATABASE_PATH)

    cursor = connection.cursor()

    try:

        cursor.execute("""
            INSERT INTO users
            (
                username,
                password_hash,
                full_name,
                email,
                role
            )
            VALUES (?, ?, ?, ?, ?)
        """, (
            username,
            password_hash,
            full_name,
            email,
            role
        ))

        connection.commit()

        return True

    except sqlite3.IntegrityError:

        return False

    finally:

        connection.close()


def get_user_by_username(
    username
):

    initialize_users_database()

    connection = sqlite3.connect(DATABASE_PATH)

    connection.row_factory = sqlite3.Row

    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            id,
            username,
            password_hash,
            full_name,
            email,
            role
        FROM users
        WHERE username = ?
    """, (
        username,
    ))

    row = cursor.fetchone()

    connection.close()

    if row:

        return dict(row)

    return None


# ============================================================
# CLIENT TRANSACTIONS
# ============================================================

def get_transactions_for_client(
    client_id
):

    connection = sqlite3.connect(DATABASE_PATH)

    connection.row_factory = sqlite3.Row

    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            id,
            transaction_description,
            amount,
            tax_category,
            confidence,
            created_at
        FROM transactions
        WHERE client_id = ?
        ORDER BY id DESC
    """, (
        client_id,
    ))

    rows = cursor.fetchall()

    connection.close()

    return [
        dict(row)
        for row in rows
    ]


# ============================================================
# OPTIONAL: GET CLIENT TRANSACTION SUMMARY
# Useful for the client dashboard.
# ============================================================

def get_client_transaction_summary(
    client_id
):

    connection = sqlite3.connect(DATABASE_PATH)

    cursor = connection.cursor()

    cursor.execute("""
        SELECT COUNT(*)
        FROM transactions
        WHERE client_id = ?
    """, (
        client_id,
    ))

    total_transactions = cursor.fetchone()[0]

    cursor.execute("""
        SELECT COALESCE(SUM(amount), 0)
        FROM transactions
        WHERE client_id = ?
    """, (
        client_id,
    ))

    total_amount = cursor.fetchone()[0]

    cursor.execute("""
        SELECT COUNT(*)
        FROM transactions
        WHERE client_id = ?
          AND confidence < 80
    """, (
        client_id,
    ))

    manual_review_count = cursor.fetchone()[0]

    connection.close()

    return {
        "total_transactions": total_transactions,
        "total_amount": round(
            total_amount,
            2
        ),
        "manual_review_count": manual_review_count
    }


# ============================================================
# INITIALIZE ALL DATABASE TABLES
# ============================================================

initialize_database()
initialize_users_database()
initialize_review_database()
