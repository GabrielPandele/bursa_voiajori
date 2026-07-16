from django import forms
from django.utils import timezone
from .models import Licitatie
from porumbei.models import Porumbel


class LicitatieForm(forms.ModelForm):
    porumbel = forms.ModelChoiceField(
        queryset=Porumbel.objects.none(),
        label='Selectează porumbelul',
        empty_label='— Alege un porumbel —',
    )

    class Meta:
        model = Licitatie
        fields = ('porumbel', 'pret_start', 'start_time', 'end_time')
        widgets = {
            'pret_start': forms.NumberInput(attrs={
                'min': '1', 'step': '1', 'placeholder': 'ex: 100',
            }),
            'start_time': forms.DateTimeInput(attrs={
                'type': 'datetime-local',
            }),
            'end_time': forms.DateTimeInput(attrs={
                'type': 'datetime-local',
            }),
        }

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        if user:
            # Doar porumbeii proprii care nu au deja licitație activă
            self.fields['porumbel'].queryset = Porumbel.objects.filter(
                proprietar=user,
            ).exclude(
                licitatie__status__in=[
                    Licitatie.Status.PENDING,
                    Licitatie.Status.ACTIVA,
                ]
            )

    def clean_pret_start(self):
        pret = self.cleaned_data['pret_start']
        if pret <= 0:
            raise forms.ValidationError('Prețul de start trebuie să fie mai mare de 0.')
        return pret

    def clean(self):
        cleaned = super().clean()
        start = cleaned.get('start_time')
        end = cleaned.get('end_time')

        if start and end:
            now = timezone.now()
            if start < now:
                self.add_error('start_time', 'Data de start trebuie să fie în viitor.')
            if end <= start:
                self.add_error('end_time', 'Data de închidere trebuie să fie după data de start.')
            if end and start and (end - start).total_seconds() < 3600:
                self.add_error('end_time', 'Licitația trebuie să dureze cel puțin 1 oră.')

        return cleaned
