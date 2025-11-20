from dotenv import load_dotenv
import os
load_dotenv()
class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "supersecretkey")  # Replace with a generated key in production
    SQLALCHEMY_DATABASE_URI = 'sqlite:///site.db'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    UPLOAD_FOLDER = os.path.join(os.getcwd(), "uploads")
    GROQ_API_KEY = os.getenv("GROQ_API_KEY")
    # Comma-separated origins, defaults allow localhost on any port (supports fnmatch patterns)
    _raw_allowed_origins = os.getenv("ALLOWED_ORIGINS", "http://localhost:*,http://127.0.0.1:*")
    ALLOWED_ORIGINS = [
        origin.strip()
        for origin in _raw_allowed_origins.split(",")
        if origin.strip()
    ]

