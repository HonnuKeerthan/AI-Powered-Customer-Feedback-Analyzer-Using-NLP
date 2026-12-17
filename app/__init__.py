import os
from flask import Flask
from config import Config
from .database import db
from .routes.web import web
from .routes.api import api
def create_app(overrides=None):
    app=Flask(__name__)
    app.config.from_object(Config)
    app.config.update(overrides or {})
    os.makedirs(app.config["UPLOADS"],exist_ok=True)
    db.init(app)
    app.register_blueprint(web)
    app.register_blueprint(api,url_prefix="/api")
    return app
