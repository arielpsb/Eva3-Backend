from django.shortcuts import render, redirect, get_object_or_404
from django.views.generic import ListView
from django.contrib import messages
from django.utils import timezone
from datetime import timedelta 
from .models import Sala, Reserva
from .forms import ReservaForm

# Configuración: Duración máxima de 2 horas
DURACION_MAXIMA_RESERVA = timedelta(hours=2)

# --- FUNCIONES AUXILIARES (Lógica de negocio) ---

def _obtener_hora_fin_reserva(hora_inicio, hora_fin_propuesta):
    """
    Calcula la hora de término final.
    Si el usuario no pone nada o se pasa de 2 horas, cortamos a 2 horas.
    """
    hora_fin_maxima = hora_inicio + DURACION_MAXIMA_RESERVA
    
    if hora_fin_propuesta and hora_fin_propuesta <= hora_fin_maxima:
        return hora_fin_propuesta
    
    return hora_fin_maxima

def _verificar_conflicto_reserva(sala, inicio, fin):
    """
    Revisa si ya existe una reserva en ese rango de tiempo.
    Retorna True si hay conflicto (ocupada).
    """
    # Buscamos si hay alguna reserva donde:
    # Su fin sea mayor a mi inicio Y su inicio sea menor a mi fin
    return Reserva.objects.filter(
        sala=sala,
        hora_fin__gt=inicio,      
        hora_inicio__lt=fin      
    ).exists()

# --- VISTAS ---

class ListaSalas(ListView):
    model = Sala
    template_name = 'salas.html'
    context_object_name = 'salas'
    
    def get_queryset(self):
        # Filtramos por el campo 'disponibilidad' (True)
        return Sala.objects.filter(disponibilidad=True).order_by('nombre')

    def get_context_data(self, **kwargs):
        contexto = super().get_context_data(**kwargs)
        ahora = timezone.now()
        
        salas_procesadas = []
        for sala in contexto['object_list']:
            # Buscamos si hay una reserva activa ahora (hora_fin > ahora)
            reserva_encontrada = sala.reserva_set.filter(hora_fin__gt=ahora).first()
            
            # Creamos atributos temporales para usar en el HTML
            # 'esta_disponible' es True si NO se encontró reserva
            sala.esta_disponible = reserva_encontrada is None
            sala.reserva_activa = reserva_encontrada
            
            salas_procesadas.append(sala)

        contexto['salas'] = salas_procesadas
        return contexto

def crear_reserva_view(request, sala_pk):
    sala = get_object_or_404(Sala, pk=sala_pk)
    ahora = timezone.now()

    # 1. Verificar disponibilidad inmediata antes de mostrar formulario
    esta_ocupada = sala.reserva_set.filter(hora_fin__gt=ahora).exists()
    if esta_ocupada:
        messages.error(request, f'La Sala "{sala.nombre}" no está disponible en este momento.')
        return redirect('sala_list')

    if request.method == 'POST':
        formulario = ReservaForm(request.POST, sala=sala)
        
        if formulario.is_valid():
            # Definimos la hora de inicio como AHORA
            start = timezone.now()
            # Obtenemos la hora fin que propuso el usuario
            end_propuesta = formulario.cleaned_data.get('hora_fin')
            
            # Calculamos la hora fin real (aplicando regla de 2 horas)
            end_final = _obtener_hora_fin_reserva(start, end_propuesta)

            # Validaciones extra
            if end_final <= start:
                 messages.error(request, 'Error: La hora de término debe ser futura.')
                 return render(request, 'reservar.html', {'sala': sala, 'form': formulario})
            
            if _verificar_conflicto_reserva(sala, start, end_final):
                messages.error(request, 'Error: La sala ya está reservada en ese horario.')
                return render(request, 'reservar.html', {'sala': sala, 'form': formulario})
            
            # Guardar la reserva
            nueva_reserva = formulario.save(commit=False)
            nueva_reserva.sala = sala
            nueva_reserva.hora_inicio = start
            nueva_reserva.hora_fin = end_final
            # El rut_usuario ya viene validado desde el formulario
            nueva_reserva.save() 

            messages.success(request, f'¡Reserva exitosa para {sala.nombre}!')
            return redirect('sala_list')
        else:
            messages.error(request, 'Error en el formulario. Revisa el RUT.')
            return render(request, 'reservar.html', {'sala': sala, 'form': formulario})

    else:
        # GET: Mostrar formulario vacío
        formulario = ReservaForm(sala=sala) 

    contexto = {'sala': sala, 'form': formulario}
    return render(request, 'reservar.html', contexto)