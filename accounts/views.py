from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .forms import RegisterForm, ProfileForm
from .models import User


def register_view(request):
    if request.user.is_authenticated:
        return redirect('accounts:dashboard')

    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            messages.success(
                request,
                'Cont creat cu succes! Contul tău este în curs de verificare de către administrator.',
            )
            login(request, user)
            return redirect('accounts:dashboard')
    else:
        form = RegisterForm()

    return render(request, 'accounts/register.html', {'form': form})


def logout_view(request):
    if request.method == 'POST':
        logout(request)
        messages.info(request, 'Te-ai deconectat cu succes.')
    return redirect('home')


@login_required
def dashboard_view(request):
    user = request.user
    context = {
        'oferte_active': user.oferte_plasate.select_related('licitatie').order_by('-created_at')[:10],
        'licitatii_castigate': user.licitatii_castigate.filter(
            status='finalizata'
        ).select_related('porumbel', 'vanzator').order_by('-end_time')[:10],
    }

    if user.is_vanzator:
        context['licitatii_proprii'] = user.licitatii_create.select_related('porumbel').order_by('-created_at')[:10]

    if hasattr(user, 'watchlist'):
        context['watchlist'] = user.watchlist.select_related('licitatie').all()[:10]

    return render(request, 'accounts/dashboard.html', context)


@login_required
def profile_view(request):
    if request.method == 'POST':
        form = ProfileForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Profil actualizat cu succes.')
            return redirect('accounts:profile')
    else:
        form = ProfileForm(instance=request.user)

    return render(request, 'accounts/profile.html', {'form': form})


def profil_public_view(request, username):
    """Profil public al unui utilizator — vizibil de oricine."""
    profil_user = get_object_or_404(User, username=username, is_active=True)

    # Porumbeii vânzătorului
    porumbei = []
    if profil_user.is_vanzator:
        porumbei = profil_user.porumbei.prefetch_related('imagini').order_by('-created_at')[:12]

    # Licitații finalizate (publice)
    licitatii_finalizate = profil_user.licitatii_create.filter(
        status='finalizata'
    ).select_related('porumbel').order_by('-end_time')[:10]

    # Licitații active
    licitatii_active = profil_user.licitatii_create.filter(
        status='activa'
    ).select_related('porumbel').prefetch_related('porumbel__imagini').order_by('end_time')[:6]

    # Statistici
    stats = {
        'total_licitatii': profil_user.licitatii_create.count(),
        'licitatii_active': licitatii_active.count(),
        'porumbei': profil_user.porumbei.count() if profil_user.is_vanzator else 0,
    }

    return render(request, 'accounts/profil_public.html', {
        'profil_user': profil_user,
        'porumbei': porumbei,
        'licitatii_finalizate': licitatii_finalizate,
        'licitatii_active': licitatii_active,
        'stats': stats,
    })
