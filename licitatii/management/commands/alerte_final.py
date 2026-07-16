"""
Management command: Trimite alerte pentru licitațiile care se termină în curând.
Rulează periodic (la fiecare 5 min): python manage.py alerte_final

Logică:
- Găsește licitațiile ACTIVE cu end_time în următoarele 15 minute
- Trimite notificare in-site participanților (bidderi + watchlist)
- Evită duplicate prin verificarea dacă alerta a fost deja trimisă
"""
from datetime import timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

from licitatii.models import Licitatie
from notifications.services import notifica_bulk
from notifications.models import Notificare
from accounts.models import User


class Command(BaseCommand):
    help = 'Trimite alerte pentru licitațiile care se termină în următoarele 15 minute'

    def handle(self, *args, **options):
        now = timezone.now()
        limita = now + timedelta(minutes=15)

        # Licitații active care se termină în 15 min
        aproape_gata = Licitatie.objects.filter(
            status=Licitatie.Status.ACTIVA,
            end_time__gt=now,
            end_time__lte=limita,
        ).select_related('porumbel')

        count = 0
        for lic in aproape_gata:
            # Verifică dacă alerta a fost deja trimisă (evită duplicate)
            deja_alertat = Notificare.objects.filter(
                tip=Notificare.Tip.GENERAL,
                url=f'/licitatii/{lic.pk}/',
                titlu__startswith='⏰',
                created_at__gte=now - timedelta(minutes=20),
            ).exists()

            if deja_alertat:
                continue

            # Colectează userii interesați: bidderi + watchlist
            bidder_ids = set(
                lic.oferte.values_list('bidder_id', flat=True).distinct()
            )
            watcher_ids = set(
                lic.urmaritori.values_list('user_id', flat=True)
            )
            user_ids = bidder_ids | watcher_ids

            if not user_ids:
                continue

            minute_ramase = max(1, int((lic.end_time - now).total_seconds() / 60))

            notifica_bulk(
                User.objects.filter(pk__in=user_ids),
                Notificare.Tip.GENERAL,
                f'⏰ Se termină în {minute_ramase} min: {lic.porumbel.serie_inel}',
                mesaj=f'Preț curent: {lic.pret_curent} RON. Nu rata!',
                url=f'/licitatii/{lic.pk}/',
            )
            count += 1

        if count:
            self.stdout.write(self.style.SUCCESS(
                f'{count} alerte de final trimise.'
            ))
        else:
            self.stdout.write('Nicio alertă de trimis.')
