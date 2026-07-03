"""Company portal: profile, job posting CRUD and applicant filtering."""
from flask import (
    Blueprint,
    abort,
    flash,
    redirect,
    render_template,
    request,
    url_for,
)
from flask_login import current_user

from ...extensions import db
from ...forms import CompanyProfileForm, JobForm
from ...models import Application, ApplicationStatus, Job, RoleEnum
from ...utils import match_score, role_required

companies_bp = Blueprint("companies", __name__)


def _owned_job_or_404(job_id: int) -> Job:
    job = Job.query.get_or_404(job_id)
    if job.company_id != current_user.company.id:
        abort(403)
    return job


@companies_bp.route("/dashboard")
@role_required(RoleEnum.COMPANY)
def dashboard():
    company = current_user.company
    jobs = Job.query.filter_by(company_id=company.id).order_by(Job.created_at.desc()).all()
    total_applications = sum(len(j.applications) for j in jobs)
    stats = {
        "jobs": len(jobs),
        "active_jobs": sum(1 for j in jobs if j.is_active),
        "applications": total_applications,
    }
    return render_template(
        "companies/dashboard.html", company=company, jobs=jobs, stats=stats
    )


@companies_bp.route("/profile", methods=["GET", "POST"])
@role_required(RoleEnum.COMPANY)
def profile():
    company = current_user.company
    form = CompanyProfileForm(obj=company)
    if form.validate_on_submit():
        company.name = form.name.data.strip()
        company.industry = form.industry.data
        company.website = form.website.data
        company.location = form.location.data
        company.description = form.description.data
        db.session.commit()
        flash("تم تحديث بيانات الشركة.", "success")
        return redirect(url_for("companies.dashboard"))
    return render_template("companies/profile.html", form=form, company=company)


@companies_bp.route("/jobs/new", methods=["GET", "POST"])
@role_required(RoleEnum.COMPANY)
def create_job():
    form = JobForm()
    if form.validate_on_submit():
        job = Job(
            company_id=current_user.company.id,
            title=form.title.data.strip(),
            major=form.major.data,
            location=form.location.data,
            job_type=form.job_type.data,
            salary=form.salary.data,
            skills=form.skills.data,
            requirements=form.requirements.data,
            description=form.description.data,
            is_active=form.is_active.data,
        )
        db.session.add(job)
        db.session.commit()
        flash("تم نشر الوظيفة.", "success")
        return redirect(url_for("companies.dashboard"))
    return render_template("companies/job_form.html", form=form, mode="create")


@companies_bp.route("/jobs/<int:job_id>/edit", methods=["GET", "POST"])
@role_required(RoleEnum.COMPANY)
def edit_job(job_id: int):
    job = _owned_job_or_404(job_id)
    form = JobForm(obj=job)
    if form.validate_on_submit():
        form.populate_obj(job)
        db.session.commit()
        flash("تم تحديث الوظيفة.", "success")
        return redirect(url_for("companies.dashboard"))
    return render_template("companies/job_form.html", form=form, mode="edit", job=job)


@companies_bp.route("/jobs/<int:job_id>/delete", methods=["POST"])
@role_required(RoleEnum.COMPANY)
def delete_job(job_id: int):
    job = _owned_job_or_404(job_id)
    db.session.delete(job)
    db.session.commit()
    flash("تم حذف الوظيفة.", "info")
    return redirect(url_for("companies.dashboard"))


@companies_bp.route("/jobs/<int:job_id>/applicants")
@role_required(RoleEnum.COMPANY)
def applicants(job_id: int):
    job = _owned_job_or_404(job_id)
    skill = request.args.get("skill", "", type=str).strip().lower()
    status = request.args.get("status", "", type=str).strip()

    applications = list(job.applications)
    if status:
        applications = [a for a in applications if a.status == status]
    if skill:
        applications = [
            a
            for a in applications
            if a.graduate.graduate_profile
            and skill in (a.graduate.graduate_profile.skills or "").lower()
        ]

    # Rank applicants by match score against the job
    applications.sort(
        key=lambda a: match_score(job, a.graduate.graduate_profile), reverse=True
    )
    return render_template(
        "companies/applicants.html",
        job=job,
        applications=applications,
        match_score=match_score,
        skill=skill,
        status=status,
    )


@companies_bp.route("/applications/<int:app_id>/status", methods=["POST"])
@role_required(RoleEnum.COMPANY)
def update_status(app_id: int):
    application = Application.query.get_or_404(app_id)
    if application.job.company_id != current_user.company.id:
        abort(403)
    new_status = request.form.get("status", "")
    if new_status not in ApplicationStatus.ALL:
        flash("حالة غير صالحة.", "danger")
        return redirect(url_for("companies.applicants", job_id=application.job_id))
    application.status = new_status
    db.session.commit()
    flash("تم تحديث حالة الطلب.", "success")
    return redirect(url_for("companies.applicants", job_id=application.job_id))
