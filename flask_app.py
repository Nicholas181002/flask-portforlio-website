from datetime import datetime, timezone
from pathlib import Path

from flask import Flask, flash, redirect, render_template, request, url_for
from flask_login import LoginManager, UserMixin, current_user, login_required, login_user, logout_user
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import check_password_hash, generate_password_hash


BASE_DIR = Path(__file__).resolve().parent

app = Flask(__name__)
app.config["SECRET_KEY"] = "1c67390ae2075c407d5c6ddf44d72574c23f5c245a4e6fe7b60091ccf10df2c7"
app.config["SQLALCHEMY_DATABASE_URI"] = f"sqlite:///{BASE_DIR / 'portfolio.db'}"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)
login_manager = LoginManager(app)
login_manager.login_view = "login"
login_manager.login_message = "Please log in to post a comment."


class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)


class Comment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    author = db.Column(db.String(80), nullable=False)
    body = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)


@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))


def create_database():
    with app.app_context():
        db.create_all()

        tester = User.query.filter_by(username="tester").first()
        if tester is None:
            tester = User(username="tester")
            tester.set_password("super-secret")
            db.session.add(tester)
            db.session.commit()


@app.route("/")
def home():
    skills = [
        "Linux Administration",
        "Bash Scripting",
        "Python",
        "Networking",
        "Git and GitHub",
        "Flask",
        "SQL",
        "Cloud Computing",
        "Virtualisation",
    ]

    project = {
        "name": "Linux Server Monitoring Dashboard",
        "description": (
            "A system monitoring application designed to visualise server resource "
            "utilisation, including CPU, memory and disk usage, through a centralised web interface."
        ),
        "tools": "Linux · Python · Flask · Bash · psutil",
    }

    return render_template("index.html", skills=skills, project=project)


@app.route("/scratch/", methods=["GET", "POST"])
def scratch():
    if request.method == "POST":
        if not current_user.is_authenticated:
            return login_manager.unauthorized()

        body = request.form.get("body", "").strip()
        if not body:
            flash("Please write a comment before posting.", "warning")
            return redirect(url_for("scratch"))

        comment = Comment(author=current_user.username, body=body)
        db.session.add(comment)
        db.session.commit()
        flash("Your comment has been posted.", "success")
        return redirect(url_for("scratch"))

    comments = Comment.query.order_by(Comment.created_at.desc()).all()
    return render_template("scratch.html", comments=comments)


@app.route("/login/", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("scratch"))

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        user = User.query.filter_by(username=username).first()

        if user is None or not user.check_password(password):
            flash("Incorrect username or password.", "warning")
            return render_template("login.html")

        login_user(user)
        return redirect(url_for("scratch"))

    return render_template("login.html")


@app.route("/logout/")
@login_required
def logout():
    logout_user()
    flash("You have been logged out.", "success")
    return redirect(url_for("home"))


create_database()


if __name__ == "__main__":
    app.run(debug=True)
