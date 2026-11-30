from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.shortcuts import redirect, render

from .forms import RegistroForm


def registro(request):
    if request.method == 'POST':
        form = RegistroForm(request.POST)
        if form.is_valid():
            datos = form.cleaned_data
            # El correo se guarda también como nombre de usuario:
            # así el login de Django funciona escribiendo el correo.
            User.objects.create_user(
                username=datos['email'],
                email=datos['email'],
                password=datos['contrasena'],
                first_name=datos['nombre'],
            )
            messages.success(request, 'Cuenta creada. Ya puedes iniciar sesión.')
            return redirect('login')
    else:
        form = RegistroForm()
    return render(request, 'registration/registro.html', {'form': form})


@login_required
def solo_para_usuarios(request):
    return render(request, 'protegido.html')
