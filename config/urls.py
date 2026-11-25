from django.contrib import admin
from django.urls import path, include
from appointments import views

urlpatterns = [
    path("django-admin/", admin.site.urls),
    path("", views.home, name="home"),
    path("rendez-vous/", include("appointments.urls")),
]
