"""Shared helpers: access-control decorators, file uploads, matching logic."""
import os
import secrets
from functools import wraps

from flask import abort, current_app, flash, redirect, url_for
from flask_login import current_user
from werkzeug.utils import secure_filename


def role_required(*roles):
    """Restrict a view to users whose role is in ``roles``."""

    def decorator(view):
        @wraps(view)
        def wrapped(*args, **kwargs):
            if not current_user.is_authenticated:
                flash("الرجاء تسجيل الدخول أولاً.", "warning")
                return redirect(url_for("auth.login"))
            if current_user.is_banned:
                flash("تم إيقاف حسابك. تواصل مع إدارة المنصة.", "danger")
                return redirect(url_for("auth.logout"))
            if current_user.role not in roles:
                abort(403)
            return view(*args, **kwargs)

        return wrapped

    return decorator


def allowed_resume(filename: str) -> bool:
    if "." not in filename:
        return False
    ext = filename.rsplit(".", 1)[1].lower()
    return ext in current_app.config["ALLOWED_RESUME_EXTENSIONS"]


def save_resume(file_storage) -> str:
    """Persist an uploaded resume with a unique, safe filename; return it."""
    original = secure_filename(file_storage.filename)
    ext = original.rsplit(".", 1)[1].lower()
    unique = f"{secrets.token_hex(12)}.{ext}"
    upload_dir = current_app.config["UPLOAD_FOLDER"]
    os.makedirs(upload_dir, exist_ok=True)
    file_storage.save(os.path.join(upload_dir, unique))
    return unique


def generate_token() -> str:
    return secrets.token_urlsafe(32)


def match_score(job, profile) -> int:
    """A simple 0-100 relevance score between a job and a graduate profile.

    Combines specialization match with overlap between the job's required
    skills and the graduate's skills.
    """
    score = 0
    if profile is None:
        return 0

    if job.major and profile.major:
        if job.major.strip().lower() == profile.major.strip().lower():
            score += 50

    job_skills = {s.lower() for s in job.skills_list}
    grad_skills = {s.lower() for s in profile.skills_list}
    if job_skills:
        overlap = len(job_skills & grad_skills)
        score += int((overlap / len(job_skills)) * 50)

    return min(score, 100)
