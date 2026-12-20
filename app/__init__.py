from flask import Flask
from flask_cors import CORS
from flask_migrate import Migrate

from .config import Config
from .database import db, init_app as init_database
from .routes.campaigns import campaigns
from .routes.customers import customers
from .routes.model_routes import model_routes
from .routes.training_runs import training_runs


migrate = Migrate()


def create_app(test_config=None):
    app = Flask(__name__, static_folder=None)
    app.config.from_object(Config)
    CORS(app, origins=["http://localhost:5001"])

    if test_config:
        app.config.update(test_config)

    init_database(app)
    migrate.init_app(app, db, directory="migrations")

    app.register_blueprint(training_runs)
    app.register_blueprint(model_routes)
    app.register_blueprint(customers)
    app.register_blueprint(campaigns)

    return app
