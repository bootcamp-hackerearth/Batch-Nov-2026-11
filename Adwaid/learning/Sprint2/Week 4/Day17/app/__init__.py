from flask import Flask

from config import Config


def create_app():

    app = Flask(__name__)
    
    app.config.from_object(Config)

    print(app.config["APP_NAME"])

    from app.students import students_bp
    
    

    app.register_blueprint(
        students_bp,
        url_prefix="/api/students"
    )
    
    

    return app