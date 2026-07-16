from django.db import models
from django.conf import settings
from django.utils import timezone


class Anunt(models.Model):
    """Anunț / postare de la admin afișată în feed-ul comunității."""

    class Categorie(models.TextChoices):
        NOUTATE = 'noutate', '📢 Noutate'
        EVENIMENT = 'eveniment', '📅 Eveniment'
        REGULAMENT = 'regulament', '📋 Regulament'
        REZULTAT = 'rezultat', '🏆 Rezultat'
        GENERAL = 'general', 'ℹ️ General'

    autor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name='anunturi',
    )
    titlu = models.CharField(max_length=300)
    continut = models.TextField(help_text='Conținutul postării (suportă text simplu).')
    categorie = models.CharField(
        max_length=20,
        choices=Categorie.choices,
        default=Categorie.GENERAL,
    )
    imagine = models.ImageField(
        upload_to='anunturi/%Y/%m/',
        blank=True,
        null=True,
        help_text='Imagine opțională pentru anunț.',
    )
    fixat = models.BooleanField(
        default=False,
        verbose_name='Fixat în top',
        help_text='Anunțurile fixate apar mereu primele.',
    )
    activ = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Anunț'
        verbose_name_plural = 'Anunțuri'
        ordering = ['-fixat', '-created_at']

    def __str__(self):
        return self.titlu

    @property
    def icon(self):
        icons = {
            self.Categorie.NOUTATE: '📢',
            self.Categorie.EVENIMENT: '📅',
            self.Categorie.REGULAMENT: '📋',
            self.Categorie.REZULTAT: '🏆',
            self.Categorie.GENERAL: 'ℹ️',
        }
        return icons.get(self.categorie, 'ℹ️')
