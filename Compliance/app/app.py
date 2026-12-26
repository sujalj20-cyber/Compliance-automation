import os
import sys
import sqlite3
import joblib
import pandas as pd

# ============================================================
# PROJECT PATH
# ============================================================

BASE_DIR = os.path.dirname(
    os.path.dirname(
        os.path.abspath(__file__)
    )
)

if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

# ============================================================
# FLASK
# ============================================================

from flask import (
    Flask,
    render_template,
    request,
    jsonify,
    redirect,
    url_for,
    session
)

from werkzeug.security import (
    generate_password_hash,
    check_password_hash
)

# ============================================================
# PROJECT MODULES
# ============================================================

from agents.compliance_automation_agent import automate_compliance

from database import (
    initialize_database,
    save_transaction,
    get_transactions,
    get_review_transactions,
    get_transaction_by_id,
    save_review_decision,
    update_transaction_category,
    create_user,
    get_user_by_username,
    get_transactions_for_client
)

from compliance import (
    add_compliance,
    get_all_compliances,
    get_compliances_for_client,
    delete_compliance,
    get_compliance_summary,
    get_client_compliance_summary
)

# ============================================================
# FLASK APPLICATION
# ============================================================

app = Flask(__name__)

app.secret_key = os.getenv(
    "FLASK_SECRET_KEY",
    "dev-secret-key-change-this"
)

# ============================================================
# INITIALIZE DATABASE
# ============================================================

try:
    initialize_database()
    print("Database initialized successfully.")
except Exception as e:
    print(
        "Database initialization error:",
        e
    )

# ============================================================
# LOAD MACHINE LEARNING MODEL
# ============================================================

MODEL_PATH = os.path.join(
    BASE_DIR,
    "models",
    "tax_bifurcation_model.joblib"
)

try:

    model_package = joblib.load(
        MODEL_PATH
    )

    model = model_package["model"]
    vectorizer = model_package["vectorizer"]

    print(
        "Machine learning model loaded successfully."
    )

    print(
        "Model path:",
        MODEL_PATH
    )

except Exception as e:

    model = None
    vectorizer = None

    print(
        "ERROR: Could not load machine learning model."
    )

    print(
        "Reason:",
        e
    )

# ============================================================
# COMPLIANCE AUTOMATION HELPER
# ============================================================

def create_automated_compliance(
    prediction,
    client_id=None
):

    try:

        result = automate_compliance(
            prediction
        )

        print(
            "Compliance automation result:",
            result
        )

        return result

    except Exception as e:

        print(
            "Compliance automation error:",
            e
        )

        return {
            "success": False,
            "message":
                f"Compliance automation failed: {str(e)}"
        }

# ============================================================
# HOME / CLASSIFICATION PAGE
# ============================================================

@app.route("/")
def home():

    return render_template(
        "index.html"
    )

# ============================================================
# HEALTH CHECK
# ============================================================

@app.route("/health")
def health():

    if (
        model is not None
        and vectorizer is not None
    ):

        return jsonify({
            "status": "OK",
            "message":
                "AI Tax Compliance System is running.",
            "model_loaded": True
        })

    return jsonify({
        "status": "ERROR",
        "message":
            "Application is running but ML model is not loaded.",
        "model_loaded": False
    }), 500

# ============================================================
# SINGLE TRANSACTION PREDICTION
# ============================================================

@app.route(
    "/predict",
    methods=["POST"]
)
def predict():

    try:

        # ----------------------------------------------------
        # CHECK MODEL
        # ----------------------------------------------------

        if (
            model is None
            or vectorizer is None
        ):

            return jsonify({
                "success": False,
                "error":
                    "Machine learning model is not available."
            }), 500

        # ----------------------------------------------------
        # READ REQUEST
        # ----------------------------------------------------

        data = request.get_json(
            silent=True
        )

        if not data:

            return jsonify({
                "success": False,
                "error":
                    "No transaction data received."
            }), 400

        transaction = str(
            data.get(
                "transaction",
                ""
            )
        ).strip()

        amount = data.get(
            "amount",
            ""
        )

        # ----------------------------------------------------
        # VALIDATE TRANSACTION
        # ----------------------------------------------------

        if not transaction:

            return jsonify({
                "success": False,
                "error":
                    "Please enter a transaction description."
            }), 400

        # ----------------------------------------------------
        # VALIDATE AMOUNT
        # ----------------------------------------------------

        if (
            amount == ""
            or amount is None
        ):

            return jsonify({
                "success": False,
                "error":
                    "Please enter the transaction amount."
            }), 400

        try:

            amount = float(
                amount
            )

        except (
            ValueError,
            TypeError
        ):

            return jsonify({
                "success": False,
                "error":
                    "Please enter a valid transaction amount."
            }), 400

        if amount < 0:

            return jsonify({
                "success": False,
                "error":
                    "Transaction amount cannot be negative."
            }), 400

        # ----------------------------------------------------
        # TF-IDF
        # ----------------------------------------------------

        transaction_tfidf = (
            vectorizer.transform(
                [transaction]
            )
        )

        # ----------------------------------------------------
        # PREDICTION
        # ----------------------------------------------------

        prediction = model.predict(
            transaction_tfidf
        )[0]

        # ----------------------------------------------------
        # CONFIDENCE
        # ----------------------------------------------------

        probabilities = (
            model.predict_proba(
                transaction_tfidf
            )
        )

        confidence = (
            probabilities.max(
                axis=1
            )[0] * 100
        )

        confidence = round(
            confidence,
            2
        )

        # ----------------------------------------------------
        # REVIEW STATUS
        # ----------------------------------------------------

        if confidence < 80:

            review_status = (
                "Manual Review Required"
            )

        else:

            review_status = (
                "Automatically Classified"
            )

        # ----------------------------------------------------
        # SAVE
        # ----------------------------------------------------

        save_transaction(
            transaction,
            amount,
            prediction,
            confidence,
            session.get("user_id")
        )

        # ----------------------------------------------------
        # COMPLIANCE AUTOMATION
        # ----------------------------------------------------

        if confidence >= 80:

            compliance_result = (
                create_automated_compliance(
                    prediction
                )
            )

        else:

            compliance_result = {
                "success": True,
                "message":
                    "Waiting for manual review"
            }

        # ----------------------------------------------------
        # RESPONSE
        # ----------------------------------------------------

        return jsonify({
            "success": True,
            "transaction":
                transaction,
            "amount":
                round(
                    amount,
                    2
                ),
            "predicted_category":
                prediction,
            "confidence":
                confidence,
            "review_status":
                review_status,
            "compliance":
                compliance_result
        })

    except Exception as e:

        print(
            "Prediction error:",
            e
        )

        return jsonify({
            "success": False,
            "error":
                str(e)
        }), 500

# ============================================================
# BULK CSV UPLOAD PAGE
# ============================================================

@app.route("/bulk-upload")
def bulk_upload():

    return render_template(
        "bulk_upload.html"
    )

# ============================================================
# BULK CSV PROCESSING
# ============================================================

@app.route(
    "/bulk-upload",
    methods=["POST"]
)
def bulk_upload_process():

    try:

        # ----------------------------------------------------
        # CHECK MODEL
        # ----------------------------------------------------

        if (
            model is None
            or vectorizer is None
        ):

            return render_template(
                "bulk_upload.html",
                error=(
                    "Machine learning model is not available."
                )
            )

        # ----------------------------------------------------
        # CHECK FILE
        # ----------------------------------------------------

        if "file" not in request.files:

            return render_template(
                "bulk_upload.html",
                error=(
                    "Please select a CSV file."
                )
            )

        file = request.files[
            "file"
        ]

        if file.filename == "":

            return render_template(
                "bulk_upload.html",
                error=(
                    "Please select a CSV file."
                )
            )

        # ----------------------------------------------------
        # FILE TYPE
        # ----------------------------------------------------

        if not file.filename.lower().endswith(
            ".csv"
        ):

            return render_template(
                "bulk_upload.html",
                error=(
                    "Only CSV files are supported."
                )
            )

        # ----------------------------------------------------
        # READ CSV
        # ----------------------------------------------------

        try:

            df = pd.read_csv(
                file
            )

        except Exception as e:

            return render_template(
                "bulk_upload.html",
                error=(
                    f"Could not read CSV file: {str(e)}"
                )
            )

        # ----------------------------------------------------
        # FIND TRANSACTION COLUMN
        # ----------------------------------------------------

        transaction_column = None

        possible_transaction_columns = [
            "Particulars",
            "Transaction",
            "transaction",
            "Description",
            "description",
            "Transaction Description"
        ]

        for column in (
            possible_transaction_columns
        ):

            if column in df.columns:

                transaction_column = (
                    column
                )

                break

        if transaction_column is None:

            return render_template(
                "bulk_upload.html",
                error=(
                    "Transaction description column "
                    "not found. Use 'Particulars' "
                    "or 'Transaction'."
                )
            )

        # ----------------------------------------------------
        # FIND AMOUNT COLUMN
        # ----------------------------------------------------

        amount_column = None

        possible_amount_columns = [
            "Amount",
            "amount",
            "Transaction Amount"
        ]

        for column in (
            possible_amount_columns
        ):

            if column in df.columns:

                amount_column = (
                    column
                )

                break

        if amount_column is None:

            return render_template(
                "bulk_upload.html",
                error=(
                    "Amount column not found. "
                    "Please include an 'Amount' column."
                )
            )

        # ----------------------------------------------------
        # EMPTY ROWS
        # ----------------------------------------------------

        df = df.dropna(
            how="all"
        )

        if len(df) == 0:

            return render_template(
                "bulk_upload.html",
                error=(
                    "The uploaded CSV contains no data."
                )
            )

        # ----------------------------------------------------
        # CURRENT CLIENT
        # ----------------------------------------------------

        client_id = session.get(
            "user_id"
        )

        # ----------------------------------------------------
        # PROCESS
        # ----------------------------------------------------

        results = []

        successful = 0
        failed = 0

        for index, row in df.iterrows():

            transaction_value = row[
                transaction_column
            ]

            amount_value = row[
                amount_column
            ]

            # ------------------------------------------------
            # DESCRIPTION VALIDATION
            # ------------------------------------------------

            if pd.isna(
                transaction_value
            ):

                failed += 1

                results.append({
                    "row":
                        index + 2,
                    "transaction":
                        "Missing description",
                    "amount":
                        "-",
                    "category":
                        "-",
                    "confidence":
                        "-",
                    "status":
                        "Error"
                })

                continue

            transaction = str(
                transaction_value
            ).strip()

            if not transaction:

                failed += 1

                results.append({
                    "row":
                        index + 2,
                    "transaction":
                        "Empty description",
                    "amount":
                        "-",
                    "category":
                        "-",
                    "confidence":
                        "-",
                    "status":
                        "Error"
                })

                continue

            # ------------------------------------------------
            # AMOUNT VALIDATION
            # ------------------------------------------------

            try:

                amount = float(
                    amount_value
                )

            except (
                ValueError,
                TypeError
            ):

                failed += 1

                results.append({
                    "row":
                        index + 2,
                    "transaction":
                        transaction,
                    "amount":
                        str(amount_value),
                    "category":
                        "-",
                    "confidence":
                        "-",
                    "status":
                        "Invalid Amount"
                })

                continue

            if amount < 0:

                failed += 1

                results.append({
                    "row":
                        index + 2,
                    "transaction":
                        transaction,
                    "amount":
                        amount,
                    "category":
                        "-",
                    "confidence":
                        "-",
                    "status":
                        "Negative Amount"
                })

                continue

            # ------------------------------------------------
            # AI CLASSIFICATION
            # ------------------------------------------------

            try:

                features = (
                    vectorizer.transform(
                        [transaction]
                    )
                )

                prediction = (
                    model.predict(
                        features
                    )[0]
                )

                probabilities = (
                    model.predict_proba(
                        features
                    )
                )

                confidence = (
                    probabilities.max(
                        axis=1
                    )[0] * 100
                )

                confidence = round(
                    confidence,
                    2
                )

                # --------------------------------------------
                # REVIEW STATUS
                # --------------------------------------------

                if confidence < 80:

                    status = (
                        "Manual Review Required"
                    )

                else:

                    status = (
                        "Automatically Classified"
                    )

                # --------------------------------------------
                # SAVE TRANSACTION
                # --------------------------------------------

                save_transaction(
                    transaction,
                    amount,
                    prediction,
                    confidence,
                    client_id
                )

                # --------------------------------------------
                # COMPLIANCE AUTOMATION
                # --------------------------------------------

                if confidence >= 80:

                    compliance_result = (
                        create_automated_compliance(
                            prediction
                        )
                    )

                else:

                    compliance_result = {
                        "success": True,
                        "message":
                            "Waiting for manual review"
                    }

                successful += 1

                results.append({
                    "row":
                        index + 2,
                    "transaction":
                        transaction,
                    "amount":
                        amount,
                    "category":
                        prediction,
                    "confidence":
                        confidence,
                    "status":
                        status,
                    "compliance":
                        compliance_result
                })

            except Exception as e:

                failed += 1

                results.append({
                    "row":
                        index + 2,
                    "transaction":
                        transaction,
                    "amount":
                        amount,
                    "category":
                        "-",
                    "confidence":
                        "-",
                    "status":
                        f"Error: {str(e)}"
                })

        # ----------------------------------------------------
        # RETURN RESULTS
        # ----------------------------------------------------

        return render_template(
            "bulk_upload.html",
            results=results,
            total=len(df),
            successful=successful,
            failed=failed
        )

    except Exception as e:

        print(
            "Bulk upload error:",
            e
        )

        return render_template(
            "bulk_upload.html",
            error=(
                f"Unexpected error: {str(e)}"
            )
        )

# ============================================================
# LOGIN
# ============================================================

@app.route(
    "/login",
    methods=["GET", "POST"]
)
def login():

    if request.method == "GET":

        return render_template(
            "login.html"
        )

    username = request.form.get(
        "username",
        ""
    ).strip()

    password = request.form.get(
        "password",
        ""
    )

    if not username or not password:

        return render_template(
            "login.html",
            error=
                "Please enter username and password."
        )

    user = get_user_by_username(
        username
    )

    if not user:

        return render_template(
            "login.html",
            error=
                "Invalid username or password."
        )

    if not check_password_hash(
        user["password_hash"],
        password
    ):

        return render_template(
            "login.html",
            error=
                "Invalid username or password."
        )

    session["user_id"] = (
        user["id"]
    )

    session["username"] = (
        user["username"]
    )

    session["full_name"] = (
        user["full_name"]
    )

    session["role"] = (
        user["role"]
    )

    if user["role"] == "admin":

        return redirect(
            url_for("dashboard")
        )

    return redirect(
        url_for("client_dashboard")
    )

# ============================================================
# LOGOUT
# ============================================================

@app.route("/logout")
def logout():

    session.clear()

    return redirect(
        url_for("login")
    )

# ============================================================
# CLIENT DASHBOARD
# ============================================================

@app.route("/client-dashboard")
def client_dashboard():

    if "user_id" not in session:

        return redirect(
            url_for("login")
        )

    if session.get("role") != "client":

        return redirect(
            url_for("dashboard")
        )

    summary = get_client_transaction_summary_safe(
        session["user_id"]
    )

    return render_template(
        "client_dashboard.html",
        username=session.get(
            "username"
        ),
        full_name=session.get(
            "full_name"
        ),
        summary=summary
    )
# ============================================================
# CLIENT COMPLIANCE
# ============================================================

@app.route("/client-compliance")
def client_compliance():

    if "user_id" not in session:

        return redirect(
            url_for("login")
        )

    if session.get("role") != "client":

        return redirect(
            url_for("dashboard")
        )

    compliances = get_compliances_for_client(
        session["user_id"]
    )

    summary = get_client_compliance_summary(
        session["user_id"]
    )

    return render_template(
        "client_compliance.html",
        compliances=compliances,
        summary=summary
    )
# ============================================================
# CLIENT TRANSACTIONS
# ============================================================

@app.route("/client-transactions")
def client_transactions():

    if "user_id" not in session:

        return redirect(
            url_for("login")
        )

    if session.get("role") != "client":

        return redirect(
            url_for("dashboard")
        )

    transactions = (
        get_transactions_for_client(
            session["user_id"]
        )
    )

    return render_template(
        "client_transactions.html",
        transactions=transactions
    )

# ============================================================
# SAFE CLIENT SUMMARY HELPER
# ============================================================

def get_client_transaction_summary_safe(
    client_id
):

    connection = sqlite3.connect(
        os.path.join(
            BASE_DIR,
            "data",
            "compliance.db"
        )
    )

    cursor = connection.cursor()

    cursor.execute("""
        SELECT COUNT(*)
        FROM transactions
        WHERE client_id = ?
    """, (
        client_id,
    ))

    total_transactions = (
        cursor.fetchone()[0]
    )

    cursor.execute("""
        SELECT COALESCE(SUM(amount), 0)
        FROM transactions
        WHERE client_id = ?
    """, (
        client_id,
    ))

    total_amount = (
        cursor.fetchone()[0]
    )

    cursor.execute("""
        SELECT COUNT(*)
        FROM transactions
        WHERE client_id = ?
          AND confidence < 80
    """, (
        client_id,
    ))

    manual_review_count = (
        cursor.fetchone()[0]
    )

    connection.close()

    return {
        "total_transactions":
            total_transactions,
        "total_amount":
            round(
                total_amount,
                2
            ),
        "manual_review_count":
            manual_review_count
    }

# ============================================================
# MANUAL REVIEW CENTER
# ============================================================

@app.route("/review")
def review():

    review_transactions = (
        get_review_transactions()
    )

    if model is not None:

        categories = sorted(
            model.classes_.tolist()
        )

    else:

        categories = []

    return render_template(
        "review.html",
        transactions=
            review_transactions,
        categories=
            categories
    )

# ============================================================
# APPROVE AI PREDICTION
# ============================================================

@app.route(
    "/review/approve/<int:transaction_id>",
    methods=["POST"]
)
def approve_review(
    transaction_id
):

    transaction = (
        get_transaction_by_id(
            transaction_id
        )
    )

    if not transaction:

        return (
            "Transaction not found.",
            404
        )

    final_category = (
        transaction[
            "tax_category"
        ]
    )

    update_transaction_category(
        transaction_id,
        final_category
    )

    save_review_decision(
        transaction_id,
        final_category,
        "Approved"
    )

    create_automated_compliance(
        final_category
    )

    print(
        "Review approved:",
        transaction_id,
        final_category
    )

    return redirect(
        url_for("review")
    )

# ============================================================
# CHANGE CATEGORY AND APPROVE
# ============================================================

@app.route(
    "/review/change/<int:transaction_id>",
    methods=["POST"]
)
def change_review(
    transaction_id
):

    transaction = (
        get_transaction_by_id(
            transaction_id
        )
    )

    if not transaction:

        return (
            "Transaction not found.",
            404
        )

    final_category = request.form.get(
        "category",
        ""
    ).strip()

    if not final_category:

        return (
            "Please select a category.",
            400
        )

    update_transaction_category(
        transaction_id,
        final_category
    )

    save_review_decision(
        transaction_id,
        final_category,
        "Category Changed"
    )

    create_automated_compliance(
        final_category
    )

    print(
        "Review category changed:",
        transaction_id,
        final_category
    )

    return redirect(
        url_for("review")
    )

# ============================================================
# TRANSACTION HISTORY
# ============================================================

@app.route("/history")
def history():

    try:

        transactions = (
            get_transactions()
        )

        return render_template(
            "history.html",
            transactions=
                transactions
        )

    except Exception as e:

        return f"""
        <h1>Transaction History Error</h1>
        <p>{str(e)}</p>
        """, 500

# ============================================================
# TRANSACTIONS API
# ============================================================

@app.route("/transactions")
def transactions():

    try:

        rows = get_transactions()

        transactions_list = []

        for row in rows:

            transactions_list.append({

                "id":
                    row[0],

                "transaction":
                    row[1],

                "amount":
                    row[2],

                "tax_category":
                    row[3],

                "confidence":
                    row[4],

                "created_at":
                    row[5]

            })

        return jsonify(
            transactions_list
        )

    except Exception as e:

        return jsonify({

            "success":
                False,

            "error":
                str(e)

        }), 500

# ============================================================
# DASHBOARD
# ============================================================

@app.route("/dashboard")
def dashboard():

    try:

        rows = get_transactions()

        total_transactions = len(
            rows
        )

        total_amount = 0

        total_confidence = 0

        category_counts = {}

        category_amounts = {}

        low_confidence_transactions = []

        recent_transactions = []

        for row in rows:

            transaction_id = row[0]

            transaction = row[1]

            amount = float(
                row[2] or 0
            )

            category = row[3]

            confidence = float(
                row[4] or 0
            )

            created_at = row[5]

            total_amount += amount

            total_confidence += (
                confidence
            )

            category_counts[
                category
            ] = (
                category_counts.get(
                    category,
                    0
                ) + 1
            )

            category_amounts[
                category
            ] = (
                category_amounts.get(
                    category,
                    0
                ) + amount
            )

            if confidence < 80:

                low_confidence_transactions.append({

                    "id":
                        transaction_id,

                    "transaction":
                        transaction,

                    "amount":
                        amount,

                    "category":
                        category,

                    "confidence":
                        confidence,

                    "created_at":
                        created_at

                })

            recent_transactions.append({

                "id":
                    transaction_id,

                "transaction":
                    transaction,

                "amount":
                    amount,

                "category":
                    category,

                "confidence":
                    confidence,

                "created_at":
                    created_at

            })

        if total_transactions > 0:

            average_confidence = (
                total_confidence
                /
                total_transactions
            )

        else:

            average_confidence = 0

        if category_counts:

            most_common_category = max(
                category_counts,
                key=category_counts.get
            )

        else:

            most_common_category = (
                "No transactions yet"
            )

        recent_transactions = (
            recent_transactions[:10]
        )

        low_confidence_transactions = (
            low_confidence_transactions[:10]
        )

        return render_template(
            "dashboard.html",
            total_transactions=
                total_transactions,
            total_amount=
                total_amount,
            average_confidence=
                average_confidence,
            most_common_category=
                most_common_category,
            category_counts=
                category_counts,
            category_amounts=
                category_amounts,
            low_confidence_transactions=
                low_confidence_transactions,
            recent_transactions=
                recent_transactions
        )

    except Exception as e:

        return f"""
        <h1>Dashboard Error</h1>
        <p>{str(e)}</p>
        """, 500

# ============================================================
# DASHBOARD DATA API
# ============================================================

@app.route("/dashboard-data")
def dashboard_data():

    try:

        rows = get_transactions()

        total_transactions = len(
            rows
        )

        total_amount = 0

        total_confidence = 0

        category_counts = {}

        category_amounts = {}

        low_confidence_count = 0

        for row in rows:

            amount = float(
                row[2] or 0
            )

            category = row[3]

            confidence = float(
                row[4] or 0
            )

            total_amount += amount

            total_confidence += (
                confidence
            )

            category_counts[
                category
            ] = (
                category_counts.get(
                    category,
                    0
                ) + 1
            )

            category_amounts[
                category
            ] = (
                category_amounts.get(
                    category,
                    0
                ) + amount
            )

            if confidence < 80:

                low_confidence_count += 1

        if total_transactions > 0:

            average_confidence = (
                total_confidence
                /
                total_transactions
            )

        else:

            average_confidence = 0

        if category_counts:

            most_common_category = max(
                category_counts,
                key=category_counts.get
            )

        else:

            most_common_category = (
                "No transactions yet"
            )

        return jsonify({

            "success":
                True,

            "total_transactions":
                total_transactions,

            "total_amount":
                round(
                    total_amount,
                    2
                ),

            "average_confidence":
                round(
                    average_confidence,
                    2
                ),

            "most_common_category":
                most_common_category,

            "category_counts":
                category_counts,

            "category_amounts":
                category_amounts,

            "low_confidence_count":
                low_confidence_count

        })

    except Exception as e:

        return jsonify({

            "success":
                False,

            "error":
                str(e)

        }), 500

# ============================================================
# COMPLIANCE MANAGEMENT
# ============================================================

@app.route("/compliance")
def compliance():

    try:

        compliances = (
            get_all_compliances()
        )

        summary = (
            get_compliance_summary()
        )

        return render_template(
            "compliance.html",
            compliances=
                compliances,
            summary=
                summary
        )

    except Exception as e:

        return f"""
        <h1>Compliance Management Error</h1>
        <p>{str(e)}</p>
        """, 500

# ============================================================
# ADD COMPLIANCE
# ============================================================

@app.route(
    "/add-compliance",
    methods=["POST"]
)
def add_compliance_route():

    try:

        compliance_type = (
            request.form.get(
                "compliance_type"
            )
        )

        title = (
            request.form.get(
                "title"
            )
        )

        period = (
            request.form.get(
                "period"
            )
        )

        due_date = (
            request.form.get(
                "due_date"
            )
        )

        status = (
            request.form.get(
                "status"
            )
        )

        notes = (
            request.form.get(
                "notes"
            )
        )

        if (
            not compliance_type
            or not title
            or not period
            or not due_date
        ):

            return jsonify({

                "success":
                    False,

                "message":
                    "Please fill all required fields."

            }), 400

        if not status:

            status = "Pending"

        add_compliance(
            compliance_type,
            title,
            period,
            due_date,
            status,
            notes,
            session.get("user_id")
        )

        return jsonify({

            "success":
                True,

            "message":
                "Compliance added successfully."

        })

    except Exception as e:

        return jsonify({

            "success":
                False,

            "message":
                str(e)

        }), 500

# ============================================================
# DELETE COMPLIANCE
# ============================================================

@app.route(
    "/delete-compliance/<int:compliance_id>",
    methods=["POST"]
)
def delete_compliance_route(
    compliance_id
):

    try:

        delete_compliance(
            compliance_id
        )

        return jsonify({

            "success":
                True,

            "message":
                "Compliance deleted successfully."

        })

    except Exception as e:

        return jsonify({

            "success":
                False,

            "message":
                str(e)

        }), 500

# ============================================================
# RUN APPLICATION
# ============================================================

if __name__ == "__main__":

    print()

    print("=" * 60)

    print(
        "AI-POWERED TAX COMPLIANCE SYSTEM"
    )

    print("=" * 60)

    print(
        "Starting Flask application..."
    )

    print(
        "Open: http://127.0.0.1:5000"
    )

    print("=" * 60)

    print()

    app.run(
        debug=True,
        host="127.0.0.1",
        port=5000
    )