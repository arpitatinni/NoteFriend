import os

class Config:
    SECRET_KEY = 'examarchive-secret-key-change-this-later'
    SQLALCHEMY_DATABASE_URI = 'sqlite:///examarchive.db'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    UPLOAD_FOLDER = os.path.join('app', 'static', 'uploads')
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16 MB max upload size
    ALLOWED_EXTENSIONS = {'pdf'}