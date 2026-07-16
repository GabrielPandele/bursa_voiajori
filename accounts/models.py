from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    """Model custom de utilizator cu roluri pentru Bursa Voiajorilor."""

    class Role(models.TextChoices):
        CUMPARATOR = 'cumparator', 'Cumpărător'
        VANZATOR = 'vanzator', 'Vânzător'
        ADMIN = 'admin', 'Administrator'

    class ApprovalStatus(models.TextChoices):
        PENDING = 'pending', 'În așteptare'
        APPROVED = 'approved', 'Aprobat'
        SUSPENDED = 'suspended', 'Suspendat'

    role = models.CharField(
        max_length=20,
        choices=Role.choices,
        default=Role.CUMPARATOR,
        verbose_name='Rol',
    )
    approval_status = models.CharField(
        max_length=20,
        choices=ApprovalStatus.choices,
        default=ApprovalStatus.PENDING,
        verbose_name='Status aprobare',
    )

    # Date de profil suplimentare
    telefon = models.CharField(max_length=20, blank=True, verbose_name='Telefon')
    adresa = models.TextField(blank=True, verbose_name='Adresă')
    oras = models.CharField(max_length=100, blank=True, verbose_name='Oraș')
    judet = models.CharField(max_length=100, blank=True, verbose_name='Județ')

    # Specific vânzător/columbofil
    nume_crescatorie = models.CharField(
        max_length=200, blank=True, verbose_name='Nume crescătorie'
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Utilizator'
        verbose_name_plural = 'Utilizatori'

    def __str__(self):
        return f'{self.username} ({self.get_role_display()})'

    @property
    def is_approved(self):
        return self.approval_status == self.ApprovalStatus.APPROVED

    @property
    def is_cumparator(self):
        return self.role == self.Role.CUMPARATOR

    @property
    def is_vanzator(self):
        return self.role == self.Role.VANZATOR

    @property
    def can_bid(self):
        """Poate licita doar dacă e aprobat (cumpărător sau vânzător)."""
        return self.is_approved and self.role in (
            self.Role.CUMPARATOR, self.Role.VANZATOR
        )

    @property
    def can_sell(self):
        """Poate adăuga porumbei și crea licitații doar dacă e vânzător aprobat."""
        return self.is_approved and self.is_vanzator
