"""Database models for the Najran University Smart Employment Platform."""
from datetime import datetime

from flask_login import UserMixin
from werkzeug.security import check_password_hash, generate_password_hash

from .extensions import db, login_manager


class RoleEnum:
    GRADUATE = "graduate"
    COMPANY = "company"
    ADMIN = "admin"


class ApplicationStatus:
    SUBMITTED = "submitted"
    SHORTLISTED = "shortlisted"
    INTERVIEW = "interview"
    ACCEPTED = "accepted"
    REJECTED = "rejected"

    ALL = [SUBMITTED, SHORTLISTED, INTERVIEW, ACCEPTED, REJECTED]
    LABELS = {
        SUBMITTED: "تم التقديم",
        SHORTLISTED: "القائمة المختصرة",
        INTERVIEW: "مقابلة مجدولة",
        ACCEPTED: "مقبول",
        REJECTED: "مرفوض",
    }


class User(UserMixin, db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(255), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False, default=RoleEnum.GRADUATE)
    email_verified = db.Column(db.Boolean, default=False, nullable=False)
    verification_token = db.Column(db.String(64), nullable=True)
    is_banned = db.Column(db.Boolean, default=False, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    graduate_profile = db.relationship(
        "GraduateProfile", backref="user", uselist=False, cascade="all, delete-orphan"
    )
    company = db.relationship(
        "Company", backref="user", uselist=False, cascade="all, delete-orphan"
    )
    applications = db.relationship(
        "Application", backref="graduate", cascade="all, delete-orphan"
    )

    def set_password(self, password: str) -> None:
        self.password_hash = generate_password_hash(password)

    def check_password(self, password: str) -> bool:
        return check_password_hash(self.password_hash, password)

    @property
    def is_graduate(self) -> bool:
        return self.role == RoleEnum.GRADUATE

    @property
    def is_company(self) -> bool:
        return self.role == RoleEnum.COMPANY

    @property
    def is_admin(self) -> bool:
        return self.role == RoleEnum.ADMIN

    @property
    def display_name(self) -> str:
        if self.is_graduate and self.graduate_profile:
            return self.graduate_profile.full_name
        if self.is_company and self.company:
            return self.company.name
        return self.email

    def __repr__(self) -> str:
        return f"<User {self.email} ({self.role})>"


class GraduateProfile(db.Model):
    __tablename__ = "graduate_profiles"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, unique=True)
    full_name = db.Column(db.String(150), nullable=False)
    phone = db.Column(db.String(30))
    major = db.Column(db.String(150))
    gpa = db.Column(db.Float)
    skills = db.Column(db.Text)  # comma separated
    qualifications = db.Column(db.Text)
    bio = db.Column(db.Text)
    resume_filename = db.Column(db.String(255))

    @property
    def skills_list(self) -> list:
        if not self.skills:
            return []
        return [s.strip() for s in self.skills.split(",") if s.strip()]

    def __repr__(self) -> str:
        return f"<GraduateProfile {self.full_name}>"


class Company(db.Model):
    __tablename__ = "companies"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, unique=True)
    name = db.Column(db.String(150), nullable=False)
    description = db.Column(db.Text)
    industry = db.Column(db.String(120))
    website = db.Column(db.String(255))
    location = db.Column(db.String(120))
    verified = db.Column(db.Boolean, default=False, nullable=False)

    jobs = db.relationship("Job", backref="company", cascade="all, delete-orphan")

    def __repr__(self) -> str:
        return f"<Company {self.name}>"


class Job(db.Model):
    __tablename__ = "jobs"

    id = db.Column(db.Integer, primary_key=True)
    company_id = db.Column(db.Integer, db.ForeignKey("companies.id"), nullable=False)
    title = db.Column(db.String(180), nullable=False)
    description = db.Column(db.Text, nullable=False)
    requirements = db.Column(db.Text)
    skills = db.Column(db.Text)  # comma separated keywords for smart filtering
    major = db.Column(db.String(150))  # target specialization
    location = db.Column(db.String(120))
    job_type = db.Column(db.String(50), default="دوام كامل")
    salary = db.Column(db.String(80))
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    applications = db.relationship(
        "Application", backref="job", cascade="all, delete-orphan"
    )

    @property
    def skills_list(self) -> list:
        if not self.skills:
            return []
        return [s.strip() for s in self.skills.split(",") if s.strip()]

    def __repr__(self) -> str:
        return f"<Job {self.title}>"


class Application(db.Model):
    __tablename__ = "applications"
    __table_args__ = (
        db.UniqueConstraint("job_id", "graduate_id", name="uq_job_graduate"),
    )

    id = db.Column(db.Integer, primary_key=True)
    job_id = db.Column(db.Integer, db.ForeignKey("jobs.id"), nullable=False)
    graduate_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    cover_letter = db.Column(db.Text)
    status = db.Column(db.String(30), default=ApplicationStatus.SUBMITTED, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    @property
    def status_label(self) -> str:
        return ApplicationStatus.LABELS.get(self.status, self.status)

    def __repr__(self) -> str:
        return f"<Application job={self.job_id} graduate={self.graduate_id}>"


@login_manager.user_loader
def load_user(user_id: str):
    return db.session.get(User, int(user_id))
