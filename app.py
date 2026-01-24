# app.py
from flask import Flask, redirect, url_for
from flask_migrate import Migrate
from model.connection import db
from model.model import init_db
from dotenv import load_dotenv
load_dotenv()

app = Flask(__name__)


app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///makeyour-reservation.db'
app.config['SECRET_KEY'] = '12345'

from blueprints.auth import login_manager, app as auth_blueprint
from blueprints.places import app as places_blueprint
from blueprints.bookings import bookings as bookings_blueprint

app.register_blueprint(auth_blueprint, url_prefix='/auth')
app.register_blueprint(places_blueprint, url_prefix='/places')
app.register_blueprint(bookings_blueprint, url_prefix="/bookings")


db.init_app(app)
login_manager.init_app(app)


migrate = Migrate(app, db)
with app.app_context():
    init_db()

@app.route("/")
def home():
    return redirect(url_for('auth.login'))


    
if __name__ == '__main__':
    app.run(debug=True)
