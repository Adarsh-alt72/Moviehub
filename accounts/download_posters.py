import os
import sys
import django
import requests

from pathlib import Path

# Locate the main Django project folder
BASE_DIR = Path(__file__).resolve().parent.parent

# Add the project folder to Python's search path
sys.path.insert(0, str(BASE_DIR))

# Connect this script to Django
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "Netflix.settings")
django.setup()

from django.conf import settings
from accounts.models import Movie


API_KEY = settings.TMDB_API_KEY

POSTER_DIR = (
    Path(settings.BASE_DIR)
    / "accounts"
    / "static"
    / "accounts"
    / "posters"
)

IMAGE_URL = "https://image.tmdb.org/t/p/w500"

if not API_KEY:
    raise ValueError("TMDB API key not found!")

POSTER_DIR.mkdir(parents=True, exist_ok=True)


def download_movie_poster(item):

    # Choose the correct TMDB search endpoint
    if item.content_type == "tv_show":
        endpoint = "https://api.themoviedb.org/3/search/tv"
    else:
        endpoint = "https://api.themoviedb.org/3/search/movie"

    params = {
        "api_key": API_KEY,
        "query": item.title,
    }

    try:
        response = requests.get(
            endpoint,
            params=params,
            timeout=20
        )
        response.raise_for_status()

        results = response.json().get("results", [])

        if not results:
            print(f"Not found: {item.title}")
            return

        # Prefer an exact title match when available
        def normalize(value):
            return value.lower().replace(" ", "").replace("'", "")

        matched = next(
            (
                result for result in results
                if normalize(
                    result.get("title") or result.get("name", "")
                ) == normalize(item.title)
            ),
            results[0]
        )

        poster_path = matched.get("poster_path")

        if not poster_path:
            print(f"No poster available: {item.title}")
            return

        # Keep the filename already stored in the database
        filename = Path(item.poster).name
        poster_file = POSTER_DIR / filename

        if poster_file.exists():
            print(f"Already exists: {item.title}")
            return

        # Download the poster image
        image_response = requests.get(
            IMAGE_URL + poster_path,
            timeout=20
        )
        image_response.raise_for_status()

        poster_file.write_bytes(image_response.content)

        print(f"Downloaded: {item.title}")

    except requests.RequestException as error:
        print(f"Error downloading {item.title}: {error}")


# Process all movies and TV shows
for item in Movie.objects.all():
    download_movie_poster(item)

print("\nPoster download process completed!")
