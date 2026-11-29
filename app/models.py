from app import db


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