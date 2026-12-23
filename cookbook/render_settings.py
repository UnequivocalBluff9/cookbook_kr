"""Settings for the temporary public demo on Render."""
import os

from .settings import *

# Never use the development secret or debug mode in the public service.
SECRET_KEY = os.environ["SECRET_KEY"]
DEBUG = False

host = os.environ["RENDER_EXTERNAL_HOSTNAME"]
ALLOWED_HOSTS = [host]
CSRF_TRUSTED_ORIGINS = [f"https://{host}"]
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
SECURE_HSTS_SECONDS = 31536000
SECURE_HSTS_INCLUDE_SUBDOMAINS = True

MIDDLEWARE = list(MIDDLEWARE)
MIDDLEWARE.insert(1, "whitenoise.middleware.WhiteNoiseMiddleware")
STATIC_URL = "/static/"
STATIC_ROOT = BASE_DIR / "staticfiles"

ROOT_URLCONF = "cookbook.render_urls"

# SQLite and media files are temporary on the Free Render plan.
