from django.contrib import admin
from django.urls import path, include


urlpatterns = [
    path('admin/', admin.site.urls),
    path('noticias1/', include('noticias1.urls')),
    path('cuentas1/', include('cuentas1.urls')),
    # Portal CECyT (inicio, panel, reportes, servicios, administración...)
    path('', include('portal.urls')),
]
