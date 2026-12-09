import os
from datetime import timedelta
from dotenv import load_dotenv

load_dotenv()

class Config:
    SECRET_KEY = os.getenv("SECRET_KEY")

    SQLALCHEMY_DATABASE_URI = os.getenv("DATABASE_URL")
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Produção: HTTPS obrigatório para o cookie de sessão
    PRODUCAO = os.getenv("FLASK_ENV") == "production"

    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    SESSION_COOKIE_SECURE = PRODUCAO

    PERMANENT_SESSION_LIFETIME = timedelta(hours=8)

    RATELIMIT_STORAGE_URI = "memory://"
