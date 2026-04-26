from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth.models import User
from .forms import RegisterForm, ProfileForm


def login_view(request):
    """
    Pagina di login.
    """
    if request.user.is_authenticated:
        return redirect('places:place_list')

    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            return redirect('places:place_list')
        else:
            messages.error(request, "Username o password errati.")

    return render(request, 'users/login.html')


def logout_view(request):
    """
    Logout e redirect al login.
    """
    logout(request)
    return redirect('users:login')


def register_view(request):
    """
    Registrazione nuovo utente.
    """
    if request.user.is_authenticated:
        return redirect('places:place_list')

    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f"Benvenuto nella scena, {user.username}.")
            return redirect('places:place_list')
    else:
        form = RegisterForm()

    return render(request, 'users/register.html', {'form': form})


@login_required
def profile_view(request):
    """
    Pagina profilo utente — mostra e modifica bio e link.
    """
    if request.method == 'POST':
        form = ProfileForm(request.POST, instance=request.user.profile)
        if form.is_valid():
            form.save()
            messages.success(request, "Profilo aggiornato.")
            return redirect('users:profile')
    else:
        form = ProfileForm(instance=request.user.profile)

    return render(request, 'users/profile.html', {'form': form})
# Create your views here.
