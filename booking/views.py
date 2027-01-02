from django.contrib.auth import login
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from . import discovery
from .forms import SignupForm
from .models import Genre, Language, Movie, Theatre


def home(request):
    movies = discovery.search(request.GET).prefetch_related("posters")[:24]
    return render(request, "home.html", {
        "movies": movies,
        "params": request.GET,
        "slots": discovery.TIME_SLOTS,
        "genres": Genre.objects.order_by("name"),
        "languages": Language.objects.order_by("name"),
        "theatres": Theatre.objects.order_by("city", "name"),
        "cities": Theatre.objects.values_list("city", flat=True).distinct().order_by("city"),
    })


def movie_detail(request, pk):
    movie = get_object_or_404(Movie.objects.prefetch_related(
        "genres", "languages", "posters", "cast__member"), pk=pk)
    shows = movie.shows.filter(start__gt=timezone.now()).select_related("screen__theatre", "language")[:20]
    return render(request, "movie.html", {"movie": movie, "shows": shows})


def signup(request):
    form = SignupForm(request.POST or None)
    if form.is_valid():
        login(request, form.save())
        return redirect("home")
    return render(request, "registration/signup.html", {"form": form})