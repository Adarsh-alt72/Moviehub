
import requests

from django.conf import settings
from django.core.management.base import BaseCommand
from accounts.models import Movie


class Command(BaseCommand):
    help = "Import trailers from TMDB safely"

    BASE_URL = "https://api.themoviedb.org/3"

    def add_arguments(self, parser):
        parser.add_argument(
            "--apply",
            action="store_true",
            help="Save trailers to the database. Without this, only preview."
        )

    def handle(self, *args, **options):
        api_key = settings.TMDB_API_KEY
        apply_changes = options["apply"]

        if not api_key:
            self.stdout.write(
                self.style.ERROR("TMDB API key not found.")
            )
            return

        movies = Movie.objects.all()

        found = 0
        not_found = 0
        skipped = 0

        self.stdout.write(
            self.style.WARNING(
                "PREVIEW MODE — database will not be changed."
                if not apply_changes
                else "APPLY MODE — matching trailers will be saved."
            )
        )

        for movie in movies:

            if movie.trailer_url:
                skipped += 1
                self.stdout.write(
                    f"Skipped: {movie.title} (trailer already exists)"
                )
                continue

            if movie.content_type == "movie":
                endpoint = f"{self.BASE_URL}/search/movie"
                media_type = "movie"

            elif movie.content_type == "tv_show":
                endpoint = f"{self.BASE_URL}/search/tv"
                media_type = "tv"

            else:
                not_found += 1
                continue

            try:
                response = requests.get(
                    endpoint,
                    params={
                        "api_key": api_key,
                        "query": movie.title,
                        "include_adult": "false",
                    },
                    timeout=20,
                )
                response.raise_for_status()

                results = response.json().get("results", [])
                matched = None

                for result in results:
                    tmdb_title = (
                        result.get("title")
                        if media_type == "movie"
                        else result.get("name")
                    )

                    if not tmdb_title:
                        continue

                    if tmdb_title.casefold() != movie.title.casefold():
                        continue

                    date_field = (
                        "release_date"
                        if media_type == "movie"
                        else "first_air_date"
                    )

                    tmdb_date = result.get(date_field, "")
                    tmdb_year = (
                        int(tmdb_date[:4])
                        if len(tmdb_date) >= 4
                        and tmdb_date[:4].isdigit()
                        else None
                    )

                    if tmdb_year == movie.release_year:
                        matched = result
                        break

                if not matched:
                    not_found += 1
                    self.stdout.write(
                        self.style.WARNING(
                            f"No exact title and year match: "
                            f"{movie.title} ({movie.release_year})"
                        )
                    )
                    continue

                video_url = (
                    f"{self.BASE_URL}/{media_type}/"
                    f"{matched['id']}/videos"
                )

                video_response = requests.get(
                    video_url,
                    params={"api_key": api_key},
                    timeout=20,
                )
                video_response.raise_for_status()

                videos = video_response.json().get("results", [])

                trailers = [
                    video for video in videos
                    if video.get("site") == "YouTube"
                    and video.get("type") == "Trailer"
                    and video.get("key")
                ]

                trailers.sort(
                    key=lambda video: (
                        not video.get("official", False),
                        video.get("iso_639_1") != "en",
                    )
                )

                if not trailers:
                    not_found += 1
                    self.stdout.write(
                        self.style.WARNING(
                            f"No YouTube trailer: {movie.title}"
                        )
                    )
                    continue

                trailer_key = trailers[0]["key"]
                trailer_url = (
                    f"https://www.youtube.com/embed/{trailer_key}"
                )

                found += 1

                self.stdout.write(
                    self.style.SUCCESS(
                        f"Found: {movie.title} ({movie.release_year})"
                    )
                )
                self.stdout.write(f"Trailer: {trailer_url}")

                if apply_changes:
                    movie.trailer_url = trailer_url
                    movie.save(update_fields=["trailer_url"])

            except requests.RequestException as error:
                self.stdout.write(
                    self.style.ERROR(
                        f"Request failed for {movie.title}: {error}"
                    )
                )

        self.stdout.write("\n========== IMPORT SUMMARY ==========")
        self.stdout.write(f"Trailers found: {found}")
        self.stdout.write(f"Not found: {not_found}")
        self.stdout.write(f"Already had trailers: {skipped}")
        self.stdout.write(
            f"Database updated: {'Yes' if apply_changes else 'No'}"
        )
        self.stdout.write("====================================")
