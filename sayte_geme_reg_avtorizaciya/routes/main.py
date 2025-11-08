# routes/main.py
from flask import Blueprint, redirect
from flask_login import login_required

main_bp = Blueprint("main", __name__)

@main_bp.route("/")
def index():
    return redirect("/login")