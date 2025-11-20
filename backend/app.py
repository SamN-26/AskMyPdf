# # app.py
# from dotenv import load_dotenv
# load_dotenv()

# from flask import Flask
# from flask_cors import CORS
# from config import Config
# from models import db

# # Blueprint imports
# from routes.auth import auth_bp
# from routes.upload import upload_bp
# from routes.chat import chat_bp


# def create_app():
#     app = Flask(__name__)
#     app.config.from_object(Config)

#     CORS(app, resources={r"/*": {"origins": "*"}}, supports_credentials=True)
#     db.init_app(app)

#     # Register Blueprints
#     app.register_blueprint(auth_bp, url_prefix="/auth")
#     app.register_blueprint(upload_bp, url_prefix="/pdf")
#     app.register_blueprint(chat_bp, url_prefix="/chat")

#     @app.route("/")
#     def index():
#         return "Welcome to Policy Pal API!"

#     with app.app_context():
#         db.create_all()

#     return app


# if __name__ == "__main__":
#     app = create_app()
#     app.run(debug=True)

# app.py
from dotenv import load_dotenv
load_dotenv()

from flask import Flask, request
from fnmatch import fnmatch
from flask_cors import CORS
from config import Config
from models import db

# Blueprints
from routes.auth import auth_bp
from routes.upload import upload_bp
from routes.chat import chat_bp

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    allow_all = "*" in Config.ALLOWED_ORIGINS
    cors_origins = "*" if allow_all else Config.ALLOWED_ORIGINS

    # Restrict CORS to configured origins while allowing credentials
    CORS(
        app,
        resources={r"/*": {"origins": cors_origins}},
        allow_headers=["Content-Type", "Authorization"],
        supports_credentials=True
    )

    def origin_allowed(origin: str) -> bool:
        if not origin:
            return False
        for allowed in Config.ALLOWED_ORIGINS:
            if allowed == "*" or fnmatch(origin, allowed):
                return True
        return False

    # Guarantee all responses include scoped CORS headers
    @app.after_request
    def apply_cors(response):
        origin = request.headers.get("Origin")
        if origin_allowed(origin):
            response.headers["Access-Control-Allow-Origin"] = origin
            response.headers.setdefault("Vary", "Origin")
        response.headers["Access-Control-Allow-Headers"] = "Content-Type, Authorization"
        response.headers["Access-Control-Allow-Methods"] = "GET, POST, PUT, DELETE, OPTIONS"
        response.headers["Access-Control-Allow-Credentials"] = "true"
        return response

    # GLOBAL OPTIONS HANDLER (fixes 415)
    @app.route("/", defaults={"path": ""}, methods=["OPTIONS"])
    @app.route("/<path:path>", methods=["OPTIONS"])
    def options_handler(path):
        return ("", 200)

    # Init DB
    db.init_app(app)

    # Register blueprints
    app.register_blueprint(auth_bp, url_prefix="/auth")
    app.register_blueprint(upload_bp, url_prefix="/pdf")
    app.register_blueprint(chat_bp, url_prefix="/chat")

    @app.route("/")
    def index():
        return "Welcome to Policy Pal API!"

    with app.app_context():
        db.create_all()

    return app


if __name__ == "__main__":
    app = create_app()
    app.run(debug=True)
