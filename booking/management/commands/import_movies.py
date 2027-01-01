import json
import os
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from django.core.management.base import BaseCommand, CommandError

from booking.models import Genre, Language, Movie

API = "https://api.themoviedb.org/3"


def tmdb(path, **params):
    request = Request(f"{API}{path}?{urlencode(params)}",
                      headers={"Authorization": f"Bearer {os.environ['TMDB_TOKEN']}"})
    with urlopen(request, timeout=20) as response:
        return json.load(response)


def certificate(details):
    for country in details.get("release_dates", {}).get("results", []):
        if country["iso_3166_1"] == "IN":
            for release in country["release_dates"]:
                value = release["certification"].replace(" ", "").replace("+", "").upper()
                found = {"U": "U", "A": "A", "UA": "UA 13+", "U/A": "UA 13+", "UA7": "UA 7+",
                         "UA13": "UA 13+", "UA16": "UA 16+"}.get(value)
                if found:
                    return found
    return "UA 13+"  # no Indian rating listed: check these in admin


def save(movie_id):
    data = tmdb(f"/movie/{movie_id}", append_to_response="release_dates")
    if not data.get("runtime") or not data.get("release_date") or not data.get("genres"):
        return False
    title = data["title"][:120]
    if Movie.objects.filter(title__iexact=title, release_date__year=data["release_date"][:4]).exists():
        return False
    movie = Movie.objects.create(
        title=title, duration=data["runtime"], release_date=data["release_date"],
        certificate=certificate(data), description=data.get("overview", ""))
    movie.genres.set([Genre.objects.get_or_create(name=g["name"])[0] for g in data["genres"]])
    code = data["original_language"]
    name = next((s["english_name"] for s in data.get("spoken_languages", [])
                 if s["iso_639_1"] == code), code.upper())
    movie.languages.add(Language.objects.get_or_create(name=name)[0])
    return True


class Command(BaseCommand):
    help = "Import popular Indian and international movies from TMDB"

    def add_arguments(self, parser):
        parser.add_argument("--pages", type=int, default=3, help="20 movies per page, per group")

    def handle(self, *args, **options):
        if not os.getenv("TMDB_TOKEN"):
            raise CommandError("Set TMDB_TOKEN first.")
        added = 0
        for group in ({"with_origin_country": "IN"}, {}):
            for page in range(1, options["pages"] + 1):
                found = tmdb("/discover/movie", sort_by="vote_count.desc", include_adult="false",
                             page=page, **group)
                for item in found["results"]:
                    added += save(item["id"])
                self.stdout.write(f"{added} movies added so far")