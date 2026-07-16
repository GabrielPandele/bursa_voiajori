from django.db import models
from django.conf import settings


class Notificare(models.Model):
    """Notificare in-site pentru utilizatori."""

    class Tip(models.TextChoices):
        LICITATIE_NOUA = 'licitatie_noua', 'Licitație nouă'
        LICITATIE_APROBATA = 'licitatie_aprobata', 'Licitație aprobată'
        LICITATIE_ANULATA = 'licitatie_anulata', 'Licitație anulată'
        LICITATIE_CASTIGATA = 'licitatie_castigata', 'Licitație câștigată'
        OFERTA_NOUA = 'oferta_noua', 'Ofertă nouă pe licitația ta'
        OFERTA_DEPASITA = 'oferta_depasita', 'Oferta ta a fost depășită'
        GENERAL = 'general', 'General'

    destinatar = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='notificari',
    )
    tip = models.CharField(max_length=30, choices=Tip.choices, default=Tip.GENERAL)
    titlu = models.CharField(max_length=200)
    mesaj = models.TextField(blank=True)
    url = models.CharField(max_length=500, blank=True,
                           help_text='Link relativ (ex: /licitatii/5/)')
    citita = models.BooleanField(default=False, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        verbose_name = 'Notificare'
        verbose_name_plural = 'Notificări'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['destinatar', 'citita', '-created_at']),
        ]

    def __str__(self):
        return f'{self.get_tip_display()} → {self.destinatar.username}'

    @property
    def icon(self):
        icons = {
            self.Tip.LICITATIE_NOUA: '🔔',
            self.Tip.LICITATIE_APROBATA: '✅',
            self.Tip.LICITATIE_ANULATA: '❌',
            self.Tip.LICITATIE_CASTIGATA: '🏆',
            self.Tip.OFERTA_NOUA: '💰',
            self.Tip.OFERTA_DEPASITA: '⚡',
            self.Tip.GENERAL: 'ℹ️',
        }
        return icons.get(self.tip, 'ℹ️')
