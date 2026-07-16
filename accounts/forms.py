from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import User


class RegisterForm(UserCreationForm):
    email = forms.EmailField(required=True)
    role = forms.ChoiceField(
        choices=[
            (User.Role.CUMPARATOR, 'Cumpărător'),
            (User.Role.VANZATOR, 'Vânzător / Columbofil'),
        ],
        label='Selectează rolul',
    )
    telefon = forms.CharField(max_length=20, required=False, label='Telefon')

    class Meta:
        model = User
        fields = (
            'username', 'email', 'first_name', 'last_name',
            'role', 'telefon', 'password1', 'password2',
        )

    def save(self, commit=True):
        user = super().save(commit=False)
        user.role = self.cleaned_data['role']
        user.telefon = self.cleaned_data.get('telefon', '')
        user.approval_status = User.ApprovalStatus.PENDING
        if commit:
            user.save()
        return user


class ProfileForm(forms.ModelForm):
    class Meta:
        model = User
        fields = (
            'first_name', 'last_name', 'email',
            'telefon', 'adresa', 'oras', 'judet', 'nume_crescatorie',
        )
