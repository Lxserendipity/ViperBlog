from flask_cors import CORS


def apply_cors(app):
    CORS(app, supports_credentials=True, origins=["http://localhost:5173"],)