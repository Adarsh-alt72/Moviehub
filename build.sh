
#!/usr/bin/env bash

set -o errexit

pip install -r requirements.txt

python manage.py collectstatic --no-input

python manage.py migrate

python manage.py import_movies

if [ -n "$ADMIN_RESET_PASSWORD" ]; then
python manage.py shell -c "from django.contrib.auth import get_user_model; print('PRODUCTION USERS:', list(get_user_model().objects.values_list('username', flat=True)))"fi