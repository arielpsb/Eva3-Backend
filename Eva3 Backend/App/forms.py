from django import forms
from django.utils import timezone
from datetime import timedelta
from .models import Reserva, Sala, validar_rut 

class ReservaForm(forms.ModelForm):
    rut_usuario = forms.CharField(
        max_length=10, 
        label="RUT del Usuario", 
        validators=[validar_rut],
        help_text="Formato: xxxxxxxx-x (Ej: 12345678-K)"
    )
    
    # Campo oculto para la sala (se asigna automáticamente)
    sala = forms.ModelChoiceField(queryset=Sala.objects.all(), widget=forms.HiddenInput())
    
    # Permitimos que el usuario sugiera una hora de fin
    hora_fin = forms.DateTimeField(
        label="Hora de Término Estimada (Máximo 2 horas)",
        widget=forms.DateTimeInput(attrs={'type': 'datetime-local'}),
        required=False
    )

    class Meta:
        model = Reserva
        fields = ['rut_usuario', 'sala', 'hora_fin']
        
    def __init__(self, *args, **kwargs):
        instancia_sala = kwargs.pop('sala', None)
        super().__init__(*args, **kwargs)
        
        # Asignar la sala si se pasó en la inicialización
        if instancia_sala:
            self.fields['sala'].initial = instancia_sala
            
        # Calcular una hora de fin por defecto (Ahora + 2 horas) para ayudar al usuario
        if 'hora_fin' in self.fields:
             hora_fin_predeterminada = timezone.now() + timedelta(hours=2)
             # Formato compatible con el input HTML datetime-local
             self.fields['hora_fin'].initial = hora_fin_predeterminada.strftime('%Y-%m-%dT%H:%M')