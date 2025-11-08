# routes/game.py
from flask import Blueprint, render_template, redirect, flash, request
from flask_login import login_required, current_user
from extensions import db, socketio
from models.user import User, Village
from models.army import Unit, Army

game_bp = Blueprint("game", __name__)

@game_bp.route("/game")
@login_required
def game():
    v = Village.query.filter_by(user_id=current_user.id).first()
    players = [
        {"id": u.id, "username": u.username, "x": u.x, "y": u.y, "faction": u.faction}
        for u in User.query.all()
    ]
    armies = [
        {"id": a.id, "user_id": a.user_id, "x": a.x, "y": a.y, "units": a.units}
        for a in Army.query.all()
    ]
    return render_template("game.html", village=v, players=players, armies=armies)

@game_bp.route("/create_army", methods=["POST"])
@login_required
def create_army():
    num = int(request.form.get("count", 0))
    if num <= 0:
        flash("Введите количество!", "danger")
        return redirect("/game")

    village = Village.query.filter_by(user_id=current_user.id).first()
    unit = Unit()
    total_cost = {res: val * num for res, val in unit.cost.items()}
    for res, cost in total_cost.items():
        if getattr(village, res) < cost:
            flash(f"Недостаточно {res}!", "danger")
            return redirect("/game")

    for res, cost in total_cost.items():
        setattr(village, res, getattr(village, res) - cost)

    army = Army(user_id=current_user.id, x=village.x, y=village.y, units={unit.name: num})
    db.session.add(army)
    db.session.commit()

    flash(f"Армия из {num} мечников создана!", "success")
    return redirect("/game")

@socketio.on("move_army")
def move_army(data):
    army = Army.query.get(data.get("id"))
    if not army or army.user_id != current_user.id:
        return
    army.x = data.get("x")
    army.y = data.get("y")
    db.session.commit()
    socketio.emit("army_moved", {
        "id": army.id, "x": army.x, "y": army.y, "units": army.units
    }, broadcast=True)