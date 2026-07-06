from models import db

class Job(db.Model):
    __tablename__ = "jobs"

    job_id = db.Column(db.Integer, primary_key=True)
    company_id = db.Column(db.Integer, db.ForeignKey("companies.company_id"))

    title = db.Column(db.String(150))
    description = db.Column(db.Text)
    requirements = db.Column(db.Text)
    location = db.Column(db.String(100))
    employment_type = db.Column(db.String(50))
    salary = db.Column(db.Float)
    deadline = db.Column(db.Date)
    status = db.Column(db.String(20))