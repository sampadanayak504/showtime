import re
from datetime import timedelta

from django.core.exceptions import ValidationError
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models

YOUTUBE = re.compile(
    r"^https://(?:www\.)?(?:youtube\.com/(?:watch\?v=|embed/)|youtu\.be/)([A-Za-z0-9_-]{11})(?:[?&].*)?$")


def validate_youtube(url):
    if not YOUTUBE.match(url):
        raise ValidationError("Enter a https YouTube video link.")


class Genre(models.Model):
    name = models.CharField(max_length=40, unique=True)

    def __str__(self):
        return self.name


class Language(models.Model):
    name = models.CharField(max_length=40, unique=True)

    def __str__(self):
        return self.name


class CastMember(models.Model):
    name = models.CharField(max_length=100)

    def __str__(self):
        return self.name


class Movie(models.Model):
    CERTIFICATES = [(c, c) for c in ("U", "UA 7+", "UA 13+", "UA 16+", "A")]

    title = models.CharField(max_length=120, db_index=True)
    genres = models.ManyToManyField(Genre, related_name="movies")
    languages = models.ManyToManyField(Language, related_name="movies")
    certificate = models.CharField(max_length=6, choices=CERTIFICATES, default="U")
    duration = models.PositiveIntegerField(help_text="Minutes")
    release_date = models.DateField(db_index=True)
    description = models.TextField(blank=True)
    trailer_url = models.URLField(blank=True, validators=[validate_youtube])
    backdrop_url = models.URLField(blank=True)

    def __str__(self):
        return self.title

    @property
    def youtube_id(self):
        match = YOUTUBE.match(self.trailer_url)
        return match.group(1) if match else ""


class Poster(models.Model):
    movie = models.ForeignKey(Movie, on_delete=models.CASCADE, related_name="posters")
    image = models.ImageField(upload_to="posters/", blank=True)
    image_url = models.URLField(blank=True, help_text="Or paste an image link (survives redeploys).")

    def clean(self):
        if not (self.image or self.image_url):
            raise ValidationError("Upload an image or paste a link.")

    @property
    def src(self):
        return self.image.url if self.image else self.image_url


class CastRole(models.Model):
    movie = models.ForeignKey(Movie, on_delete=models.CASCADE, related_name="cast")
    member = models.ForeignKey(CastMember, on_delete=models.CASCADE)
    character = models.CharField(max_length=100, blank=True)


class Theatre(models.Model):
    name = models.CharField(max_length=120)
    city = models.CharField(max_length=60, db_index=True)

    def __str__(self):
        return f"{self.name}, {self.city}"


class Screen(models.Model):
    theatre = models.ForeignKey(Theatre, on_delete=models.CASCADE, related_name="screens")
    name = models.CharField(max_length=40)
    rows = models.PositiveIntegerField(default=8, validators=[MinValueValidator(1), MaxValueValidator(26)])
    seats_per_row = models.PositiveIntegerField(default=10, validators=[MinValueValidator(1), MaxValueValidator(30)])

    def __str__(self):
        return f"{self.theatre} - {self.name}"


class Show(models.Model):
    movie = models.ForeignKey(Movie, on_delete=models.CASCADE, related_name="shows")
    screen = models.ForeignKey(Screen, on_delete=models.PROTECT, related_name="shows")
    language = models.ForeignKey(Language, on_delete=models.PROTECT)
    start = models.DateTimeField(db_index=True)
    price = models.PositiveIntegerField(help_text="Rupees per seat")

    class Meta:
        ordering = ["start"]
        indexes = [models.Index(fields=["movie", "start"])]

    def __str__(self):
        return f"{self.movie} / {self.screen} / {self.start:%d %b %Y}"

    def clean(self):
        if not (self.movie_id and self.screen_id and self.start):
            return
        end = self.start + timedelta(minutes=self.movie.duration)
        nearby = Show.objects.filter(
            screen=self.screen, start__lt=end, start__gt=self.start - timedelta(hours=6)
        ).exclude(pk=self.pk).select_related("movie")
        if any(s.start + timedelta(minutes=s.movie.duration) > self.start for s in nearby):
            raise ValidationError("This screen already has a show at that time.")