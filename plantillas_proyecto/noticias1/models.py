from django.conf import settings
from django.db import models

# Create your models here.
class Post(models.Model):
  titulo = models.CharField(max_length=100)
  contenido = models.TextField()
  fecha = models.DateTimeField(auto_now_add=True)
  # Usuario que escribió el post (null=True para no romper posts que ya existían)
  autor = models.ForeignKey(
    settings.AUTH_USER_MODEL,
    on_delete=models.CASCADE,
    related_name='posts',
    null=True,
    blank=True,
  )

  class Meta:
    ordering = ['-fecha']

  def __str__(self):
    return self.titulo
