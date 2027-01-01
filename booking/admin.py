from django.contrib import admin

from .models import Genre, Language, Movie


@admin.register(Movie)
class MovieAdmin(admin.ModelAdmin):
    list_display = ["title", "certificate", "release_date"]
    list_filter = ["genres", "languages", "certificate"]
    search_fields = ["title"]
    filter_horizontal = ["genres", "languages"]


admin.site.register([Genre, Language])