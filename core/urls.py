from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('transacoes/', views.transacao_list, name='transacao_list'),
    path('transacoes/nova/', views.transacao_create, name='transacao_create'),
    path('transacoes/<int:pk>/editar/', views.transacao_update, name='transacao_update'),
    path('transacoes/<int:pk>/excluir/', views.transacao_delete, name='transacao_delete'),
    path('categorias/', views.categoria_list, name='categoria_list'),
    path('categorias/nova/', views.categoria_create, name='categoria_create'),
    path('categorias/<int:pk>/editar/', views.categoria_update, name='categoria_update'),
    path('categorias/<int:pk>/excluir/', views.categoria_delete, name='categoria_delete'),
    path('relatorios/', views.relatorios, name='relatorios'),
    path('api/criar-categorias-fixas/', views.criar_categorias_fixas_api, name='criar_categorias_fixas_api'),
]