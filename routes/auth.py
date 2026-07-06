from flask import Blueprint, render_template, request, redirect, flash
from sqlalchemy.exc import IntegrityError

from flask import current_app

from models import db



from models.user import User

# NOTE: bcrypt is initialized in smart-employment/app.py
# and is available via Flask app context.
auth = Blueprint("auth", __name__)



@auth.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        full_name = request.form["full_name"]
        email = request.form["email"]
        phone = request.form["phone"]
        password = request.form["password"]
        role = request.form["role"]

        # bcrypt instance is initialized in smart-employment/app.py
        bcrypt = current_app.extensions.get('bcrypt')
        # في حالة عدم وجوده بشكل افتراضي
        if bcrypt is None:
            from flask_bcrypt import Bcrypt
            bcrypt = Bcrypt(current_app)
        password_hash = bcrypt.generate_password_hash(password).decode("utf-8")


        user = User(

            full_name=full_name,
            email=email,
            phone=phone,
            password_hash=password_hash,
            role=role
        )

        db.session.add(user)
        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            flash("هذا البريد مستخدم بالفعل.", "error")
            return redirect("/register")


        return redirect("/")

    return render_template("register.html")