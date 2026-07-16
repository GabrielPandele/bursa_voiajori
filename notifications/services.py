"""
Serviciu centralizat de notificări in-site.

Folosire:
    from notifications.services import notifica, notifica_bulk

    notifica(user, 'licitatie_noua', 'Licitație nouă!', mesaj='...', url='/licitatii/5/')
    notifica_bulk(User.objects.filter(is_active=True), 'licitatie_aprobata', ...)
"""
from django.db.models import QuerySet
from .models import Notificare


def _push_ws(notif):
    """Trimite notificarea și pe WebSocket (instant push)."""
    try:
        from channels.layers import get_channel_layer
        from asgiref.sync import async_to_sync
        channel_layer = get_channel_layer()
        necitite = Notificare.objects.filter(
            destinatar=notif.destinatar, citita=False
        ).count()
        async_to_sync(channel_layer.group_send)(
            f'notificari_user_{notif.destinatar_id}',
            {
                'type': 'notificare_noua',
                'id': notif.id,
                'notif_tip': notif.tip,
                'titlu': notif.titlu,
                'mesaj': notif.mesaj,
                'url': notif.url,
                'icon': notif.icon,
                'created_at': notif.created_at.isoformat(),
                'necitite': necitite,
            }
        )
    except Exception:
        pass  # WS e bonus, nu blocăm dacă Redis e jos


def notifica(destinatar, tip, titlu, mesaj='', url=''):
    """Creează o notificare pentru un singur utilizator."""
    notif = Notificare.objects.create(
        destinatar=destinatar,
        tip=tip,
        titlu=titlu,
        mesaj=mesaj,
        url=url,
    )
    _push_ws(notif)
    return notif


def notifica_bulk(utilizatori, tip, titlu, mesaj='', url='', exclude_user=None):
    """Creează notificări pentru mai mulți utilizatori (bulk_create)."""
    if isinstance(utilizatori, QuerySet):
        if exclude_user:
            utilizatori = utilizatori.exclude(pk=exclude_user.pk)
        user_list = list(utilizatori)
    else:
        user_list = [u for u in utilizatori if u != exclude_user]

    notificari = [
        Notificare(
            destinatar=user,
            tip=tip,
            titlu=titlu,
            mesaj=mesaj,
            url=url,
        )
        for user in user_list
    ]
    if notificari:
        created = Notificare.objects.bulk_create(notificari)
        for notif in created:
            _push_ws(notif)
    return len(notificari)
