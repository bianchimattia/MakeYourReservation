# model/model.py
import os
from model.connection import db
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash


user_roles = db.Table('user_roles',
    db.Column('user_id', db.Integer, db.ForeignKey('user.id')),
    db.Column('role_id', db.Integer, db.ForeignKey('role.id'))
)

class Role(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), unique=False)

    def __repr__(self):
        return f'<Role {self.name}>'

class User(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(128))

    # Relazione many-to-many tra User e Role
    roles = db.relationship('Role', secondary=user_roles, backref=db.backref('users', lazy='dynamic'))
    bookings = db.relationship("Booking", backref="user", cascade="all, delete-orphan")


    add_ts = db.Column(db.DateTime, nullable=False, default=db.func.current_timestamp())

    def set_password(self, password):
        """Imposta la password criptata."""
        self.password_hash = generate_password_hash(password)

    def has_role(self, role_name):
        return any(role.name == role_name for role in self.roles)

    def check_password(self, password):
        """Verifica se la password è corretta."""
        return check_password_hash(self.password_hash, password)
    
    def __str__(self):
        user = f'User(id={self.id}, username={self.username}, email={self.email}, added={self.add_ts})'
        return user
    
    def __repr__(self):
        return f'<User = {self.to_dict}>'
    
    def to_dict(self):
        
        alt = {}
        alt['id'] = self.id
        alt['username'] = self.username
        alt['email'] = self.email
        alt['added'] = self.add_ts.isoformat()
        
        return alt
    
class Place(db.Model):
    __tablename__ = "places" 
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)
    description = db.Column(db.String(200), unique=True, nullable=False)
    location = db.Column(db.String(200), nullable=False)
    owner_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    created_at = db.Column(db.DateTime, nullable=False, default=db.func.current_timestamp())

    images = db.relationship( "PlaceImage", backref="place", cascade="all, delete-orphan", order_by="PlaceImage.sort_order.asc()")
    bookings = db.relationship("Booking", backref="place", cascade="all, delete-orphan")

    @property
    def cover(self):
        for img in self.images:
            if img.is_cover:
                return img
        return self.images[0] if self.images else None

    def __repr__(self):
        return f'<Place {self.name} located at {self.location}>'
    
class PlaceImage(db.Model):
    __tablename__ = "place_images"

    id = db.Column(db.Integer, primary_key=True)
    place_id = db.Column(db.Integer, db.ForeignKey("places.id"), nullable=False)

    filename = db.Column(db.String(255), nullable=False)
    is_cover = db.Column(db.Boolean, default=False, nullable=False)
    sort_order = db.Column(db.Integer, default=0, nullable=False)

    created_at = db.Column(db.DateTime, nullable=False, default=db.func.current_timestamp())

class Booking(db.Model):
    __tablename__ = "bookings"

    id = db.Column(db.Integer, primary_key=True)
    place_id = db.Column(db.Integer, db.ForeignKey("places.id"), nullable=False)
    user_id  = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)

    start_at = db.Column(db.DateTime, nullable=False)
    end_at   = db.Column(db.DateTime, nullable=False)

    created_at = db.Column(db.DateTime, nullable=False, default=db.func.current_timestamp())



def init_db():  

    # Verifica se i ruoli esistono già
    if not db.session.execute(db.select(Role).filter_by(name='admin')).scalars().first():
        admin_role = Role(name='admin')
        db.session.add(admin_role)
        db.session.commit()

    if not db.session.execute(db.select(Role).filter_by(name='user')).scalars().first():
        user_role = Role(name='user')
        db.session.add(user_role)
        db.session.commit()

    # Verifica se l'utente admin esiste già
    if not db.session.execute(db.select(User).filter_by(username='admin')).scalars().first():
        admin_user = User(username=os.getenv("PORTAL_ADMIN_USERNAME"), email="admin@example.com")
        admin_user.set_password(os.getenv("PORTAL_ADMIN_PASSWORD", "Admin$00"))

        # Aggiunge il ruolo 'admin' all'utente
        admin_role = db.session.execute(db.select(Role).filter_by(name='admin')).scalars().first()
        admin_user.roles.append(admin_role)

        db.session.add(admin_user)
        db.session.commit()
