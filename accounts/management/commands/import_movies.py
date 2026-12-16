
import csv
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from accounts.models import Movie


class Command(BaseCommand):
    help = "Import movies and TV shows from CSV"

    def handle(self, *args, **kwargs):

        # Locate the CSV file
        csv_file = Path(settings.BASE_DIR) / "data" / "movies.csv"

        if not csv_file.exists():
            raise CommandError(f"CSV file not found: {csv_file}")

        created_count = 0
        updated_count = 0

        # Read CSV file
        with open(csv_file, "r", encoding="utf-8-sig", newline="") as file:

            reader = csv.DictReader(file)

            # Clean CSV column names
            if not reader.fieldnames:
                raise CommandError("CSV file is empty or has no headers.")

            reader.fieldnames = [
                name.strip().lower() for name in reader.fieldnames
            ]

            self.stdout.write(f"CSV PATH: {csv_file}")
            self.stdout.write(f"CSV HEADERS: {reader.fieldnames}")

            # Check required columns
            required_columns = {
                "title",
                "description",
                "poster",
                "release_year",
                "genre",
                "trailer_url",
                "content_type",
                "is_featured",
                "backdrops",
            }

            missing_columns = required_columns - set(reader.fieldnames)

            if missing_columns:
                raise CommandError(
                    f"Missing CSV columns: {', '.join(sorted(missing_columns))}"
                )

            # Import each record
            for row in reader:

                if not row.get("title"):
                    continue

                genres = row["genre"].replace("|", ", ")

                movie, created = Movie.objects.update_or_create(
                    title=row["title"].strip(),
                               release_year=int(row["release_year"]),
           defaults={
               "description": row["description"].strip(),
               "poster": row["poster"].strip(),
               "genre": genres,
               "trailer_url": row["trailer_url"].strip(),
               "content_type": row["content_type"].strip().lower(),
               "is_featured": (row.get("is_featured") or "").strip().lower() == "true",
               "backdrop": (row.get("backdrops") or "").strip(),
},
                )

                if created:
                    created_count += 1
                else:
                    updated_count += 1

        self.stdout.write(
            self.style.SUCCESS(
                f"Import complete! Created: {created_count}, "
                f"Updated: {updated_count}"
            )
        )
