from flask import Flask
from flask_cors import CORS
from sqlalchemy import text

from app.config import Config
from app.extensions import db, migrate





def create_app():

    app = Flask(__name__)

    app.config.from_object(Config)


    CORS(app)

    db.init_app(app)
    migrate.init_app(app, db)


    # Models:
    from app.models import Category, Product


    # Routes:
    from app.routes import category_bp
    from app.routes import product_bp

    app.register_blueprint(category_bp)
    app.register_blueprint(product_bp)

    @app.route("/")

    def home():
        return "Hello, World!"


    @app.route("/test-db")
    def test_db():
        try:
            db.session.execute(text("SELECT 1"))
            return "Database connection successful"
        except Exception as e:
            return f"Database connection failed: {e}"

    return app