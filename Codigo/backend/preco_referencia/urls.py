from django.urls import path

from . import views

urlpatterns = [
    path('catmat/sugestoes/', views.SugestoesCatmatView.as_view(), name='catmat-sugestoes'),
    path('tabela-referencia/', views.ConsultaTabelaReferenciaView.as_view(), name='tabela-referencia'),
]
