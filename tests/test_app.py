from app.models import Application, Job, User
from app.utils import match_score

from tests.conftest import login


def test_index_ok(client):
    resp = client.get("/")
    assert resp.status_code == 200


def test_jobs_listing(client):
    resp = client.get("/jobs")
    assert resp.status_code == 200


def test_graduate_registration_requires_university_email(client, app):
    resp = client.post(
        "/auth/register/graduate",
        data={
            "full_name": "طالب",
            "email": "someone@gmail.com",
            "password": "Passw0rd!",
            "confirm": "Passw0rd!",
        },
        follow_redirects=True,
    )
    assert resp.status_code == 200
    with app.app_context():
        assert User.query.filter_by(email="someone@gmail.com").first() is None


def test_graduate_registration_success(client, app):
    resp = client.post(
        "/auth/register/graduate",
        data={
            "full_name": "طالب جديد",
            "email": "new@nu.edu.sa",
            "password": "Passw0rd!",
            "confirm": "Passw0rd!",
        },
        follow_redirects=True,
    )
    assert resp.status_code == 200
    with app.app_context():
        assert User.query.filter_by(email="new@nu.edu.sa").first() is not None


def test_login_and_graduate_dashboard(client):
    resp = login(client, "grad@nu.edu.sa", "Grad@1234")
    assert resp.status_code == 200
    resp = client.get("/graduate/dashboard")
    assert resp.status_code == 200


def test_graduate_cannot_access_admin(client):
    login(client, "grad@nu.edu.sa", "Grad@1234")
    resp = client.get("/admin/dashboard")
    assert resp.status_code == 403


def test_company_can_create_job(client, app):
    login(client, "comp@techwave.sa", "Company@123")
    resp = client.post(
        "/company/jobs/new",
        data={
            "title": "وظيفة جديدة",
            "description": "وصف",
            "job_type": "دوام كامل",
            "is_active": "y",
        },
        follow_redirects=True,
    )
    assert resp.status_code == 200
    with app.app_context():
        assert Job.query.filter_by(title="وظيفة جديدة").first() is not None


def test_quick_apply_flow(client, app):
    login(client, "grad@nu.edu.sa", "Grad@1234")
    with app.app_context():
        job = Job.query.first()
        job_id = job.id
    resp = client.post(f"/graduate/apply/{job_id}/quick")
    assert resp.status_code == 200
    assert resp.get_json()["ok"] is True
    # applying again returns conflict
    resp = client.post(f"/graduate/apply/{job_id}/quick")
    assert resp.status_code == 409
    with app.app_context():
        assert Application.query.count() == 1


def test_admin_can_ban_user(client, app):
    login(client, "admin@nu.edu.sa", "Admin@12345")
    with app.app_context():
        grad = User.query.filter_by(email="grad@nu.edu.sa").first()
        grad_id = grad.id
    resp = client.post(f"/admin/users/{grad_id}/ban", follow_redirects=True)
    assert resp.status_code == 200
    with app.app_context():
        assert User.query.get(grad_id).is_banned is True


def test_match_score(app):
    with app.app_context():
        job = Job.query.first()
        grad = User.query.filter_by(email="grad@nu.edu.sa").first()
        score = match_score(job, grad.graduate_profile)
        assert score == 100
