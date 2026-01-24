# blueprints/places.py
import time, ipaddress, os
import uuid
from flask_login import current_user, login_required
from flask import Blueprint, current_app, redirect, render_template, request, url_for, send_from_directory
from model.connection import db
from model.model import Place, PlaceImage, User

from utils.roles import user_has_role


app = Blueprint('places', __name__)


@app.route('/all')
@login_required
@user_has_role("admin", "user")
def get_places():
    places_list = Place.query.all()
    return render_template('places/places.html', places=places_list)


# gestione form creazione nuovo luogo
@app.route("/create", methods=["GET", "POST"])
@login_required
def create_place():
    if request.method == "GET":
        return render_template("places/places_create.html")

    name = request.form.get("name", "").strip()
    description = request.form.get("description", "").strip()
    location = request.form.get("location", "").strip()

    try:
        cover_index = int(request.form.get("cover_index", 0))
    except ValueError:
        cover_index = 0

    place = Place(
        name=name,
        description=description,
        location=location,
        owner_id=current_user.id
    )
    db.session.add(place)
    db.session.flush()

    files = request.files.getlist("images")
    upload_dir = os.path.join(
        current_app.instance_path,
        "uploads", "places", str(place.id)
    )
    os.makedirs(upload_dir, exist_ok=True)

    saved = []
    try:
        for idx, f in enumerate(files):
            if not f or f.filename == "":
                continue

            ext = f.filename.rsplit(".", 1)[1].lower()
            filename = f"{uuid.uuid4().hex}.{ext}"
            path = os.path.join(upload_dir, filename)

            f.save(path)
            saved.append(path)

            img = PlaceImage(
                place_id=place.id,
                filename=filename,
                is_cover=(idx == cover_index),
                sort_order=idx
            )
            db.session.add(img)

        # fallback: se cover_index fuori range → prima immagine
        if not any(img.is_cover for img in place.images) and place.images:
            place.images[0].is_cover = True

        db.session.commit()
        return redirect(url_for("places.get_places"))

    except Exception as e:
        db.session.rollback()
        for p in saved:
            try:
                os.remove(p)
            except:
                pass
        raise

@app.route("/media/<int:place_id>/<path:filename>")
def place_media(place_id, filename):
    folder = os.path.join(current_app.instance_path, "uploads", "places", str(place_id))
    return send_from_directory(folder, filename)