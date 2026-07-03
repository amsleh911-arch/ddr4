import pytest

from app import create_app
from app.config import TestConfig
from app.extensions import db
from app.models import Company, GraduateProfile, Job, RoleEnum, User


@pytest.fixture
def app():
    app = create_app(TestConfig)
    with app.app_context():
        db.create_all()
        _seed_minimal()
        yield app
        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()


def _seed_minimal():
    admin = User(email="admin@nu.edu.sa", role=RoleEnum.ADMIN, email_verified=True)
    admin.set_password("Admin@12345")

    grad = User(email="grad@nu.edu.sa", role=RoleEnum.GRADUATE, email_verified=True)
    grad.set_password("Grad@1234")
    grad.graduate_profile = GraduateProfile(
        full_name="خريج تجريبي", major="علوم الحاسب", skills="Python, SQL"
    )

    comp = User(email="comp@techwave.sa", role=RoleEnum.COMPANY, email_verified=True)
    comp.set_password("Company@123")
    comp.company = Company(name="TechWave", industry="تقنية", verified=True)

    db.session.add_all([admin, grad, comp])
    db.session.flush()

    job = Job(
        company_id=comp.company.id,
        title="مطوّر Python",
        description="وظيفة تجريبية",
        major="علوم الحاسب",
        skills="Python, SQL",
        is_active=True,
    )
    db.session.add(job)
    db.session.commit()


def login(client, email, password):
    return client.post(
        "/auth/login",
        data={"email": email, "password": password},
        follow_redirects=True,
    )
