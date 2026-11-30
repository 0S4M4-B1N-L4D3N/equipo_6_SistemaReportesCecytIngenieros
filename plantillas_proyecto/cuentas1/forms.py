from django import forms
from django.contrib.auth.models import User


class RegistroForm(forms.Form):
    nombre = forms.CharField(label='Nombre completo', max_length=150)
    email = forms.EmailField(label='Correo electrónico')
    contrasena = forms.CharField(label='Contraseña', min_length=8, widget=forms.PasswordInput)

    def clean_email(self):
        email = self.cleaned_data['email'].lower()
        if User.objects.filter(username=email).exists():
            raise forms.ValidationError('Ya existe una cuenta con ese correo.')
        return email
