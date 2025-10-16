from middleware.Interceptor import interceptor
from middleware.cors import apply_cors


def register_middleware(app):
    app.before_request(interceptor)
    apply_cors(app)