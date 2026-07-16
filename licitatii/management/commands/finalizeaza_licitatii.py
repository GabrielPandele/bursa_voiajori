"""
Management command: Finalizează automat licitațiile expirate.
Rulează periodic (cron/task scheduler) sau cu: python manage.py finalizeaza_licitatii

Logică:
- Găsește licitațiile ACTIVE cu end_time < now
- Le marchează ca FINALIZATA
- Trimite notificare email câștigătorului
- Notifică participanții prin sistemul intern
"""
from django.core.management.base import BaseCommand
from django.utils import timezone

from licitatii.models import Licitatie
from licitatii.notifications import notifica_castigator
from notifications.services import notifica, notifica_bulk
from notifications.models import Notificare
from accounts.models import User


class Command(BaseCommand):
    help = 'Finalizează licitațiile active al căror end_time a expirat'

    def handle(self, *args, **options):
        now = timezone.now()
        expirate = Licitatie.objects.filter(
            status=Licitatie.Status.ACTIVA,
            end_time__lte=now,
        )

        count = 0
        for licitatie in expirate:
            licitatie.status = Licitatie.Status.FINALIZATA
            licitatie.save(update_fields=['status', 'updated_at'])

            # Notifică câștigătorul prin email
            if licitatie.castigator:
                notifica_castigator(licitatie)
                
                # Notificare in-site câștigător
                notifica(
                    licitatie.castigator,
                    Notificare.Tip.LICITATIE_CASTIGATA,
                    f'Felicitări! Ai câștigat licitația!',
                    mesaj=f'{licitatie.porumbel.serie_inel} - Preț final: {licitatie.pret_curent} RON',
                    url=f'/licitatii/{licitatie.pk}/',
                )
                
                # Notificare vânzător (FĂRĂ identitatea câștigătorului până la aprobare)
                notifica(
                    licitatie.vanzator,
                    Notificare.Tip.LICITATIE_CASTIGATA,
                    f'Licitația ta s-a încheiat cu succes!',
                    mesaj=f'{licitatie.porumbel.serie_inel} - Preț final: {licitatie.pret_curent} RON. Așteaptă aprobarea rezultatelor pentru a vedea câștigătorul.',
                    url=f'/licitatii/{licitatie.pk}/',
                )
            else:
                # Licitație fără oferte
                notifica(
                    licitatie.vanzator,
                    Notificare.Tip.GENERAL,
                    f'Licitația ta s-a încheiat fără oferte',
                    mesaj=f'{licitatie.porumbel.serie_inel} - Nu a primit nicio ofertă.',
                    url=f'/licitatii/{licitatie.pk}/',
                )

            # Notifică toți participanții (ofertanți și watchlist)
            bidder_ids = set(licitatie.oferte.values_list('bidder_id', flat=True))
            watcher_ids = set(licitatie.urmaritori.values_list('user_id', flat=True))
            all_participant_ids = bidder_ids | watcher_ids
            
            # Exclude câștigătorul și vânzătorul (deja notificați separat)
            exclude_ids = {licitatie.vanzator.id}
            if licitatie.castigator:
                exclude_ids.add(licitatie.castigator.id)
            
            participant_ids = all_participant_ids - exclude_ids
            
            if participant_ids:
                participants = User.objects.filter(id__in=participant_ids)
                notifica_bulk(
                    participants,
                    Notificare.Tip.GENERAL,
                    f'Licitația s-a încheiat: {licitatie.porumbel.serie_inel}',
                    mesaj=f'Preț final: {licitatie.pret_curent} RON',
                    url=f'/licitatii/{licitatie.pk}/',
                )

            # Broadcast WebSocket pentru actualizare live
            from channels.layers import get_channel_layer
            from asgiref.sync import async_to_sync
            channel_layer = get_channel_layer()
            if channel_layer:
                async_to_sync(channel_layer.group_send)(
                    f'licitatie_{licitatie.pk}',
                    {
                        'type': 'licitatie_finalizata',
                        'pret_final': str(licitatie.pret_curent),
                        'castigator': licitatie.castigator.username if licitatie.castigator else None,
                    }
                )

            count += 1

        if count:
            self.stdout.write(self.style.SUCCESS(
                f'{count} licitații finalizate cu succes.'
            ))
        else:
            self.stdout.write('Nu sunt licitații expirate.')
