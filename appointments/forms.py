import re
from datetime import date, time
from django import forms
from .models import Appointment

class AppointmentForm(forms.ModelForm):
    class Meta:
        model = Appointment
        fields = ["client_name", "phone", "reason", "date", "time"]
        widgets = {
            "client_name": forms.TextInput(attrs={"placeholder": "Votre nom complet"}),
            "phone": forms.TextInput(attrs={"placeholder": "+243XXXXXXXXX ou 0XXXXXXXXX"}),
            "reason": forms.Textarea(attrs={"rows": 4, "placeholder": "Objet de votre rendez-vous"}),
            "date": forms.DateInput(attrs={"type": "date", "min": date.today().isoformat()}),
            "time": forms.Select(choices=[(f"{h:02d}:00", f"{h:02d}:00") for h in range(8, 16)]),
        }

    def clean_phone(self):
        phone = self.cleaned_data["phone"].replace(" ", "").replace("-", "")
        if not re.fullmatch(r"(?:\+243|0)\d{9}", phone):
            raise forms.ValidationError("Format invalide. Exemple : +243812345678 ou 0812345678.")
        return phone

    def clean_date(self):
        value = self.cleaned_data["date"]
        if value <= date.today():
            raise forms.ValidationError("Choisissez une date future.")
        if value.weekday() > 4:
            raise forms.ValidationError("Les réservations sont ouvertes du lundi au vendredi.")
        return value

    def clean(self):
        cleaned = super().clean()
        day, hour = cleaned.get("date"), cleaned.get("time")
        if day and hour and Appointment.objects.filter(date=day, time=hour,
                status=Appointment.Status.CONFIRMED).exists():
            raise forms.ValidationError("Ce créneau est déjà confirmé. Veuillez en choisir un autre.")
        return cleaned


from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import ClientProfile

class ClientRegistrationForm(UserCreationForm):
    first_name = forms.CharField(label="Prénom", max_length=150)
    last_name = forms.CharField(label="Nom", max_length=150)
    email = forms.EmailField(label="Adresse e-mail")
    phone = forms.CharField(label="Téléphone", max_length=20)

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("username", "first_name", "last_name", "email", "phone")

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("Cette adresse e-mail est déjà utilisée.")
        return email

    def clean_phone(self):
        phone = self.cleaned_data["phone"].replace(" ", "").replace("-", "")
        if not re.fullmatch(r"(?:\+243|0)\d{9}", phone):
            raise forms.ValidationError("Format attendu : +243812345678 ou 0812345678.")
        return phone

    def save(self, commit=True):
        user = super().save(commit=commit)
        if commit:
            ClientProfile.objects.create(user=user, phone=self.cleaned_data["phone"])
        return user
