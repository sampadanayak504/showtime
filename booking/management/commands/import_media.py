from django.core.management.base import BaseCommand

from booking.models import CastMember, CastRole, Movie, Poster

from .import_movies import tmdb

IMAGE = "https://image.tmdb.org/t/p/w500"
LANGUAGES = "en,hi,ta,te,kn,ml,mr,null"


def find(movie):
    results = tmdb("/search/movie", query=movie.title,
                   primary_release_year=movie.release_date.year)["results"]
    exact = [r for r in results if r["title"].lower() == movie.title.lower()]
    return (exact or results or [None])[0]


def add_media(movie):
    match = find(movie)
    if not match:
        return False
    data = tmdb(f"/movie/{match['id']}", append_to_response="videos,images,credits",
                include_video_language=LANGUAGES, include_image_language=LANGUAGES)

    videos = [v for v in data["videos"]["results"] if v["site"] == "YouTube" and v["type"] == "Trailer"]
    videos.sort(key=lambda v: not v.get("official"))  # official trailers first
    if videos:
        movie.trailer_url = f"https://www.youtube.com/watch?v={videos[0]['key']}"
        movie.save(update_fields=["trailer_url"])

    paths = [data.get("poster_path")] + [p["file_path"] for p in data["images"]["posters"]]
    for path in list(dict.fromkeys(p for p in paths if p))[:3]:
        Poster.objects.get_or_create(movie=movie, image_url=IMAGE + path)

    for person in data["credits"]["cast"][:6]:
        member, _ = CastMember.objects.get_or_create(name=person["name"][:100])
        CastRole.objects.get_or_create(movie=movie, member=member,
                                       defaults={"character": person.get("character", "")[:100]})
    return True


class Command(BaseCommand):
    help = "Add trailers, posters and cast from TMDB"

    def handle(self, *args, **options):
        movies = list(Movie.objects.filter(posters__isnull=True))
        for number, movie in enumerate(movies, 1):
            try:
                found = add_media(movie)
            except OSError as error:
                self.stdout.write(f"Failed: {movie.title} ({error})")
                continue
            self.stdout.write(f"{number}/{len(movies)} {'done' if found else 'not found'}: {movie.title}")