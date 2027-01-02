from django.core.management.base import BaseCommand
from django.utils import timezone

from booking.models import Show


def price_for(movie):
    if (timezone.localdate() - movie.release_date).days <= 550:
        return 300
    return 240 if movie.release_date.year >= 2020 else 180


class Command(BaseCommand):
    help = "Set ticket prices by how new the movie is"

    def handle(self, *args, **options):
        shows = list(Show.objects.select_related("movie"))
        for show in shows:
            show.price = price_for(show.movie)
        Show.objects.bulk_update(shows, ["price"], batch_size=500)
        self.stdout.write(f"Updated {len(shows)} shows")