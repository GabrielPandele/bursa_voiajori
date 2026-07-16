from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from django.db import transaction
from django.db.models import Q
from django.core.paginator import Paginator
from .models import Licitatie, Oferta, Watchlist
from .forms import LicitatieForm
from .notifications import notifica_outbid
from notifications.services import notifica, notifica_bulk
from notifications.models import Notificare
from accounts.models import User


def lista_licitatii(request):
    now = timezone.now()
    qs = Licitatie.objects.select_related(
        'porumbel', 'vanzator'
    ).prefetch_related('porumbel__imagini')

    # Filtru status: active (default), finalizate, toate
    status_filter = request.GET.get('status', 'activa')
    if status_filter == 'finalizata':
        qs = qs.filter(status=Licitatie.Status.FINALIZATA)
    elif status_filter == 'toate':
        qs = qs.exclude(status__in=[Licitatie.Status.DRAFT, Licitatie.Status.PENDING])
    else:
        qs = qs.filter(status=Licitatie.Status.ACTIVA)

    # Căutare text
    q = request.GET.get('q', '').strip()
    if q:
        qs = qs.filter(
            Q(porumbel__serie_inel__icontains=q)
            | Q(porumbel__nume__icontains=q)
            | Q(porumbel__culoare__icontains=q)
            | Q(vanzator__username__icontains=q)
        )

    # Sortare
    sort = request.GET.get('sort', '-end_time')
    allowed_sorts = {
        'pret': 'pret_curent',
        '-pret': '-pret_curent',
        'end': 'end_time',
        '-end': '-end_time',
        'nou': '-created_at',
    }
    qs = qs.order_by(allowed_sorts.get(sort, '-end_time'))

    # Paginare
    paginator = Paginator(qs, 12)
    page = request.GET.get('page')
    licitatii = paginator.get_page(page)

    return render(request, 'licitatii/lista.html', {
        'licitatii': licitatii,
        'status_filter': status_filter,
        'q': q,
        'sort': sort,
    })


def detalii_licitatie(request, pk):
    licitatie = get_object_or_404(
        Licitatie.objects.select_related('porumbel', 'vanzator', 'castigator')
        .prefetch_related('porumbel__imagini', 'oferte__bidder'),
        pk=pk,
    )
    oferte = licitatie.oferte.all()[:20]
    pas_minim = licitatie.get_pas_minim()
    suma_minima = licitatie.pret_curent + pas_minim

    is_watching = False
    if request.user.is_authenticated:
        is_watching = Watchlist.objects.filter(
            user=request.user, licitatie=licitatie
        ).exists()

    return render(request, 'licitatii/detalii.html', {
        'licitatie': licitatie,
        'oferte': oferte,
        'pas_minim': pas_minim,
        'suma_minima': suma_minima,
        'is_watching': is_watching,
    })


@login_required
def plaseaza_oferta(request, pk):
    if request.method != 'POST':
        return redirect('licitatii:detalii', pk=pk)

    if not request.user.can_bid:
        messages.error(request, 'Contul tău nu este aprobat pentru a licita.')
        return redirect('licitatii:detalii', pk=pk)

    with transaction.atomic():
        licitatie = Licitatie.objects.select_for_update().get(pk=pk)

        # Verificări
        if not licitatie.is_active:
            messages.error(request, 'Licitația nu mai este activă.')
            return redirect('licitatii:detalii', pk=pk)

        if request.user == licitatie.vanzator:
            messages.error(request, 'Nu poți licita la proprii porumbei.')
            return redirect('licitatii:detalii', pk=pk)

        try:
            suma = int(request.POST.get('suma', 0))
        except (ValueError, TypeError):
            messages.error(request, 'Sumă invalidă.')
            return redirect('licitatii:detalii', pk=pk)

        pas_minim = licitatie.get_pas_minim()
        suma_minima = licitatie.pret_curent + pas_minim

        if suma < suma_minima:
            messages.error(request, f'Suma minimă este {suma_minima} RON (pas minim: {pas_minim} RON).')
            return redirect('licitatii:detalii', pk=pk)

        # Creează oferta
        now = timezone.now()
        bidder_anterior = licitatie.castigator  # fostul lider
        Oferta.objects.create(
            licitatie=licitatie,
            bidder=request.user,
            suma=suma,
        )

        # Actualizează prețul curent și câștigătorul
        licitatie.pret_curent = suma
        licitatie.castigator = request.user
        licitatie.save(update_fields=['pret_curent', 'castigator', 'updated_at'])

        # Anti-sniping
        licitatie.aplica_anti_sniping(now)

    # ── Broadcast WebSocket: preț + ofertă live ──────────
    licitatie.refresh_from_db()  # ia end_time actualizat (anti-sniping)
    from channels.layers import get_channel_layer
    from asgiref.sync import async_to_sync
    channel_layer = get_channel_layer()
    async_to_sync(channel_layer.group_send)(
        f'licitatie_{licitatie.pk}',
        {
            'type': 'oferta_noua',
            'pret_curent': str(licitatie.pret_curent),
            'suma': str(suma),
            'bidder': f'Ofertant #{Oferta.objects.filter(licitatie=licitatie, bidder=request.user).count()}',
            'numar_oferte': licitatie.oferte.count(),
            'end_time': licitatie.end_time.isoformat(),
        }
    )

    # Notifică fostul lider (în afara tranzacției, async)
    notifica_outbid(licitatie, bidder_anterior, suma, request.user)

    # Notificari in-site
    # 1. Vânzătorul: ofertă nouă
    notifica(
        licitatie.vanzator,
        Notificare.Tip.OFERTA_NOUA,
        f'Ofertă nouă: {suma} RON',
        mesaj=f'{request.user.username} a licitat la {licitatie.porumbel.serie_inel}',
        url=f'/licitatii/{licitatie.pk}/',
    )
    # 2. Bidder-ul anterior: depășit
    if bidder_anterior and bidder_anterior != request.user:
        notifica(
            bidder_anterior,
            Notificare.Tip.OFERTA_DEPASITA,
            f'Ai fost depășit! Nou: {suma} RON',
            mesaj=f'Licitația pentru {licitatie.porumbel.serie_inel}',
            url=f'/licitatii/{licitatie.pk}/',
        )

    messages.success(request, f'Ofertă plasată cu succes: {suma} RON!')
    return redirect('licitatii:detalii', pk=pk)


@login_required
def toggle_watchlist(request, pk):
    if request.method != 'POST':
        return redirect('licitatii:detalii', pk=pk)

    licitatie = get_object_or_404(Licitatie, pk=pk)
    obj, created = Watchlist.objects.get_or_create(
        user=request.user, licitatie=licitatie
    )
    if not created:
        obj.delete()
        messages.info(request, 'Licitație eliminată din lista de urmărire.')
    else:
        messages.success(request, 'Licitație adăugată la urmărire.')

    return redirect('licitatii:detalii', pk=pk)


@login_required
def creeaza_licitatie(request):
    if not request.user.can_sell:
        messages.error(request, 'Nu ai permisiunea de a crea licitații.')
        return redirect('accounts:dashboard')

    if request.method == 'POST':
        form = LicitatieForm(request.POST, user=request.user)
        if form.is_valid():
            licitatie = form.save(commit=False)
            licitatie.vanzator = request.user
            licitatie.pret_curent = licitatie.pret_start
            licitatie.original_end_time = licitatie.end_time
            licitatie.status = Licitatie.Status.PENDING
            licitatie.save()

            # Notificare in-site: licitatie noua (toti userii activi)
            notifica_bulk(
                User.objects.filter(is_active=True),
                Notificare.Tip.LICITATIE_NOUA,
                f'Licitație nouă: {licitatie.porumbel.serie_inel}',
                mesaj=f'Preț pornire: {licitatie.pret_start} RON',
                url=f'/licitatii/{licitatie.pk}/',
                exclude_user=request.user,
            )

            messages.success(
                request,
                'Licitația a fost creată și trimisă spre aprobare. '
                'Vei fi notificat când administratorul o va activa.'
            )
            return redirect('accounts:dashboard')
    else:
        form = LicitatieForm(user=request.user)

    return render(request, 'licitatii/creeaza.html', {'form': form})
