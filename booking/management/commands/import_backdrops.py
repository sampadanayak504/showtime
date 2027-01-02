from django.core.management.base import BaseCommand

from booking.models import Movie

from .import_media import find


class Command(BaseCommand):
    help = "Add wide banner images from TMDB"

    def handle(self, *args, **options):
        for movie in Movie.objects.filter(backdrop_url=""):
            try:
                match = find(movie)
            except OSError as error:
                self.stdout.write(f"Failed: {movie.title} ({error})")
                continue
            if match and match.get("backdrop_path"):
                movie.backdrop_url = "https://image.tmdb.org/t/p/w1280" + match["backdrop_path"]
                movie.save(update_fields=["backdrop_url"])
                self.stdout.write(f"done: {movie.title}")