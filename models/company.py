from models import db

class Company(db.Model):
    __tablename__ = "companies"

    company_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        primary_key=True
    )

    company_name = db.Column(db.String(150))
    commercial_register = db.Column(db.String(50))
    industry = db.Column(db.String(100))
    website = db.Column(db.String(255))
    city = db.Column(db.String(100))
    description = db.Column(db.Text)