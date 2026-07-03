"""Populate the database with demo data for the platform."""
from .extensions import db
from .models import (
    Application,
    ApplicationStatus,
    Company,
    GraduateProfile,
    Job,
    RoleEnum,
    User,
)


def _make_user(email, password, role, **kwargs):
    user = User(email=email.lower(), role=role, **kwargs)
    user.set_password(password)
    db.session.add(user)
    return user


def seed_database(app):
    with app.app_context():
        db.drop_all()
        db.create_all()

        domain = app.config["UNIVERSITY_EMAIL_DOMAIN"]

        # Admin
        admin = _make_user(
            app.config["ADMIN_EMAIL"],
            app.config["ADMIN_PASSWORD"],
            RoleEnum.ADMIN,
            email_verified=True,
        )

        # Companies
        c1_user = _make_user("hr@techwave.sa", "Company@123", RoleEnum.COMPANY, email_verified=True)
        c1_user.company = Company(
            name="TechWave Solutions",
            industry="تقنية المعلومات",
            location="نجران",
            website="https://techwave.example.com",
            description="شركة متخصصة في تطوير الحلول البرمجية وتطبيقات الويب.",
            verified=True,
        )
        c2_user = _make_user("jobs@najran-health.sa", "Company@123", RoleEnum.COMPANY, email_verified=True)
        c2_user.company = Company(
            name="Najran Health Group",
            industry="الرعاية الصحية",
            location="نجران",
            description="مجموعة رعاية صحية رائدة في منطقة نجران.",
            verified=False,
        )

        db.session.flush()

        # Jobs
        jobs = [
            Job(
                company_id=c1_user.company.id,
                title="مطوّر واجهات أمامية",
                major="علوم الحاسب",
                location="نجران",
                job_type="دوام كامل",
                salary="8000 - 12000 ريال",
                skills="HTML, CSS, JavaScript, React",
                requirements="خبرة في تطوير واجهات المستخدم التفاعلية.",
                description="نبحث عن مطوّر واجهات أمامية للانضمام لفريق التطوير لدينا.",
                is_active=True,
            ),
            Job(
                company_id=c1_user.company.id,
                title="مهندس بيانات",
                major="نظم المعلومات",
                location="عن بُعد",
                job_type="عن بُعد",
                salary="10000 - 15000 ريال",
                skills="Python, SQL, ETL, Data Warehouse",
                requirements="إلمام بقواعد البيانات وتحليل البيانات.",
                description="مسؤول عن بناء وصيانة خطوط معالجة البيانات.",
                is_active=True,
            ),
            Job(
                company_id=c2_user.company.id,
                title="فني مختبرات طبية",
                major="المختبرات الطبية",
                location="نجران",
                job_type="دوام كامل",
                salary="7000 - 9000 ريال",
                skills="التحاليل المخبرية, السلامة المهنية",
                requirements="شهادة في المختبرات الطبية.",
                description="العمل ضمن فريق المختبر في تنفيذ التحاليل الطبية.",
                is_active=True,
            ),
        ]
        db.session.add_all(jobs)

        # Graduates
        g1 = _make_user(f"ali@{domain}", "Grad@1234", RoleEnum.GRADUATE, email_verified=True)
        g1.graduate_profile = GraduateProfile(
            full_name="علي الأحمدي",
            major="علوم الحاسب",
            gpa=4.6,
            phone="0500000001",
            skills="HTML, CSS, JavaScript, React, Git",
            qualifications="بكالوريوس علوم الحاسب - الكلية التطبيقية",
            bio="مطوّر ويب شغوف بواجهات المستخدم.",
        )
        g2 = _make_user(f"sara@{domain}", "Grad@1234", RoleEnum.GRADUATE, email_verified=True)
        g2.graduate_profile = GraduateProfile(
            full_name="سارة القحطاني",
            major="نظم المعلومات",
            gpa=4.9,
            phone="0500000002",
            skills="Python, SQL, Data Analysis",
            qualifications="بكالوريوس نظم المعلومات",
            bio="مهتمة بتحليل البيانات وهندستها.",
        )
        g3 = _make_user(f"mohammed@{domain}", "Grad@1234", RoleEnum.GRADUATE, email_verified=True)
        g3.graduate_profile = GraduateProfile(
            full_name="محمد الشهري",
            major="المختبرات الطبية",
            gpa=4.2,
            phone="0500000003",
            skills="التحاليل المخبرية, السلامة المهنية",
            qualifications="دبلوم المختبرات الطبية",
        )

        db.session.flush()

        # Applications
        db.session.add_all(
            [
                Application(job_id=jobs[0].id, graduate_id=g1.id, status=ApplicationStatus.SHORTLISTED,
                            cover_letter="لدي خبرة عملية في React."),
                Application(job_id=jobs[1].id, graduate_id=g2.id, status=ApplicationStatus.INTERVIEW),
                Application(job_id=jobs[2].id, graduate_id=g3.id, status=ApplicationStatus.ACCEPTED),
            ]
        )

        db.session.commit()
