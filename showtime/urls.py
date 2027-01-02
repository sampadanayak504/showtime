from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

from booking import views

urlpatterns = [
    path("admin/", admin.site.urls),
    path("accounts/", include("django.contrib.auth.urls")),
    path("signup/", views.signup, name="signup"),
    path("", views.home, name="home"),
    path("movie/<int:pk>/", views.movie_detail, name="movie"),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)