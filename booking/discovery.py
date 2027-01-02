"""Search, filters and sorting, done by the database."""
from django.db.models import Exists, F, Min, OuterRef, Subquery
from django.utils import timezone
from django.utils.dateparse import parse_date

from .models import Movie, Show

TIME_SLOTS = {"morning": (0, 11), "afternoon": (12, 16), "evening": (17, 20), "night": (21, 23)}
SORTS = {"newest": "Newest", "price_low": "Price: low to high", "price_high": "Price: high to low"}


def _date(value):
    try:
        return parse_date(value or "")
    except ValueError:
        return None


def _int(value):
    return int(value) if value and value.isascii() and value.isdigit() and len(value) < 10 else None


def search(params):
    movies = Movie.objects.all()
    if q := params.get("q", "").strip():
        movies = movies.filter(title__icontains=q)
    if genre := _int(params.get("genre")):
        movies = movies.filter(genres=genre)
    if date := _date(params.get("released_from")):
        movies = movies.filter(release_date__gte=date)
    if date := _date(params.get("released_to")):
        movies = movies.filter(release_date__lte=date)

    # Show filters go into ONE subquery, so a single show must match all of them.
    show_filters = {}
    if city := params.get("city"):
        show_filters["screen__theatre__city"] = city
    if theatre := _int(params.get("theatre")):
        show_filters["screen__theatre"] = theatre
    if date := _date(params.get("show_date")):
        show_filters["start__date"] = date
    if slot := TIME_SLOTS.get(params.get("time")):
        show_filters["start__hour__range"] = slot
    language = _int(params.get("language"))
    upcoming = Show.objects.filter(movie=OuterRef("pk"), start__gt=timezone.now())
    if show_filters:
        if language:
            show_filters["language"] = language
        movies = movies.filter(Exists(upcoming.filter(**show_filters)))
    elif language:
        movies = movies.filter(languages=language)

    # Cheapest upcoming ticket among the shows that match the filters.
    cheapest = upcoming.filter(**show_filters).values("movie").annotate(p=Min("price")).values("p")
    movies = movies.annotate(min_price=Subquery(cheapest))

    sort = params.get("sort")
    if sort == "price_low":
        order = F("min_price").asc(nulls_last=True)
    elif sort == "price_high":
        order = F("min_price").desc(nulls_last=True)
    else:
        order = F("release_date").desc()
    return movies.order_by(order, "title", "pk")