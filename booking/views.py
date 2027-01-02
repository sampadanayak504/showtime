from django.contrib.auth import login
from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from . import discovery
from .forms import SignupForm
from .models import Genre, Language, Movie, Theatre


def home(request):
    movies = discovery.search(request.GET).prefetch_related("posters")
    page = Paginator(movies, 12).get_page(request.GET.get("page"))
    query = request.GET.copy()
    query.pop("page", None)
    context = {"page": page, "query": query.urlencode()}

    # When a filter changes, the page asks only for the results.
    if request.headers.get("X-Requested-With") == "fetch":
        return render(request, "_results.html", context)

        # Newest released movies that have a wide image, for the moving banner.
    featured = (Movie.objects.exclude(backdrop_url="").filter(release_date__lte=timezone.localdate())
                .order_by("-release_date").prefetch_related("genres")[:6])

    context.update({
        "featured": featured,
        "params": request.GET,
        "sorts": discovery.SORTS,
        "slots": discovery.TIME_SLOTS,
        "genres": Genre.objects.order_by("name"),
        "languages": Language.objects.order_by("name"),
        "theatres": Theatre.objects.order_by("city", "name"),
        "cities": Theatre.objects.values_list("city", flat=True).distinct().order_by("city"),
    })
    return render(request, "home.html", context)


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