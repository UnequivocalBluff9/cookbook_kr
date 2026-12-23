# Render demo deployment

This branch is separate from the coursework's main branch.
It uses Django 5.2 LTS, Gunicorn, WhiteNoise, and SQLite for a temporary demo.

Runtime: Python
Build command:
```sh
pip install -r requirements-render.txt && python manage.py makemigrations --check --dry-run && python manage.py test && python manage.py migrate --noinput && python manage.py collectstatic --noinput
```
Start command:
```sh
python manage.py migrate --noinput && gunicorn cookbook.wsgi:application --bind 0.0.0.0:$PORT --workers 1
```

Set DJANGO_SETTINGS_MODULE to cookbook.render_settings, and set SECRET_KEY to a generated secret in Render (never commit it).
Render supplies RENDER_EXTERNAL_HOSTNAME and PORT.
The free filesystem is ephemeral; database changes and uploaded photos are temporary.
No local database or account credentials are deployed.
