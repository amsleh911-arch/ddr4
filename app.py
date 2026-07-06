from flask import Flask, render_template
from flask_bcrypt import Bcrypt

from config import Config
from models import db
from routes.auth import auth
from routes.employee import employee_bp
from routes.company_routes import company_bp

app = Flask(__name__)

app.config.from_object(Config)

db.init_app(app)

bcrypt = Bcrypt(app)
app.extensions['bcrypt'] = bcrypt


app.register_blueprint(auth)
app.register_blueprint(employee_bp)
app.register_blueprint(company_bp)



@app.route("/")
def home():
    return render_template("index.html")

