# blueprints/places.py
import time, ipaddress, os
import uuid
from flask_login import current_user, login_required
from flask import Blueprint, flash, current_app, redirect, render_template, request, url_for, send_from_directory
from model.connection import db
from model.model import Booking, Place, PlaceImage, User

from utils.roles import user_has_role


app = Blueprint('places', __name__)

# lista dei luoghi
@app.route('/all')
@login_required
@user_has_role("admin", "user")
def get_places():
    places_list = Place.query.all()
    return render_template('places/places.html', places=places_list)


# gestione form creazione nuovo luogo - aiuto con chatgpt
@app.route("/create", methods=["GET", "POST"])
@login_required
def create_place():
    #se GET mostra il form
    if request.method == "GET":
        return render_template("places/places_create.html")

    # POST:
    name = request.form.get("name", "").strip()
    description = request.form.get("description", "").strip()
    location = request.form.get("location", "").strip()

    # cover_index è il numero che indica l'immagine di copertina
    try:
        cover_index = int(request.form.get("cover_index", 0))
    except ValueError:
        cover_index = 0

    # crea il luogo
    place = Place(name=name,description=description,location=location,owner_id=current_user.id)
    db.session.add(place)
    db.session.flush()

    # gestione upload immagini
    files = request.files.getlist("images")
    # creare directory upload/places che contiene le immagini dei luoghi
    upload_dir = os.path.join(
        current_app.instance_path,
        "uploads", "places", str(place.id)
    )
    os.makedirs(upload_dir, exist_ok=True)

    saved = []
    try:
        # ottiene le immagini salvate nella cartelle uploads/places/<place_id>
        for idx, f in enumerate(files):
            if not f or f.filename == "":
                continue

            # estrae l'estensione del file (jpg, png, ecc.)
            ext = f.filename.rsplit(".", 1)[1].lower()
            # genera un nome file unico per evitare conflitti
            filename = f"{uuid.uuid4().hex}.{ext}"
            path = os.path.join(upload_dir, filename)

            # salva il file su disco
            f.save(path)
            saved.append(path)

            # crea il record PlaceImage nel database
            img = PlaceImage(place_id=place.id,filename=filename,is_cover=(idx == cover_index),sort_order=idx)
            db.session.add(img)

        # se nessun immagine è cover, la prima lo diventa
        if not any(img.is_cover for img in place.images) and place.images:
            place.images[0].is_cover = True

        db.session.commit()
        return redirect(url_for("places.get_places"))

    except Exception as e:
        db.session.rollback()
        # rimuove i file salvati in caso di errore
        for p in saved:
            try:
                os.remove(p)
            except:
                pass
        raise

# eliminazone di un luogo
@app.route("/delete/<int:place_id>", methods=["POST"])
@login_required
def delete_place(place_id):
    place = Place.query.get_or_404(place_id)


    # elimina le immagini dal filesystem
    upload_dir = os.path.join(
        current_app.instance_path,
        "uploads", "places", str(place.id)
    )
    if os.path.exists(upload_dir):
        for filename in os.listdir(upload_dir):
            file_path = os.path.join(upload_dir, filename)
            try:
                os.remove(file_path)
            except Exception as e:
                pass
        try:
            os.rmdir(upload_dir)
        except Exception as e:
            pass

    Booking.query.filter_by(place_id=place.id).delete()
    PlaceImage.query.filter_by(place_id=place.id).delete()

    # elimina il luogo dal database
    db.session.delete(place)
    db.session.commit()

    flash("Luogo eliminato con successo.")
    return redirect(url_for("auth.profile"))

# restituisce le immagini di un luogo
@app.route("/media/<int:place_id>/<path:filename>")
def place_media(place_id, filename):
    # costruisce il percorso della cartella che contiene le immagini del luogo (es: instace/uploads/places/1)
    folder = os.path.join(current_app.instance_path, "uploads", "places", str(place_id))
    # ritorna il file richeiesto al browser
    return send_from_directory(folder, filename)


