from datetime import timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

from booking.models import Movie, Screen, Show, Theatre

THEATRES = [("Galaxy Cinema", "Mumbai"), ("Riverside Screens", "Pune"), ("Lotus Talkies", "Bengaluru")]
SLOTS = [(9, 150), (13, 200), (17, 220), (21, 260)]  # hour, ticket price


class Command(BaseCommand):
    help = "Create theatres, screens and two weeks of shows"

    def handle(self, *args, **options):
        screens = []
        for name, city in THEATRES:
            theatre, _ = Theatre.objects.get_or_create(name=name, city=city)
            for number in (1, 2, 3):
                screen, _ = Screen.objects.get_or_create(theatre=theatre, name=f"Screen {number}")
                screens.append(screen)

        movies = list(Movie.objects.filter(duration__lte=230).order_by("-release_date")[:36])
        if not movies:
            self.stdout.write("Add movies first.")
            return

        midnight = timezone.localtime().replace(hour=0, minute=0, second=0, microsecond=0)
        added = 0
        for day in range(14):
            for s, screen in enumerate(screens):
                for h, (hour, price) in enumerate(SLOTS):
                    movie = movies[(s * len(SLOTS) + h + day) % len(movies)]
                    _, created = Show.objects.get_or_create(
                        screen=screen, start=midnight + timedelta(days=day, hours=hour),
                        defaults={"movie": movie, "price": price, "language": movie.languages.first()})
                    added += created
        self.stdout.write(f"{added} shows added.")