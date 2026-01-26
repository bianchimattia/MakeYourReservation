# blueprints/bookings.py
from datetime import datetime, timedelta
from flask import Blueprint, abort, jsonify, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from model.connection import db
from model.model import Place, Booking
from utils.roles import user_has_role

app = Blueprint("bookings", __name__)

# creazione di una prenotazione
@app.route("/new/<int:place_id>", methods=["GET", "POST"])
@login_required
@user_has_role("admin", "user")
def new_booking(place_id):
    place = Place.query.get_or_404(place_id)

    # se è get restituisce il form della prenotazione
    if request.method == "GET":
        return render_template("bookings/new.html", place=place)

    # POST:
    date = request.form.get("date")          
    start_time = request.form.get("start")  
    end_time = request.form.get("end")   

    start_at = datetime.fromisoformat(f"{date} {start_time}")
    end_at   = datetime.fromisoformat(f"{date} {end_time}")

    # verifica che end non sia prima di start
    if end_at <= start_at:
        flash("Orario non valido.")
        return redirect(url_for("bookings.new_booking", place_id=place_id))
    
    # verifica che non sia in passato
    now = datetime.now()
    if start_at < now:
        flash("Non puoi prenotare in orari passati.")
        return redirect(url_for("bookings.new_booking", place_id=place_id))
    
    # verifica che start e end non siano uguali
    if end_at == start_at:
        flash("Gli orari inseriti non sono validi.")
        return redirect(url_for("bookings.new_booking", place_id=place_id))

    # controlla conflitti
    conflict = Booking.query.filter(
        Booking.place_id == place_id,
        Booking.start_at < end_at,
        Booking.end_at > start_at
    ).first()

    if conflict:
        flash("Questo orario è già occupato.")
        return redirect(url_for("bookings.new_booking", place_id=place_id))

    # crea la prenotazione
    b = Booking(place_id=place_id, user_id=current_user.id, start_at=start_at, end_at=end_at)
    db.session.add(b)
    db.session.commit()

    flash("Prenotazione creata!")
    return redirect(url_for("bookings.new_booking", place_id=place_id))


# restituisce gli orari occupati per un posto in un giorno specifico
@app.route("/busy/<int:place_id>")
@login_required
def busy(place_id):
    date_str = request.args.get("date")


    day = datetime.fromisoformat(date_str)      # "YYYY-MM-DD"
    day_end = day + timedelta(days=1)

    # cerca le prenotazioni che si sovrappongono con questo giorno
    bookings_list = Booking.query.filter(Booking.place_id == place_id,Booking.start_at < day_end,Booking.end_at > day).all()

    # ritorna gli orari occupati
    return jsonify([{ "start": b.start_at.strftime("%H:%M"), "end": b.end_at.strftime("%H:%M") } for b in bookings_list])

# annulla una prenotazione
@app.route("/cancel/<int:booking_id>", methods=["POST"])
@login_required
def cancel_booking(booking_id):
    b = Booking.query.get_or_404(booking_id)

    db.session.delete(b)
    db.session.commit()
    flash("Prenotazione annullata.")
    return redirect(url_for("auth.profile"))