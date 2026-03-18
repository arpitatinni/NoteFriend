import os

class Config:
    SECRET_KEY = 'examarchive-secret-key-change-this-later'
    SQLALCHEMY_DATABASE_URI = 'sqlite:///examarchive.db'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    UPLOAD_FOLDER = os.path.join(os.path.abspath(os.path.dirname(__file__)), 'app', 'static', 'uploads')
    MAX_CONTENT_LENGTH = 100 * 1024 * 1024
    ALLOWED_EXTENSIONS = {'pdf'}