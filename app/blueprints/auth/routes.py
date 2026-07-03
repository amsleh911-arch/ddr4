"""Authentication: registration (graduate/company), login, logout, verification."""
from flask import (
    Blueprint,
    current_app,
    flash,
    redirect,
    render_template,
    request,
    url_for,
)
from flask_login import current_user, login_required, login_user, logout_user

from ...extensions import db
from ...forms import CompanyRegisterForm, GraduateRegisterForm, LoginForm
from ...models import Company, GraduateProfile, RoleEnum, User
from ...utils import generate_token

auth_bp = Blueprint("auth", __name__)


def _redirect_for_role(user: User):
    if user.is_admin:
        return redirect(url_for("admin.dashboard"))
    if user.is_company:
        return redirect(url_for("companies.dashboard"))
    return redirect(url_for("graduates.dashboard"))


@auth_bp.route("/register", methods=["GET"])
def register():
    return render_template("auth/register.html")


@auth_bp.route("/register/graduate", methods=["GET", "POST"])
def register_graduate():
    if current_user.is_authenticated:
        return _redirect_for_role(current_user)

    form = GraduateRegisterForm()
    if form.validate_on_submit():
        email = form.email.data.lower().strip()
        domain = current_app.config["UNIVERSITY_EMAIL_DOMAIN"].lower()
        if not email.endswith("@" + domain):
            flash(f"يجب استخدام البريد الجامعي المنتهي بـ @{domain}", "danger")
            return render_template("auth/register_graduate.html", form=form)
        if User.query.filter_by(email=email).first():
            flash("هذا البريد مسجّل مسبقاً.", "danger")
            return render_template("auth/register_graduate.html", form=form)

        user = User(email=email, role=RoleEnum.GRADUATE, verification_token=generate_token())
        user.set_password(form.password.data)
        user.graduate_profile = GraduateProfile(full_name=form.full_name.data.strip())
        db.session.add(user)
        db.session.commit()

        verify_url = url_for("auth.verify_email", token=user.verification_token, _external=True)
        flash("تم إنشاء الحساب. يرجى تفعيل بريدك الجامعي.", "success")
        # In production this link would be emailed. For the demo we surface it directly.
        flash(f"رابط التفعيل (للعرض التجريبي): {verify_url}", "info")
        return redirect(url_for("auth.login"))

    return render_template("auth/register_graduate.html", form=form)


@auth_bp.route("/register/company", methods=["GET", "POST"])
def register_company():
    if current_user.is_authenticated:
        return _redirect_for_role(current_user)

    form = CompanyRegisterForm()
    if form.validate_on_submit():
        email = form.email.data.lower().strip()
        if User.query.filter_by(email=email).first():
            flash("هذا البريد مسجّل مسبقاً.", "danger")
            return render_template("auth/register_company.html", form=form)

        user = User(
            email=email,
            role=RoleEnum.COMPANY,
            email_verified=True,  # companies are verified by the admin instead
            verification_token=generate_token(),
        )
        user.set_password(form.password.data)
        user.company = Company(
            name=form.name.data.strip(),
            industry=form.industry.data,
            location=form.location.data,
        )
        db.session.add(user)
        db.session.commit()

        flash("تم إنشاء حساب الشركة. سيتم توثيقه من قبل إدارة المنصة.", "success")
        return redirect(url_for("auth.login"))

    return render_template("auth/register_company.html", form=form)


@auth_bp.route("/verify/<token>")
def verify_email(token: str):
    user = User.query.filter_by(verification_token=token).first()
    if not user:
        flash("رابط التفعيل غير صالح.", "danger")
        return redirect(url_for("auth.login"))
    user.email_verified = True
    user.verification_token = None
    db.session.commit()
    flash("تم تفعيل بريدك بنجاح. يمكنك تسجيل الدخول الآن.", "success")
    return redirect(url_for("auth.login"))


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return _redirect_for_role(current_user)

    form = LoginForm()
    if form.validate_on_submit():
        email = form.email.data.lower().strip()
        user = User.query.filter_by(email=email).first()
        if not user or not user.check_password(form.password.data):
            flash("بيانات الدخول غير صحيحة.", "danger")
            return render_template("auth/login.html", form=form)
        if user.is_banned:
            flash("تم إيقاف حسابك. تواصل مع إدارة المنصة.", "danger")
            return render_template("auth/login.html", form=form)
        if user.is_graduate and not user.email_verified:
            flash("يرجى تفعيل بريدك الجامعي قبل تسجيل الدخول.", "warning")
            return render_template("auth/login.html", form=form)

        login_user(user, remember=form.remember.data)
        flash(f"مرحباً {user.display_name}!", "success")
        next_page = request.args.get("next")
        if next_page and next_page.startswith("/"):
            return redirect(next_page)
        return _redirect_for_role(user)

    return render_template("auth/login.html", form=form)


@auth_bp.route("/logout")
@login_required
def logout():
    logout_user()
    flash("تم تسجيل الخروج.", "info")
    return redirect(url_for("main.index"))
