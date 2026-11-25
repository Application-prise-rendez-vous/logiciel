from django.urls import path
from . import views
urlpatterns = [
    path("inscription/", views.client_register, name="client_register"),
    path("connexion/", views.client_login, name="client_login"),
    path("deconnexion/", views.client_logout, name="client_logout"),
    path("nouveau/", views.book, name="book"),
    path("suivi/<uuid:token>/", views.appointment_detail, name="appointment_detail"),
    path("modifier/<uuid:token>/", views.edit_appointment, name="edit_appointment"),
    path("annuler/<uuid:token>/", views.cancel_appointment, name="cancel_appointment"),
    path("administration/connexion/", views.admin_login, name="admin_login"),
    path("administration/deconnexion/", views.admin_logout, name="admin_logout"),
    path("administration/", views.dashboard, name="dashboard"),
    path("administration/<int:pk>/<str:status>/", views.update_status, name="update_status"),
]
