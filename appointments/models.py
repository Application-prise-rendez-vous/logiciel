import uuid
from django.db import models
from django.core.exceptions import ValidationError

class Appointment(models.Model):
    class Status(models.TextChoices):
        PENDING = "PENDING", "En attente"
        CONFIRMED = "CONFIRMED", "Confirmé"
        REJECTED = "REJECTED", "Refusé"
        CANCELLED = "CANCELLED", "Annulé"

    token = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    client_name = models.CharField("Nom complet", max_length=120)
    phone = models.CharField("Téléphone", max_length=20)
    reason = models.TextField("Motif du rendez-vous")
    date = models.DateField("Date")
    time = models.TimeField("Heure")
    status = models.CharField("Statut", max_length=12, choices=Status.choices, default=Status.PENDING)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["date", "time"]
        constraints = [
            models.UniqueConstraint(fields=["date", "time"], condition=models.Q(status="CONFIRMED"),
                                    name="unique_confirmed_slot")
        ]

    def clean(self):
        from datetime import date as date_type, time as time_type
        if self.date and self.date <= date_type.today():
            raise ValidationError({"date": "La date doit être postérieure à aujourd’hui."})
        if self.date and self.date.weekday() > 4:
            raise ValidationError({"date": "Les rendez-vous sont disponibles du lundi au vendredi."})
        if self.time and (self.time.minute != 0 or self.time.second != 0 or
                          self.time < time_type(8, 0) or self.time >= time_type(16, 0)):
            raise ValidationError({"time": "Choisissez un créneau entre 08 h et 15 h."})
        if self.status == self.Status.CONFIRMED:
            conflict = Appointment.objects.filter(date=self.date, time=self.time,
                status=self.Status.CONFIRMED).exclude(pk=self.pk)
            if conflict.exists():
                raise ValidationError("Ce créneau est déjà réservé.")

    def __str__(self):
        return f"{self.client_name} — {self.date} {self.time:%H:%M}"


class ClientProfile(models.Model):
    """Informations complémentaires du compte client."""
    from django.conf import settings
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="client_profile")
    phone = models.CharField("Téléphone", max_length=20)

    def __str__(self):
        return f"Profil de {self.user.username}"
