"""Graduate portal: profile management, browsing and applying to jobs."""
from flask import (
    Blueprint,
    flash,
    jsonify,
    redirect,
    render_template,
    request,
    url_for,
)
from flask_login import current_user

from ...extensions import db
from ...forms import ApplicationForm, GraduateProfileForm
from ...models import Application, ApplicationStatus, Job, RoleEnum
from ...utils import match_score, role_required, save_resume

graduates_bp = Blueprint("graduates", __name__)


@graduates_bp.route("/dashboard")
@role_required(RoleEnum.GRADUATE)
def dashboard():
    profile = current_user.graduate_profile
    applications = (
        Application.query.filter_by(graduate_id=current_user.id)
        .order_by(Application.created_at.desc())
        .all()
    )
    # Recommended jobs ranked by match score
    active_jobs = Job.query.filter_by(is_active=True).all()
    recommended = sorted(
        active_jobs, key=lambda j: match_score(j, profile), reverse=True
    )
    recommended = [j for j in recommended if match_score(j, profile) > 0][:5]
    return render_template(
        "graduates/dashboard.html",
        profile=profile,
        applications=applications,
        recommended=recommended,
        match_score=match_score,
    )


@graduates_bp.route("/profile", methods=["GET", "POST"])
@role_required(RoleEnum.GRADUATE)
def profile():
    profile = current_user.graduate_profile
    form = GraduateProfileForm(obj=profile)
    if form.validate_on_submit():
        profile.full_name = form.full_name.data.strip()
        profile.phone = form.phone.data
        profile.major = form.major.data
        profile.gpa = form.gpa.data
        profile.skills = form.skills.data
        profile.qualifications = form.qualifications.data
        profile.bio = form.bio.data
        if form.resume.data:
            profile.resume_filename = save_resume(form.resume.data)
        db.session.commit()
        flash("تم تحديث ملفك الشخصي.", "success")
        return redirect(url_for("graduates.dashboard"))
    return render_template("graduates/profile.html", form=form, profile=profile)


@graduates_bp.route("/apply/<int:job_id>", methods=["GET", "POST"])
@role_required(RoleEnum.GRADUATE)
def apply(job_id: int):
    job = Job.query.get_or_404(job_id)
    if not job.is_active:
        flash("هذه الوظيفة لم تعد متاحة.", "warning")
        return redirect(url_for("main.jobs"))

    existing = Application.query.filter_by(
        job_id=job.id, graduate_id=current_user.id
    ).first()
    if existing:
        flash("لقد تقدمت لهذه الوظيفة مسبقاً.", "info")
        return redirect(url_for("main.job_detail", job_id=job.id))

    form = ApplicationForm()
    if form.validate_on_submit():
        application = Application(
            job_id=job.id,
            graduate_id=current_user.id,
            cover_letter=form.cover_letter.data,
            status=ApplicationStatus.SUBMITTED,
        )
        db.session.add(application)
        db.session.commit()
        flash("تم إرسال طلبك بنجاح.", "success")
        return redirect(url_for("graduates.dashboard"))

    return render_template("graduates/apply.html", form=form, job=job)


@graduates_bp.route("/apply/<int:job_id>/quick", methods=["POST"])
@role_required(RoleEnum.GRADUATE)
def quick_apply(job_id: int):
    """One-click apply used by the AJAX button on job cards."""
    job = Job.query.get_or_404(job_id)
    if not job.is_active:
        return jsonify(ok=False, message="هذه الوظيفة لم تعد متاحة."), 400

    existing = Application.query.filter_by(
        job_id=job.id, graduate_id=current_user.id
    ).first()
    if existing:
        return jsonify(ok=False, message="سبق أن تقدمت لهذه الوظيفة."), 409

    application = Application(job_id=job.id, graduate_id=current_user.id)
    db.session.add(application)
    db.session.commit()
    return jsonify(ok=True, message="تم التقديم بنجاح!")


@graduates_bp.route("/applications/<int:app_id>/withdraw", methods=["POST"])
@role_required(RoleEnum.GRADUATE)
def withdraw(app_id: int):
    application = Application.query.get_or_404(app_id)
    if application.graduate_id != current_user.id:
        flash("غير مصرح.", "danger")
        return redirect(url_for("graduates.dashboard"))
    db.session.delete(application)
    db.session.commit()
    flash("تم سحب طلبك.", "info")
    return redirect(url_for("graduates.dashboard"))
