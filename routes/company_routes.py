from flask import Blueprint, render_template

company_bp = Blueprint("company", __name__)


@company_bp.route("/company")
def company_home():
    # Placeholder page for now
    return render_template("company.html")

