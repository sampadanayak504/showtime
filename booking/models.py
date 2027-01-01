from django.db import models


class Genre(models.Model):
    name = models.CharField(max_length=40, unique=True)

    def __str__(self):
        return self.name


class Language(models.Model):
    name = models.CharField(max_length=40, unique=True)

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

    def __str__(self):
        return self.title