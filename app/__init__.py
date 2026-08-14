from flask import Flask
from .extensions import db, login_manager


def create_app():
    app = Flask(__name__)

    app.config['SECRET_KEY'] = 'super_secret_key'
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///bank.db'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

    db.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = "main.login"

    from .routes import main
    app.register_blueprint(main)

    # DB tables create honge pehli baar app chalne par
    with app.app_context():
        db.create_all()

    return app
