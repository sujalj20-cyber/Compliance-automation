import os
import sqlite3
import smtplib
from datetime import datetime, date
from email.message import EmailMessage


# ============================================================
# DATABASE
# ============================================================

DATABASE_PATH = "compliance.db"


def get_connection():
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    return connection


# ============================================================
# EMAIL CONFIGURATION
# ============================================================

SMTP_SERVER = os.getenv("SMTP_SERVER", "smtp.gmail.com")
SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))

EMAIL_SENDER = os.getenv("EMAIL_SENDER")
EMAIL_PASSWORD = os.getenv("EMAIL_PASSWORD")
EMAIL_RECEIVER = os.getenv("EMAIL_RECEIVER")


# ============================================================
# INITIALIZE EMAIL REMINDER TABLE
# ============================================================

def initialize_email_database():

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS email_reminders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            compliance_id INTEGER NOT NULL,
            reminder_type TEXT NOT NULL,
            sent_to TEXT NOT NULL,
            sent_at TEXT NOT NULL,
            UNIQUE(compliance_id, reminder_type, sent_to)
        )
    """)

    connection.commit()
    connection.close()


# ============================================================
# CHECK EMAIL CONFIGURATION
# ============================================================

def email_configured():

    return bool(
        EMAIL_SENDER
        and EMAIL_PASSWORD
        and EMAIL_RECEIVER
    )


# ============================================================
# SEND EMAIL
# ============================================================

def send_email(subject, body):

    if not email_configured():

        return {
            "success": False,
            "message": "Email configuration is missing."
        }

    try:

        message = EmailMessage()

        message["From"] = EMAIL_SENDER
        message["To"] = EMAIL_RECEIVER
        message["Subject"] = subject

        message.set_content(body)

        with smtplib.SMTP(
            SMTP_SERVER,
            SMTP_PORT
        ) as server:

            server.starttls()

            server.login(
                EMAIL_SENDER,
                EMAIL_PASSWORD
            )

            server.send_message(message)

        return {
            "success": True,
            "message": "Email sent successfully."
        }

    except Exception as e:

        return {
            "success": False,
            "message": f"Email sending failed: {str(e)}"
        }


# ============================================================
# CHECK WHETHER REMINDER WAS ALREADY SENT
# ============================================================

def reminder_already_sent(
    compliance_id,
    reminder_type
):

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT id
        FROM email_reminders
        WHERE compliance_id = ?
        AND reminder_type = ?
        AND sent_to = ?
    """, (
        compliance_id,
        reminder_type,
        EMAIL_RECEIVER
    ))

    result = cursor.fetchone()

    connection.close()

    return result is not None


# ============================================================
# RECORD SENT REMINDER
# ============================================================

def record_reminder(
    compliance_id,
    reminder_type
):

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        INSERT OR IGNORE INTO email_reminders
        (
            compliance_id,
            reminder_type,
            sent_to,
            sent_at
        )
        VALUES (?, ?, ?, ?)
    """, (
        compliance_id,
        reminder_type,
        EMAIL_RECEIVER,
        datetime.now().strftime(
            "%Y-%m-%d %H:%M:%S"
        )
    ))

    connection.commit()
    connection.close()


# ============================================================
# SEND COMPLIANCE REMINDER
# ============================================================

def send_compliance_reminder(
    compliance,
    days_before=3
):

    compliance_id = compliance["id"]

    title = compliance["title"]

    due_date_string = compliance["due_date"]

    due_date = datetime.strptime(
        due_date_string,
        "%Y-%m-%d"
    ).date()

    today = date.today()

    days_left = (
        due_date - today
    ).days


    # --------------------------------------------------------
    # Determine reminder type
    # --------------------------------------------------------

    if days_left < 0:

        reminder_type = "overdue"

    elif days_left == 0:

        reminder_type = "due_today"

    elif days_left <= days_before:

        reminder_type = "upcoming"

    else:

        return {
            "success": True,
            "sent": False,
            "message": "No reminder required yet."
        }


    # --------------------------------------------------------
    # Prevent duplicate emails
    # --------------------------------------------------------

    if reminder_already_sent(
        compliance_id,
        reminder_type
    ):

        return {
            "success": True,
            "sent": False,
            "message": "Reminder already sent."
        }


    # --------------------------------------------------------
    # Create email content
    # --------------------------------------------------------

    if reminder_type == "overdue":

        subject = (
            f"⚠️ OVERDUE Compliance Reminder - {title}"
        )

        body = f"""
AI-Powered Tax Compliance System

COMPLIANCE ALERT

The following compliance task is OVERDUE.

Compliance: {title}
Type: {compliance["compliance_type"]}
Period: {compliance["period"]}
Due Date: {due_date_string}
Days Overdue: {abs(days_left)}

Please review and complete this compliance task.

This is an automated notification.
"""

    elif reminder_type == "due_today":

        subject = (
            f"🔴 Compliance Due Today - {title}"
        )

        body = f"""
AI-Powered Tax Compliance System

COMPLIANCE ALERT

The following compliance task is DUE TODAY.

Compliance: {title}
Type: {compliance["compliance_type"]}
Period: {compliance["period"]}
Due Date: {due_date_string}

Please review and complete this compliance task today.

This is an automated notification.
"""

    else:

        subject = (
            f"🔔 Upcoming Compliance Reminder - {title}"
        )

        body = f"""
AI-Powered Tax Compliance System

COMPLIANCE REMINDER

The following compliance task is approaching its due date.

Compliance: {title}
Type: {compliance["compliance_type"]}
Period: {compliance["period"]}
Due Date: {due_date_string}
Days Remaining: {days_left}

Please review and complete the task before the deadline.

This is an automated notification.
"""


    # --------------------------------------------------------
    # Send email
    # --------------------------------------------------------

    result = send_email(
        subject,
        body
    )


    # --------------------------------------------------------
    # Save reminder only if email succeeded
    # --------------------------------------------------------

    if result["success"]:

        record_reminder(
            compliance_id,
            reminder_type
        )

        return {
            "success": True,
            "sent": True,
            "message": "Compliance reminder sent successfully.",
            "reminder_type": reminder_type
        }


    return {
        "success": False,
        "sent": False,
        "message": result["message"]
    }


# ============================================================
# CHECK ALL COMPLIANCES
# ============================================================

def send_all_compliance_reminders(
    days_before=3
):

    initialize_email_database()

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT *
        FROM compliances
        WHERE status != 'Completed'
        ORDER BY due_date ASC
    """)

    compliances = cursor.fetchall()

    connection.close()


    results = []

    for compliance in compliances:

        result = send_compliance_reminder(
            compliance,
            days_before
        )

        results.append({
            "compliance_id": compliance["id"],
            "title": compliance["title"],
            "due_date": compliance["due_date"],
            "result": result
        })


    return results


# ============================================================
# INITIALIZE
# ============================================================

initialize_email_database()