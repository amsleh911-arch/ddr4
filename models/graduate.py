from models import db

class Graduate(db.Model):
    __tablename__ = "graduates"

    graduate_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        primary_key=True
    )

    university_id = db.Column(db.String(20))
    college = db.Column(db.String(100))
    major = db.Column(db.String(100))
    graduation_year = db.Column(db.Integer)
    gpa = db.Column(db.Float)
    bio = db.Column(db.Text)
    cv_file = db.Column(db.String(255))