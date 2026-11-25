from datetime import date, timedelta, time
from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User
from .models import Appointment

class AppointmentTests(TestCase):
    def setUp(self):
        day = date.today() + timedelta(days=1)
        while day.weekday() > 4:
            day += timedelta(days=1)
        self.day = day

    def payload(self, **extra):
        data = {"client_name": "Test Client", "phone": "+243812345678",
                "reason": "Consultation", "date": self.day.isoformat(), "time": "09:00"}
        data.update(extra)
        return data

    def test_client_can_request_appointment(self):
        response = self.client.post(reverse("book"), self.payload())
        self.assertEqual(response.status_code, 302)
        self.assertEqual(Appointment.objects.count(), 1)
        self.assertEqual(Appointment.objects.first().status, "PENDING")

    def test_confirmed_slot_cannot_be_booked_twice(self):
        Appointment.objects.create(client_name="A", phone="+243812345678", reason="Test",
                                   date=self.day, time=time(9), status="CONFIRMED")
        response = self.client.post(reverse("book"), self.payload())
        self.assertEqual(Appointment.objects.count(), 1)
        self.assertEqual(response.status_code, 200)

    def test_admin_can_confirm(self):
        appointment = Appointment.objects.create(client_name="A", phone="+243812345678",
            reason="Test", date=self.day, time=time(9))
        admin = User.objects.create_user("admin", password="StrongPass123!", is_staff=True)
        self.client.login(username="admin", password="StrongPass123!")
        response = self.client.post(reverse("update_status", args=[appointment.pk, "CONFIRMED"]))
        appointment.refresh_from_db()
        self.assertEqual(appointment.status, "CONFIRMED")
