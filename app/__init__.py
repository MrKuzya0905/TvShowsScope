from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from pathlib import Path

db = SQLAlchemy()


def create_app():
    app = Flask(__name__)

    base_dir = Path(__file__).resolve().parent.parent

    app.config["SQLALCHEMY_DATABASE_URI"] = (
        f"sqlite:///{base_dir / 'data' / 'seriesscope.db'}"
    )

    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
    app.config["SECRET_KEY"] = "seriesscope-secret-key"

    db.init_app(app)

    from app import routes

    app.register_blueprint(routes.main)

    with app.app_context():
        db.create_all()

    return app