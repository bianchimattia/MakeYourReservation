# blueprints/bookings.py
from datetime import datetime, timedelta
from flask import Blueprint, abort, jsonify, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from model.connection import db
from model.model import Place, Booking
from utils.roles import user_has_role

bookings = Blueprint("bookings", __name__)

@bookings.route("/new/<int:place_id>", methods=["GET", "POST"])
@login_required
@user_has_role("admin", "user")
def new_booking(place_id):
    place = Place.query.get_or_404(place_id)

    if request.method == "GET":
        return render_template("bookings/new.html", place=place)

    # POST: leggi input (stringhe -> datetime)
    date = request.form.get("date")          # "2026-01-24"
    start_time = request.form.get("start")   # "10:00"
    end_time = request.form.get("end")       # "12:00"

    start_at = datetime.fromisoformat(f"{date} {start_time}")
    end_at   = datetime.fromisoformat(f"{date} {end_time}")

    if end_at <= start_at:
        flash("Orario non valido.")
        return redirect(url_for("bookings.new_booking", place_id=place_id))

    # conflitto?
    conflict = Booking.query.filter(
        Booking.place_id == place_id,
        Booking.start_at < end_at,
        Booking.end_at > start_at
    ).first()

    if conflict:
        flash("Questo orario è già occupato.")
        return redirect(url_for("bookings.new_booking", place_id=place_id))

    b = Booking(place_id=place_id, user_id=current_user.id, start_at=start_at, end_at=end_at)
    db.session.add(b)
    db.session.commit()

    flash("Prenotazione creata!")
    return redirect(url_for("places.get_places"))


@bookings.route("/busy/<int:place_id>")
@login_required
def busy(place_id):
    date_str = request.args.get("date")
    if not date_str:
        return jsonify({"error": "Missing date"}), 400

    day = datetime.fromisoformat(date_str)      # "YYYY-MM-DD"
    day_end = day + timedelta(days=1)

    bookings_list = Booking.query.filter(
        Booking.place_id == place_id,
        Booking.start_at < day_end,
        Booking.end_at > day
    ).all()

    return jsonify([{
        "start": b.start_at.strftime("%H:%M"),
        "end": b.end_at.strftime("%H:%M")
    } for b in bookings_list])


@bookings.route("/cancel/<int:booking_id>", methods=["POST"])
@login_required
def cancel_booking(booking_id):
    b = Booking.query.get_or_404(booking_id)

    # autorizzazione: solo chi l'ha fatta (o admin)
    is_admin = current_user.has_role("admin")
    if b.user_id != current_user.id and not is_admin:
        abort(403)

    db.session.delete(b)
    db.session.commit()
    flash("Prenotazione annullata.")
    return redirect(url_for("auth.profile"))