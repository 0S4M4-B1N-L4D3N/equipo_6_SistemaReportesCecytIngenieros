from django.urls import path
from .views import PostListView, PostDetailView, PostCreateView, PostUpdateView, PostDeleteView, CatalogoView
urlpatterns = [
  path('', PostListView.as_view(), name='post_list'),
  path('catalogo/', CatalogoView.as_view(), name='catalogo'),
  path('post/<int:pk>/', PostDetailView.as_view(), name='post_detail'),
  path('post/nuevo/', PostCreateView.as_view(), name='post_new'),
  path('post/<int:pk>/editar/', PostUpdateView.as_view(), name='post_edit'),
  path('post/<int:pk>/eliminar/', PostDeleteView.as_view(), name='post_delete'),
]