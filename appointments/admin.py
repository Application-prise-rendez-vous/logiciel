from django.contrib import admin
from .models import Appointment, ClientProfile

@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = ("client_name", "phone", "date", "time", "status")
    list_filter = ("status", "date")
    search_fields = ("client_name", "phone")
    readonly_fields = ("token", "created_at")

@admin.register(ClientProfile)
class ClientProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "phone")
    search_fields = ("user__username", "user__email", "phone")
