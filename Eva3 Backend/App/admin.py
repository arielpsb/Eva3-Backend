from django.contrib import admin
from .models import Sala, Reserva

# Configuración para gestionar SALAS
@admin.register(Sala)
class SalaAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'capacidad', 'disponibilidad')
    list_filter = ('disponibilidad',)
    search_fields = ('nombre',)
    list_editable = ('disponibilidad',) # Edición rápida

# Configuración para gestionar RESERVAS
@admin.register(Reserva)
class ReservaAdmin(admin.ModelAdmin):
    # Columnas visibles
    list_display = ('id', 'rut_usuario', 'sala', 'hora_inicio', 'hora_fin')
    
    # Estos campos serán "clicables" para ir al formulario completo
    list_display_links = ('id', 'rut_usuario')
    
    # Estos campos se podrán EDITAR directamente en la lista
    list_editable = ('sala', 'hora_inicio', 'hora_fin')
    
    # Filtros y búsqueda
    list_filter = ('sala', 'hora_inicio')
    search_fields = ('rut_usuario', 'sala__nombre')