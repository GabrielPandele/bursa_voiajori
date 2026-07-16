import os
from django.db import models
from django.conf import settings
from django.core.files.base import ContentFile


class Porumbel(models.Model):
    """Fișă tehnică completă pentru un porumbel."""

    class Sex(models.TextChoices):
        MASCUL = 'mascul', 'Mascul'
        FEMELA = 'femela', 'Femelă'

    proprietar = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='porumbei',
        verbose_name='Proprietar',
    )

    # Identificare
    serie_inel = models.CharField(max_length=50, unique=True, verbose_name='Serie inel')
    nume = models.CharField(max_length=100, blank=True, verbose_name='Nume/Poreclă')
    an_nastere = models.PositiveIntegerField(verbose_name='An naștere')
    sex = models.CharField(max_length=10, choices=Sex.choices, verbose_name='Sex')
    culoare = models.CharField(max_length=100, verbose_name='Culoare')

    # Genealogie
    linie_genealogica = models.CharField(
        max_length=200, blank=True, verbose_name='Linie genealogică'
    )
    crescator = models.CharField(max_length=200, blank=True, verbose_name='Crescător')
    tata_serie = models.CharField(
        max_length=50, blank=True, verbose_name='Serie inel tată'
    )
    mama_serie = models.CharField(
        max_length=50, blank=True, verbose_name='Serie inel mamă'
    )

    # Performanțe
    descriere_performante = models.TextField(
        blank=True, verbose_name='Descriere performanțe'
    )

    # Sănătate
    vaccinat_paramixoviroza = models.BooleanField(
        default=False, verbose_name='Vaccinat paramixoviroză'
    )
    detalii_sanatate = models.TextField(blank=True, verbose_name='Detalii sănătate')

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Porumbel'
        verbose_name_plural = 'Porumbei'
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.serie_inel} – {self.nume or self.culoare} ({self.an_nastere})'

    @property
    def get_licitatie_activa(self):
        try:
            licitatie = self.licitatie
            if licitatie.status == 'activa':
                return licitatie
        except Exception:
            return None
        return None


class ImaginePorumbel(models.Model):
    """Galerie media pentru un porumbel."""

    porumbel = models.ForeignKey(
        Porumbel,
        on_delete=models.CASCADE,
        related_name='imagini',
        verbose_name='Porumbel',
    )
    imagine = models.ImageField(upload_to='porumbei/imagini/%Y/%m/')
    este_principala = models.BooleanField(
        default=False, verbose_name='Imagine principală'
    )
    uploaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Imagine porumbel'
        verbose_name_plural = 'Imagini porumbei'
        ordering = ['-este_principala', '-uploaded_at']

    def save(self, *args, **kwargs):
        if self.imagine and hasattr(self.imagine, 'read'):
            from porumbei.image_utils import proceseaza_imagine
            buffer = proceseaza_imagine(self.imagine)
            original_name = os.path.splitext(self.imagine.name)[0]
            self.imagine = ContentFile(
                buffer.read(),
                name=f'{original_name}.webp',
            )
        super().save(*args, **kwargs)

    def __str__(self):
        return f'Imagine pentru {self.porumbel.serie_inel}'


class VideoPorumbel(models.Model):
    """Video-uri asociate unui porumbel."""

    porumbel = models.ForeignKey(
        Porumbel,
        on_delete=models.CASCADE,
        related_name='videouri',
        verbose_name='Porumbel',
    )
    url_video = models.URLField(verbose_name='URL video (YouTube/etc.)')
    descriere = models.CharField(max_length=200, blank=True)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Video porumbel'
        verbose_name_plural = 'Video-uri porumbei'

    def __str__(self):
        return f'Video pentru {self.porumbel.serie_inel}'


class DocumentPorumbel(models.Model):
    """Documente oficiale asociate unui porumbel."""

    class TipDocument(models.TextChoices):
        INEL = 'inel', 'Tichet de identificare (Inel matricol)'
        PEDIGREE = 'pedigree', 'Pedigree (Certificat de origine/genealogie)'
        REZULTATE = 'rezultate', 'Certificat de atestare a rezultatelor (FNCPR/UCPR)'
        EVIDENTA = 'evidenta', 'Fișă de evidență / Fișă de calcul punctaj'
        TRANSPORT = 'transport', 'Document de transport (tabel îmbarcare / plan concurs)'
        SANITAR = 'sanitar', 'Certificat sanitar-veterinar / Carnet de sănătate'
        ALTUL = 'altul', 'Alt document'

    porumbel = models.ForeignKey(
        Porumbel,
        on_delete=models.CASCADE,
        related_name='documente',
        verbose_name='Porumbel',
    )
    tip = models.CharField(
        max_length=20,
        choices=TipDocument.choices,
        verbose_name='Tip document',
    )
    titlu = models.CharField(max_length=200, verbose_name='Titlu document')
    fisier = models.FileField(
        upload_to='porumbei/documente/%Y/%m/',
        verbose_name='Fișier',
    )
    uploaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Document porumbel'
        verbose_name_plural = 'Documente porumbei'
        ordering = ['tip', '-uploaded_at']

    def __str__(self):
        return f'{self.get_tip_display()} – {self.titlu}'

    @property
    def extensie(self):
        return os.path.splitext(self.fisier.name)[1].lower()

    @property
    def is_image(self):
        return self.extensie in ('.jpg', '.jpeg', '.png', '.webp', '.gif')

    @property
    def is_pdf(self):
        return self.extensie == '.pdf'
