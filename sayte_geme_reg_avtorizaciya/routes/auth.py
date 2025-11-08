from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_mail import Message
from itsdangerous import URLSafeTimedSerializer
from flask_login import login_user, logout_user, login_required
from extensions import db, mail, login_manager
from models.user import User, Village, WORLD_SMALL_CELLS, BIG_SQUARE_SIZE
import random

auth_bp = Blueprint("auth", __name__)

# сериализатор для токенов
s = URLSafeTimedSerializer("Lp37JpyAMvKPucFXjn8D")

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form["username"]
        email = request.form["email"]
        password = request.form["password"]

        if User.query.filter_by(username=username).first():
            flash("Логин уже занят", "danger")
            return redirect("/register")

        user = User(username=username, email=email, password=password)
        db.session.add(user)
        db.session.commit()

        token = s.dumps(email, salt="email-confirm")
        link = url_for("auth.confirm_email", token=token, _external=True)
        msg = Message("Подтверждение регистрации", recipients=[email])
        msg.body = f"Привет, {username}! Перейди по ссылке: {link}"
        mail.send(msg)

        flash("Проверьте почту для подтверждения", "success")
        return redirect("/login")

    return render_template("register.html")


@auth_bp.route("/confirm/<token>")
def confirm_email(token):
    try:
        email = s.loads(token, salt="email-confirm", max_age=3600)
    except:
        flash("Ссылка устарела", "danger")
        return redirect("/login")

    user = User.query.filter_by(email=email).first()
    if user:
        user.confirmed = True
        gx = random.randint(0, WORLD_SMALL_CELLS // BIG_SQUARE_SIZE)
        gy = random.randint(0, WORLD_SMALL_CELLS // BIG_SQUARE_SIZE)
        user.x = gx * BIG_SQUARE_SIZE + 1
        user.y = gy * BIG_SQUARE_SIZE + 1
        v = Village(user_id=user.id)
        db.session.add(v)
        db.session.commit()
        flash("Email подтверждён!", "success")
    return redirect("/login")


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]
        user = User.query.filter_by(username=username, password=password).first()

        if user:
            if not user.confirmed:
                flash("Подтвердите email!", "danger")
                return redirect("/login")
            login_user(user)
            return redirect("/game")
        else:
            flash("Неверные данные", "danger")

    return render_template("login.html")


@auth_bp.route("/logout")
@login_required
def logout():
    logout_user()
    return redirect("/")
