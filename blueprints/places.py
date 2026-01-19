# blueprints/places.py
import time, ipaddress, os
from flask_login import login_required
from flask import Blueprint, render_template
from model.connection import db
from model.model import User

from utils.roles import user_has_role


app = Blueprint('places', __name__)


@app.route('/all')
@login_required
@user_has_role("admin", "user")
def get_places():
    return render_template('places/places.html')

@app.route('/create')
@login_required
@user_has_role("admin", "user")
def create():
    return render_template('places/places_create.html')

# @app.route('/create', methods=['POST'])
# @login_required
# @user_has_role("admin", "user")
# def create():
#     return render_template('places/places.html')