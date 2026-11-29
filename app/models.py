from app import db
from werkzeug.security import generate_password_hash, check_password_hash

class Series(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    title = db.Column(db.String(255), nullable=False)
    year_released = db.Column(db.Integer)

    content_rating = db.Column(db.String(50))
    imdb_rating = db.Column(db.Float)
    r_rating = db.Column(db.Float)

    genre = db.Column(db.String(255))
    description = db.Column(db.Text)

    seasons = db.Column(db.Integer)
    streaming_platform = db.Column(db.Text)


class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)