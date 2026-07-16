from django.shortcuts import redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from .models import Notificare


@login_required
def lista_notificari(request):
    """Returnează ultimele notificări ca JSON (pentru dropdown AJAX)."""
    notificari = (
        Notificare.objects
        .filter(destinatar=request.user)
        .values('id', 'tip', 'titlu', 'mesaj', 'url', 'citita', 'created_at')
        [:20]
    )
    necitite = Notificare.objects.filter(
        destinatar=request.user, citita=False
    ).count()

    return JsonResponse({
        'notificari': list(notificari),
        'necitite': necitite,
    })


@login_required
@require_POST
def marcheaza_citita(request, pk):
    """Marchează o notificare ca citită."""
    notif = get_object_or_404(Notificare, pk=pk, destinatar=request.user)
    notif.citita = True
    notif.save(update_fields=['citita'])
    return JsonResponse({'ok': True})


@login_required
@require_POST
def marcheaza_toate_citite(request):
    """Marchează toate notificările ca citite."""
    Notificare.objects.filter(
        destinatar=request.user, citita=False
    ).update(citita=True)
    return JsonResponse({'ok': True})
