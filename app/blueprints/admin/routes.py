"""Admin dashboard: oversight, account moderation, analytics."""
from flask import Blueprint, abort, flash, redirect, render_template, url_for
from flask_login import current_user

from ...extensions import db
from ...models import (
    Application,
    ApplicationStatus,
    Company,
    Job,
    RoleEnum,
    User,
)
from ...utils import role_required

admin_bp = Blueprint("admin", __name__)


@admin_bp.route("/dashboard")
@role_required(RoleEnum.ADMIN)
def dashboard():
    stats = {
        "graduates": User.query.filter_by(role=RoleEnum.GRADUATE).count(),
        "companies": Company.query.count(),
        "jobs": Job.query.count(),
        "active_jobs": Job.query.filter_by(is_active=True).count(),
        "applications": Application.query.count(),
        "hires": Application.query.filter_by(status=ApplicationStatus.ACCEPTED).count(),
        "banned": User.query.filter_by(is_banned=True).count(),
    }
    # Applications grouped by status for a simple chart
    status_counts = {
        ApplicationStatus.LABELS[s]: Application.query.filter_by(status=s).count()
        for s in ApplicationStatus.ALL
    }
    top_companies = (
        db.session.query(Company, db.func.count(Job.id).label("job_count"))
        .outerjoin(Job)
        .group_by(Company.id)
        .order_by(db.desc("job_count"))
        .limit(5)
        .all()
    )
    return render_template(
        "admin/dashboard.html",
        stats=stats,
        status_counts=status_counts,
        top_companies=top_companies,
    )


@admin_bp.route("/users")
@role_required(RoleEnum.ADMIN)
def users():
    graduates = User.query.filter_by(role=RoleEnum.GRADUATE).order_by(User.created_at.desc()).all()
    companies = User.query.filter_by(role=RoleEnum.COMPANY).order_by(User.created_at.desc()).all()
    return render_template("admin/users.html", graduates=graduates, companies=companies)


@admin_bp.route("/users/<int:user_id>/ban", methods=["POST"])
@role_required(RoleEnum.ADMIN)
def toggle_ban(user_id: int):
    user = User.query.get_or_404(user_id)
    if user.is_admin:
        abort(403)
    user.is_banned = not user.is_banned
    db.session.commit()
    flash(
        f"تم {'إيقاف' if user.is_banned else 'تفعيل'} الحساب: {user.email}",
        "success",
    )
    return redirect(url_for("admin.users"))


@admin_bp.route("/companies/<int:company_id>/verify", methods=["POST"])
@role_required(RoleEnum.ADMIN)
def toggle_verify(company_id: int):
    company = Company.query.get_or_404(company_id)
    company.verified = not company.verified
    db.session.commit()
    flash(
        f"تم {'توثيق' if company.verified else 'إلغاء توثيق'} الشركة: {company.name}",
        "success",
    )
    return redirect(url_for("admin.users"))


@admin_bp.route("/jobs")
@role_required(RoleEnum.ADMIN)
def jobs():
    listings = Job.query.order_by(Job.created_at.desc()).all()
    return render_template("admin/jobs.html", jobs=listings)


@admin_bp.route("/jobs/<int:job_id>/toggle", methods=["POST"])
@role_required(RoleEnum.ADMIN)
def toggle_job(job_id: int):
    job = Job.query.get_or_404(job_id)
    job.is_active = not job.is_active
    db.session.commit()
    flash("تم تحديث حالة الوظيفة.", "success")
    return redirect(url_for("admin.jobs"))
