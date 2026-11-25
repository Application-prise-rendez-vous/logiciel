from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required, user_passes_test
from django.db import IntegrityError
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_POST
from .forms import AppointmentForm, ClientRegistrationForm
from .models import Appointment


def client_register(request):
    if request.user.is_authenticated:
        return redirect("home")
    if request.method == "POST":
        form = ClientRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Votre compte client a été créé avec succès.")
            return redirect("home")
    else:
        form = ClientRegistrationForm()
    return render(request, "appointments/register.html", {"form": form})

def client_login(request):
    if request.user.is_authenticated:
        return redirect("home")
    if request.method == "POST":
        username = request.POST.get("username", "").strip()
        password = request.POST.get("password", "")
        user = authenticate(request, username=username, password=password)
        if user is not None and not user.is_staff:
            login(request, user)
            messages.success(request, "Connexion réussie.")
            return redirect("home")
        messages.error(request, "Identifiants incorrects ou compte client non autorisé.")
    return render(request, "appointments/client_login.html")

def client_logout(request):
    logout(request)
    messages.success(request, "Vous êtes déconnecté.")
    return redirect("home")

def home(request):
    if not request.user.is_authenticated:
        return redirect("client_login")

    return render(request, "appointments/home.html")

def book(request):
    if request.method == "POST":
        form = AppointmentForm(request.POST)
        if form.is_valid():
            appointment = form.save()
            return redirect("appointment_detail", token=appointment.token)
    else:
        form = AppointmentForm()
    return render(request, "appointments/book.html", {"form": form})

def appointment_detail(request, token):
    appointment = get_object_or_404(Appointment, token=token)
    return render(request, "appointments/detail.html", {"appointment": appointment})

def edit_appointment(request, token):
    appointment = get_object_or_404(Appointment, token=token)
    if appointment.status != Appointment.Status.PENDING:
        messages.error(request, "Seules les demandes en attente peuvent être modifiées.")
        return redirect("appointment_detail", token=token)
    if request.method == "POST":
        form = AppointmentForm(request.POST, instance=appointment)
        if form.is_valid():
            form.save()
            messages.success(request, "Votre demande a été modifiée.")
            return redirect("appointment_detail", token=token)
    else:
        form = AppointmentForm(instance=appointment)
    return render(request, "appointments/book.html", {"form": form, "editing": True})

@require_POST
def cancel_appointment(request, token):
    appointment = get_object_or_404(Appointment, token=token)
    if appointment.status in [Appointment.Status.PENDING, Appointment.Status.CONFIRMED]:
        appointment.status = Appointment.Status.CANCELLED
        appointment.save(update_fields=["status"])
        messages.success(request, "Votre rendez-vous a été annulé.")
    return redirect("appointment_detail", token=token)

def admin_login(request):
    if request.method == "POST":
        user = authenticate(request, username=request.POST.get("username"), password=request.POST.get("password"))
        if user is not None and user.is_staff:
            login(request, user)
            return redirect("dashboard")
        messages.error(request, "Identifiants incorrects ou compte non administrateur.")
    return render(request, "appointments/login.html")

def admin_logout(request):
    logout(request)
    return redirect("home")

@login_required(login_url="admin_login")
@user_passes_test(lambda u: u.is_staff, login_url="admin_login")
def dashboard(request):
    all_appointments = Appointment.objects.all()
    appointments = all_appointments
    query = request.GET.get("q", "").strip()
    status = request.GET.get("status", "").strip()
    day = request.GET.get("date", "").strip()
    if query:
        from django.db.models import Q
        appointments = appointments.filter(Q(client_name__icontains=query) | Q(phone__icontains=query))
    if status in dict(Appointment.Status.choices):
        appointments = appointments.filter(status=status)
    if day:
        appointments = appointments.filter(date=day)
    return render(request, "appointments/dashboard.html", {
        "appointments": appointments.distinct(),
        "pending_count": all_appointments.filter(status="PENDING").count(),
        "confirmed_count": all_appointments.filter(status="CONFIRMED").count(),
        "query": query, "selected_status": status, "selected_date": day,
    })

@login_required
@user_passes_test(lambda u: u.is_staff)
@require_POST
def update_status(request, pk, status):
    appointment = get_object_or_404(Appointment, pk=pk)
    if status not in [Appointment.Status.CONFIRMED, Appointment.Status.REJECTED, Appointment.Status.CANCELLED]:
        messages.error(request, "Action non autorisée.")
    elif appointment.status == Appointment.Status.CANCELLED:
        messages.error(request, "Ce rendez-vous est déjà annulé.")
    else:
        appointment.status = status
        try:
            appointment.full_clean()
            appointment.save()
            messages.success(request, "Statut du rendez-vous mis à jour.")
        except (IntegrityError, Exception) as exc:
            messages.error(request, "Impossible de confirmer : ce créneau est peut-être déjà pris.")
    return redirect("dashboard")
