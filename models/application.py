from models import db

class Application(db.Model):
    __tablename__ = "applications"

    application_id = db.Column(db.Integer, primary_key=True)

    job_id = db.Column(
        db.Integer,
        db.ForeignKey("jobs.job_id")
    )

    graduate_id = db.Column(
        db.Integer,
        db.ForeignKey("graduates.graduate_id")
    )

    status = db.Column(db.String(20))
    notes = db.Column(db.Text)