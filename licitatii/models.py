from django.db import models
from django.conf import settings
from django.utils import timezone


class Licitatie(models.Model):
    """Licitație pentru un porumbel, cu timp fix și anti-sniping."""

    class Status(models.TextChoices):
        PENDING = 'pending', 'Așteaptă aprobare'
        DRAFT = 'draft', 'Ciornă'
        ACTIVA = 'activa', 'Activă'
        FINALIZATA = 'finalizata', 'Finalizată'
        ANULATA = 'anulata', 'Anulată'

    porumbel = models.OneToOneField(
        'porumbei.Porumbel',
        on_delete=models.CASCADE,
        related_name='licitatie',
        verbose_name='Porumbel',
    )
    vanzator = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='licitatii_create',
        verbose_name='Vânzător',
    )

    pret_start = models.DecimalField(
        max_digits=10, decimal_places=2, verbose_name='Preț de start (RON)'
    )
    pret_curent = models.DecimalField(
        max_digits=10, decimal_places=2, verbose_name='Preț curent (RON)'
    )

    start_time = models.DateTimeField(verbose_name='Data și ora deschiderii')
    end_time = models.DateTimeField(verbose_name='Data și ora închiderii')
    original_end_time = models.DateTimeField(
        verbose_name='Ora originală de închidere',
        help_text='Se salvează separat pentru a urmări extensiile anti-sniping.',
    )

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PENDING,
        verbose_name='Status',
    )

    castigator = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='licitatii_castigate',
        verbose_name='Câștigător',
    )
    # Comision: v\u00e2nz\u0103torul vede ofertele dar NU cine a licitat,
    # p\u00e2n\u0103 c\u00e2nd admin-ul aprob\u0103 rezultatele (dup\u0103 plata comisionului)
    rezultate_aprobate = models.BooleanField(
        default=False,
        verbose_name='Rezultate aprobate',
        help_text='Dac\u0103 v\u00e2nz\u0103torul poate vedea identitatea ofertanților.',
    )
    # Anti-sniping config
    ANTI_SNIPING_MINUTES = 5

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Licitație'
        verbose_name_plural = 'Licitații'
        ordering = ['-end_time']

    def __str__(self):
        return f'Licitație #{self.pk} – {self.porumbel.serie_inel}'

    @property
    def is_active(self):
        now = timezone.now()
        return (
            self.status == self.Status.ACTIVA
            and self.start_time <= now < self.end_time
        )

    @property
    def timp_ramas(self):
        if self.is_active:
            return self.end_time - timezone.now()
        return None

    def get_pas_minim(self):
        """Returnează pasul minim de licitare în funcție de prețul curent."""
        pret = self.pret_curent
        if pret < 500:
            return 50
        elif pret < 1000:
            return 100
        else:
            return 200

    def aplica_anti_sniping(self, moment_bid):
        """Prelungește licitația dacă oferta e în ultimele X minute."""
        timp_ramas = (self.end_time - moment_bid).total_seconds()
        if timp_ramas < self.ANTI_SNIPING_MINUTES * 60:
            from datetime import timedelta
            self.end_time = moment_bid + timedelta(minutes=self.ANTI_SNIPING_MINUTES)
            self.save(update_fields=['end_time'])


class Oferta(models.Model):
    """O ofertă (bid) plasată de un utilizator la o licitație."""

    licitatie = models.ForeignKey(
        Licitatie,
        on_delete=models.CASCADE,
        related_name='oferte',
        verbose_name='Licitație',
    )
    bidder = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='oferte_plasate',
        verbose_name='Ofertant',
    )
    suma = models.DecimalField(
        max_digits=10, decimal_places=2, verbose_name='Sumă oferită (RON)'
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Ofertă'
        verbose_name_plural = 'Oferte'
        ordering = ['-suma']

    def __str__(self):
        return f'{self.bidder.username}: {self.suma} RON @ Licitație #{self.licitatie.pk}'


class Watchlist(models.Model):
    """Licitații urmărite de un utilizator (Favoriți)."""

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='watchlist',
    )
    licitatie = models.ForeignKey(
        Licitatie,
        on_delete=models.CASCADE,
        related_name='urmaritori',
    )
    added_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Urmărire'
        verbose_name_plural = 'Urmăriri'
        unique_together = ('user', 'licitatie')

    def __str__(self):
        return f'{self.user.username} urmărește Licitație #{self.licitatie.pk}'
