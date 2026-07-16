from .models import Notificare


def notificari_necitite(request):
    """Adaugă numărul de notificări necitite în fiecare template."""
    if request.user.is_authenticated:
        count = Notificare.objects.filter(
            destinatar=request.user, citita=False
        ).count()
        return {'notificari_necitite': count}
    return {'notificari_necitite': 0}
