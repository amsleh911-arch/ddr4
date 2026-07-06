from flask import Blueprint, render_template, redirect, url_for
from flask import current_app

employee_bp = Blueprint("employee", __name__)


@employee_bp.route("/employee")
def employee_home():
    # Placeholder page for now
    return render_template("employee.html")

