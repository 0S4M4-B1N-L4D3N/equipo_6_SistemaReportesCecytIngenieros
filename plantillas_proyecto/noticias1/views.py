from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.urls import reverse_lazy
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView

from .models import Post


# LoginRequiredMixin: si el usuario no ha iniciado sesión, lo manda a LOGIN_URL
# y después de entrar lo regresa a la página que quería ver (?next=...).

class PostListView(LoginRequiredMixin, ListView):
  model = Post
  template_name = 'noticias/post_list.html'
  context_object_name = 'posts'


class PostDetailView(LoginRequiredMixin, DetailView):
  model = Post
  template_name = 'noticias/post_detail.html'


class PostCreateView(LoginRequiredMixin, CreateView):
  model = Post
  fields = ['titulo', 'contenido']
  template_name = 'noticias/post_form.html'
  success_url = reverse_lazy('post_list')

  def form_valid(self, form):
    # El autor es siempre el usuario que inició sesión (no se elige en el formulario)
    form.instance.autor = self.request.user
    messages.success(self.request, 'Post creado correctamente.')
    return super().form_valid(form)


class SoloSuperusuarioMixin(LoginRequiredMixin, UserPassesTestMixin):
  """Solo un superusuario de Django puede editar o eliminar posts.
  Cualquier otro usuario (aunque sea el autor) recibe un 403 Prohibido."""

  def test_func(self):
    return self.request.user.is_superuser


class PostUpdateView(SoloSuperusuarioMixin, UpdateView):
  model = Post
  fields = ['titulo', 'contenido']
  template_name = 'noticias/post_form.html'
  success_url = reverse_lazy('post_list')

  def form_valid(self, form):
    messages.success(self.request, 'Post actualizado.')
    return super().form_valid(form)


class PostDeleteView(SoloSuperusuarioMixin, DeleteView):
  model = Post
  template_name = 'noticias/post_confirm_delete.html'
  success_url = reverse_lazy('post_list')

  def form_valid(self, form):
    messages.success(self.request, 'Post eliminado.')
    return super().form_valid(form)


class CatalogoView(LoginRequiredMixin, ListView):
  """Panel / catálogo con Cards, Alerts y Buttons de Bootstrap (Práctica 5.3)."""
  model = Post
  template_name = 'noticias/catalogo.html'
  context_object_name = 'posts'

  def get_context_data(self, **kwargs):
    from django.contrib.auth import get_user_model
    context = super().get_context_data(**kwargs)
    context['total_posts'] = Post.objects.count()
    context['mis_posts'] = Post.objects.filter(autor=self.request.user).count()
    context['total_usuarios'] = get_user_model().objects.count()
    return context

