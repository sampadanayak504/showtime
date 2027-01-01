from django.shortcuts import get_object_or_404, render
from django.utils import timezone

from .models import Movie


def home(request):
    movies = Movie.objects.order_by("-release_date").prefetch_related("genres", "posters")[:24]
    return render(request, "home.html", {"movies": movies})


def movie_detail(request, pk):
    movie = get_object_or_404(Movie, pk=pk)
    shows = (movie.shows.filter(start__gt=timezone.now())
             .select_related("screen__theatre", "language")[:20])
    return render(request, "movie.html", {"movie": movie, "shows": shows})