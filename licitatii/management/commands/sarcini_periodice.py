"""
Management command: Rulează toate sarcinile periodice.
Configurare: rulează la fiecare 5 minute cu Task Scheduler (Windows) sau cron (Linux).

Windows Task Scheduler:
  python manage.py sarcini_periodice

Linux cron (la fiecare 5 min):
  */5 * * * * cd /path/to/voiajori && python manage.py sarcini_periodice
"""
from django.core.management.base import BaseCommand
from django.core.management import call_command


class Command(BaseCommand):
    help = 'Rulează toate sarcinile periodice: finalizare licitații + alerte de final'

    def handle(self, *args, **options):
        self.stdout.write('--- Finalizare licitații expirate ---')
        call_command('finalizeaza_licitatii', stdout=self.stdout, stderr=self.stderr)

        self.stdout.write('--- Alerte de final (15 min) ---')
        call_command('alerte_final', stdout=self.stdout, stderr=self.stderr)

        self.stdout.write(self.style.SUCCESS('Sarcini periodice finalizate.'))
