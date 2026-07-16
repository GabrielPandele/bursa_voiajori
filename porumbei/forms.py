from django import forms
from django.core.validators import FileExtensionValidator
from .models import Porumbel, DocumentPorumbel


class MultipleFileInput(forms.FileInput):
    """Widget FileInput care permite selecția multiplă."""
    allow_multiple_selected = True

    def __init__(self, attrs=None):
        super().__init__(attrs={**(attrs or {}), 'multiple': True})


class MultipleImageField(forms.ImageField):
    """ImageField care acceptă mai multe fișiere simultan."""

    def clean(self, data, initial=None):
        # Widget-ul cu allow_multiple_selected returnează o listă
        if not data or data == []:
            if self.required:
                raise forms.ValidationError(self.error_messages['required'])
            return []

        if not isinstance(data, (list, tuple)):
            data = [data]

        result = []
        for f in data:
            result.append(super().clean(f, initial))
        return result


class PorumbelForm(forms.ModelForm):
    imagini = MultipleImageField(
        required=False,
        widget=MultipleFileInput(attrs={'accept': 'image/*'}),
        validators=[FileExtensionValidator(allowed_extensions=['jpg', 'jpeg', 'png', 'webp', 'gif'])],
        help_text='Poți încărca mai multe imagini (JPG, PNG, WebP). Se vor comprima automat.',
    )

    class Meta:
        model = Porumbel
        fields = (
            'serie_inel', 'nume', 'an_nastere', 'sex', 'culoare',
            'linie_genealogica', 'crescator', 'tata_serie', 'mama_serie',
            'descriere_performante', 'vaccinat_paramixoviroza', 'detalii_sanatate',
        )


class DocumentPorumbelForm(forms.ModelForm):
    """Formular pentru încărcarea unui document."""

    fisier = forms.FileField(
        validators=[FileExtensionValidator(
            allowed_extensions=['pdf', 'jpg', 'jpeg', 'png', 'webp', 'doc', 'docx'],
        )],
        help_text='PDF, JPG, PNG sau DOC. Maxim 10 MB.',
    )

    class Meta:
        model = DocumentPorumbel
        fields = ('tip', 'titlu', 'fisier')
