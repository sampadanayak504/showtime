from django.contrib import admin

from .models import (CastMember, CastRole, Genre, Language, Movie, Poster,
                     Screen, Show, Theatre)


class PosterInline(admin.TabularInline):
    model = Poster
    extra = 1


class CastInline(admin.TabularInline):
    model = CastRole
    extra = 1
    autocomplete_fields = ["member"]


@admin.register(Movie)
class MovieAdmin(admin.ModelAdmin):
    list_display = ["title", "certificate", "release_date"]
    list_filter = ["genres", "languages", "certificate"]
    search_fields = ["title"]
    filter_horizontal = ["genres", "languages"]
    inlines = [PosterInline, CastInline]


@admin.register(CastMember)
class CastMemberAdmin(admin.ModelAdmin):
    search_fields = ["name"]


class ScreenInline(admin.TabularInline):
    model = Screen
    extra = 1


@admin.register(Theatre)
class TheatreAdmin(admin.ModelAdmin):
    list_display = ["name", "city"]
    inlines = [ScreenInline]


@admin.register(Show)
class ShowAdmin(admin.ModelAdmin):
    list_display = ["movie", "screen", "language", "start", "price"]
    list_filter = ["screen__theatre", "start"]
    autocomplete_fields = ["movie"]


admin.site.register([Genre, Language])