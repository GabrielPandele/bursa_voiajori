from itertools import chain
from operator import attrgetter

from django.shortcuts import render
from django.core.paginator import Paginator
from django.utils import timezone
from django.db.models import Count, Q

from .models import Anunt
from licitatii.models import Licitatie
from accounts.models import User


def feed_view(request):
    """
    Feed comunitar stil Facebook:
    - Anunțuri fixate (sticky) în top
    - Mix cronologic: anunțuri admin + activitate licitații
    """
    now = timezone.now()

    # Anunțuri fixate — mereu în top
    anunturi_fixate = list(
        Anunt.objects.filter(activ=True, fixat=True)
        .select_related('autor')[:5]
    )

    # Anunțuri normale (ne-fixate)
    anunturi = list(
        Anunt.objects.filter(activ=True, fixat=False)
        .select_related('autor')[:30]
    )
    for a in anunturi:
        a.feed_type = 'anunt'
        a.feed_date = a.created_at

    # Licitații recent activate
    licitatii_noi = list(
        Licitatie.objects.filter(
            status=Licitatie.Status.ACTIVA,
        ).select_related('porumbel', 'vanzator')
        .prefetch_related('porumbel__imagini')
        .order_by('-start_time')[:15]
    )
    for l in licitatii_noi:
        l.feed_type = 'licitatie_noua'
        l.feed_date = l.start_time

    # Licitații finalizate recent (cu câștigător)
    licitatii_finalizate = list(
        Licitatie.objects.filter(
            status=Licitatie.Status.FINALIZATA,
            castigator__isnull=False,
        ).select_related('porumbel', 'vanzator', 'castigator')
        .prefetch_related('porumbel__imagini')
        .order_by('-end_time')[:15]
    )
    for l in licitatii_finalizate:
        l.feed_type = 'licitatie_finalizata'
        l.feed_date = l.end_time

    # Combinăm și sortăm cronologic
    feed_items = sorted(
        chain(anunturi, licitatii_noi, licitatii_finalizate),
        key=attrgetter('feed_date'),
        reverse=True,
    )

    # Paginare
    paginator = Paginator(feed_items, 15)
    page_number = request.GET.get('pagina', 1)
    page = paginator.get_page(page_number)

    # Stats pentru sidebar
    stats = {
        'licitatii_active': Licitatie.objects.filter(status=Licitatie.Status.ACTIVA).count(),
        'finalizate_luna': Licitatie.objects.filter(
            status=Licitatie.Status.FINALIZATA,
            end_time__month=now.month,
            end_time__year=now.year,
        ).count(),
    }

    return render(request, 'comunitate/feed.html', {
        'anunturi_fixate': anunturi_fixate,
        'page': page,
        'stats': stats,
    })


def utilizatori_view(request):
    """
    Pagina cu toți utilizatorii platformei - vânzători și cumpărători.
    Afișează statistici de bază pentru fiecare.
    """
    # Filtrare după tipul utilizatorilor
    tip_filter = request.GET.get('tip', 'toti')  # toti, vanzatori, cumparatori
    search_query = request.GET.get('q', '').strip()
    
    # Query de bază - utilizatori activi, publici
    users = User.objects.filter(
        is_active=True,
        is_staff=False,  # Exclude adminii
    ).annotate(
        # Statistici pentru vânzători
        licitatii_create=Count('licitatii_create', distinct=True),
        licitatii_castigate=Count('licitatii_castigate', distinct=True),
        porumbei_adaugati=Count('porumbei', distinct=True),
        # Statistici pentru participare
        oferte_plasate=Count('oferte', distinct=True),
    ).select_related().order_by('username')
    
    # Aplicare filtre
    if tip_filter == 'vanzatori':
        users = users.filter(
            role=User.Role.VANZATOR,
            approval_status=User.ApprovalStatus.APPROVED,
        )
    elif tip_filter == 'cumparatori':
        users = users.filter(
            role__in=[User.Role.CUMPARATOR, User.Role.VANZATOR],
            approval_status=User.ApprovalStatus.APPROVED,
        )
    
    # Căutare
    if search_query:
        users = users.filter(
            Q(username__icontains=search_query) |
            Q(first_name__icontains=search_query) |
            Q(last_name__icontains=search_query) |
            Q(nume_crescatorie__icontains=search_query)
        )
    
    # Paginare
    paginator = Paginator(users, 24)  # 6x4 grid
    page_number = request.GET.get('pagina', 1)
    page = paginator.get_page(page_number)
    
    # Statistici generale
    stats = {
        'total_utilizatori': User.objects.filter(is_active=True, is_staff=False).count(),
        'vanzatori_activi': User.objects.filter(
            is_active=True,
            is_staff=False,
            role=User.Role.VANZATOR,
            approval_status=User.ApprovalStatus.APPROVED,
        ).count(),
        'cumparatori_activi': User.objects.filter(
            is_active=True,
            is_staff=False,
            role__in=[User.Role.CUMPARATOR, User.Role.VANZATOR],
            approval_status=User.ApprovalStatus.APPROVED,
        ).count(),
    }
    
    return render(request, 'comunitate/utilizatori.html', {
        'page': page,
        'stats': stats,
        'tip_filter': tip_filter,
        'search_query': search_query,
    })
