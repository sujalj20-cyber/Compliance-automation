from datetime import date, timedelta

from compliance import add_compliance, get_all_compliances


# ============================================================
# COMPLIANCE AUTOMATION RULES
# ============================================================


def get_next_month_7th(transaction_date):
    """
    Returns the 7th day of the following month.

    Special case:
    TDS deducted in March is generally deposited by 30 April
    for non-government deductors.
    """

    year = transaction_date.year
    month = transaction_date.month

    # March -> April 30
    if month == 3:
        return date(year, 4, 30)

    # December -> January 7 of next year
    if month == 12:
        return date(year + 1, 1, 7)

    # Normal case -> 7th of next month
    return date(year, month + 1, 7)


def get_next_advance_tax_date(today):
    """
    Returns the next standard advance-tax installment date.
    """

    year = today.year

    installment_dates = [
        date(year, 6, 15),
        date(year, 9, 15),
        date(year, 12, 15),
        date(year + 1, 3, 15)
    ]

    for installment_date in installment_dates:
        if installment_date >= today:
            return installment_date

    return date(year + 1, 6, 15)


def get_next_month_11th(transaction_date):
    """
    Returns the 11th day of the following month.
    Used for monthly GSTR-1 review.
    """

    year = transaction_date.year
    month = transaction_date.month

    # December -> January 11 of next year
    if month == 12:
        return date(year + 1, 1, 11)

    return date(year, month + 1, 11)


def get_next_month_20th(transaction_date):
    """
    Returns the 20th day of the following month.
    Used for monthly GSTR-3B review.
    """

    year = transaction_date.year
    month = transaction_date.month

    # December -> January 20 of next year
    if month == 12:
        return date(year + 1, 1, 20)

    return date(year, month + 1, 20)


# ============================================================
# PERIOD
# ============================================================


def get_period(transaction_date):
    """
    Returns the month and year.

    Example:
    September 2026
    """

    return transaction_date.strftime("%B %Y")


# ============================================================
# CREATE COMPLIANCE TASK
# ============================================================


def create_compliance_task(
    compliance_type,
    title,
    period,
    due_date,
    notes
):
    """
    Creates a compliance task in the compliance database.

    Duplicate prevention:
    A task with the same title and same period
    will not be created again.
    """

    # --------------------------------------------------------
    # CHECK EXISTING COMPLIANCE TASKS
    # --------------------------------------------------------

    existing = get_all_compliances()

    for row in existing:

        try:

            # get_all_compliances() returns dictionaries.
            # Therefore we must access values using column names.

            existing_title = str(
                row.get("title", "")
            ).strip()

            existing_period = str(
                row.get("period", "")
            ).strip()

            # ------------------------------------------------
            # DUPLICATE CHECK
            # ------------------------------------------------

            if (
                existing_title == title.strip()
                and existing_period == period.strip()
            ):

                return {
                    "created": False,
                    "title": title,
                    "due_date": due_date.strftime("%Y-%m-%d"),
                    "message": "Compliance task already exists."
                }

        except Exception:
            # If one database row has an unexpected format,
            # continue checking the remaining rows.
            continue

    # --------------------------------------------------------
    # CREATE NEW COMPLIANCE TASK
    # --------------------------------------------------------

    add_compliance(
        compliance_type,
        title,
        period,
        due_date.strftime("%Y-%m-%d"),
        "Pending",
        notes
    )

    return {
        "created": True,
        "title": title,
        "due_date": due_date.strftime("%Y-%m-%d"),
        "message": "Compliance task created successfully."
    }


# ============================================================
# MAIN AUTOMATION FUNCTION
# ============================================================


def automate_compliance(tax_category):
    """
    Determines which compliance task should be created
    based on the AI-predicted tax category.
    """

    # Get today's date
    today = date.today()

    # Current month and year
    period = get_period(today)

    # ========================================================
    # TDS
    # ========================================================

    if tax_category == "TDS":

        due_date = get_next_month_7th(today)

        return create_compliance_task(
            "TDS",
            "TDS Payment Review",
            period,
            due_date,
            (
                "Automatically created from AI transaction "
                "classification. Verify TDS deduction and "
                "deposit requirements."
            )
        )

    # ========================================================
    # ADVANCE TAX
    # ========================================================

    if tax_category == "Advance Tax":

        due_date = get_next_advance_tax_date(today)

        return create_compliance_task(
            "Income Tax",
            "Advance Tax Review",
            period,
            due_date,
            (
                "Automatically created from AI transaction "
                "classification. Review advance-tax liability "
                "and applicable installment."
            )
        )

    # ========================================================
    # BUSINESS / PROFESSION
    # ========================================================

    if tax_category == "Business / Profession":

        gstr1_date = get_next_month_11th(today)

        return create_compliance_task(
            "GST",
            "GSTR-1 Review",
            period,
            gstr1_date,
            (
                "Automatically suggested from business/profession "
                "transaction. Applicable where GST registration "
                "and monthly GSTR-1 filing apply."
            )
        )

    # ========================================================
    # CAPITAL GAINS
    # ========================================================

    if tax_category == "Capital Gains":

        # Internal review deadline.
        # This is NOT a universal statutory filing deadline.

        due_date = today + timedelta(days=30)

        return create_compliance_task(
            "Income Tax",
            "Capital Gains ITR Review",
            period,
            due_date,
            (
                "Automatically created from capital-gains "
                "classification. Review sale details, gains, "
                "and supporting documents for ITR preparation."
            )
        )

    # ========================================================
    # HOUSE PROPERTY
    # ========================================================

    if tax_category == "House Property":

        # Internal review deadline.
        due_date = today + timedelta(days=30)

        return create_compliance_task(
            "Income Tax",
            "House Property ITR Review",
            period,
            due_date,
            (
                "Automatically created from house-property "
                "classification. Review rental income and "
                "supporting property documents."
            )
        )

    # ========================================================
    # SALARY
    # ========================================================

    if tax_category == "Salary":

        # Internal review deadline.
        due_date = today + timedelta(days=30)

        return create_compliance_task(
            "Income Tax",
            "Salary ITR Review",
            period,
            due_date,
            (
                "Automatically created from salary classification. "
                "Review salary income and supporting documents."
            )
        )

    # ========================================================
    # SALARY - HRA
    # ========================================================

    if tax_category == "Salary - HRA":

        # Internal review deadline.
        due_date = today + timedelta(days=30)

        return create_compliance_task(
            "Income Tax",
            "HRA Documentation Review",
            period,
            due_date,
            (
                "Automatically created from HRA classification. "
                "Review rent receipts and supporting HRA documents."
            )
        )

    # ========================================================
    # 80C LIC
    # ========================================================

    if tax_category == "80C LIC":

        # Internal review deadline.
        due_date = today + timedelta(days=30)

        return create_compliance_task(
            "Income Tax",
            "80C LIC Documentation Review",
            period,
            due_date,
            (
                "Automatically created from LIC premium "
                "classification. Verify premium documents "
                "for ITR deduction reporting."
            )
        )

    # ========================================================
    # 80C PPF
    # ========================================================

    if tax_category == "80C PPF":

        # Internal review deadline.
        due_date = today + timedelta(days=30)

        return create_compliance_task(
            "Income Tax",
            "80C PPF Documentation Review",
            period,
            due_date,
            (
                "Automatically created from PPF classification. "
                "Verify PPF contribution documents."
            )
        )

    # ========================================================
    # 80D
    # ========================================================

    if tax_category == "80D Medical Insurance":

        # Internal review deadline.
        due_date = today + timedelta(days=30)

        return create_compliance_task(
            "Income Tax",
            "80D Medical Insurance Review",
            period,
            due_date,
            (
                "Automatically created from medical-insurance "
                "classification. Verify premium documents."
            )
        )

    # ========================================================
    # 80G
    # ========================================================

    if tax_category == "80G Donation":

        # Internal review deadline.
        due_date = today + timedelta(days=30)

        return create_compliance_task(
            "Income Tax",
            "80G Donation Documentation Review",
            period,
            due_date,
            (
                "Automatically created from donation classification. "
                "Verify donation receipts and eligibility."
            )
        )

    # ========================================================
    # 80TTA
    # ========================================================

    if tax_category == "80TTA Savings Interest":

        # Internal review deadline.
        due_date = today + timedelta(days=30)

        return create_compliance_task(
            "Income Tax",
            "80TTA Savings Interest Review",
            period,
            due_date,
            (
                "Automatically created from 80TTA classification. "
                "Review savings-interest details for ITR reporting."
            )
        )

    # ========================================================
    # FD INTEREST
    # ========================================================

    if tax_category == "Other Sources - FD Interest":

        # Internal review deadline.
        due_date = today + timedelta(days=30)

        return create_compliance_task(
            "Income Tax",
            "FD Interest ITR Review",
            period,
            due_date,
            (
                "Automatically created from fixed-deposit interest "
                "classification. Review interest income documents."
            )
        )

    # ========================================================
    # SAVINGS INTEREST
    # ========================================================

    if tax_category == "Other Sources - Savings Interest":

        # Internal review deadline.
        due_date = today + timedelta(days=30)

        return create_compliance_task(
            "Income Tax",
            "Savings Interest ITR Review",
            period,
            due_date,
            (
                "Automatically created from savings-interest "
                "classification. Review interest income."
            )
        )

    # ========================================================
    # OTHER / UNCLASSIFIED
    # ========================================================

    if tax_category == "Other / Unclassified":

        # Short internal review deadline.
        due_date = today + timedelta(days=7)

        return create_compliance_task(
            "Income Tax",
            "Manual Tax Review",
            period,
            due_date,
            (
                "Transaction was classified as Other/Unclassified. "
                "Manual review is recommended before tax reporting."
            )
        )

    # ========================================================
    # NO RULE FOUND
    # ========================================================

    return {
        "created": False,
        "message": "No compliance rule configured for this category."
    }