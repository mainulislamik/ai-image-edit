#!/bin/sh
set -e
python -m pip install --upgrade pip >/dev/null 2>&1 || true
python manage.py makemigrations api || true
python manage.py migrate
python manage.py runserver 0.0.0.0:8000
