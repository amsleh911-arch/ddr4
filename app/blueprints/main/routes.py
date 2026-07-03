"""Public pages: landing page and job listing."""
from flask import Blueprint, render_template, request
from flask_login import current_user

from ...models import Application, Company, Job, RoleEnum, User

main_bp = Blueprint("main", __name__)


@main_bp.route("/")
def index():
    stats = {
        "graduates": User.query.filter_by(role=RoleEnum.GRADUATE).count(),
        "companies": Company.query.count(),
        "jobs": Job.query.filter_by(is_active=True).count(),
        "hires": Application.query.filter_by(status="accepted").count(),
    }
    latest_jobs = (
        Job.query.filter_by(is_active=True).order_by(Job.created_at.desc()).limit(6).all()
    )
    return render_template("index.html", stats=stats, latest_jobs=latest_jobs)


@main_bp.route("/jobs")
def jobs():
    q = request.args.get("q", "", type=str).strip()
    major = request.args.get("major", "", type=str).strip()
    location = request.args.get("location", "", type=str).strip()

    query = Job.query.filter_by(is_active=True)
    if q:
        like = f"%{q}%"
        query = query.filter(
            Job.title.ilike(like) | Job.description.ilike(like) | Job.skills.ilike(like)
        )
    if major:
        query = query.filter(Job.major.ilike(f"%{major}%"))
    if location:
        query = query.filter(Job.location.ilike(f"%{location}%"))

    listings = query.order_by(Job.created_at.desc()).all()
    return render_template(
        "jobs.html", jobs=listings, q=q, major=major, location=location
    )


@main_bp.route("/jobs/<int:job_id>")
def job_detail(job_id: int):
    job = Job.query.get_or_404(job_id)
    already_applied = False
    if current_user.is_authenticated and current_user.is_graduate:
        already_applied = (
            Application.query.filter_by(
                job_id=job.id, graduate_id=current_user.id
            ).first()
            is not None
        )
    return render_template("job_detail.html", job=job, already_applied=already_applied)
