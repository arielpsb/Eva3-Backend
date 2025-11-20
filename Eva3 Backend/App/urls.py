from django.urls import path
from .views import ListaSalas, crear_reserva_view

urlpatterns = [
    # Ruta vacía ('') -> Muestra la lista de salas (Home)
    path('', ListaSalas.as_view(), name='sala_list'),
    
    # Ruta 'reservar/id' -> Llama a la función para reservar una sala específica
    path('reservar/<int:sala_pk>/', crear_reserva_view, name='reserva_create'),
]