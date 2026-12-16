
#!/usr/bin/env bash

set -o errexit

pip install -r requirements.txt

python manage.py collectstatic --no-input

python manage.py migrate

python manage.py import_movies

if [ -n "$ADMIN_RESET_PASSWORD" ]; then
    python manage.py shell -c "import os; from django.contrib.auth import get_user_model; User=get_user_model(); u=User.objects.get(username='adarsh'); u.set_password(os.environ['ADMIN_RESET_PASSWORD']); u.save(); print('Admin password reset successfully')"
fi