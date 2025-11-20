from django.db import models
from .validators import validar_rut

# Create your models here.

class Sala(models.Model):
    nombre = models.CharField(max_length=50, unique=True)
    capacidad = models.IntegerField()
    disponibilidad = models.BooleanField(default=True)

    def __str__(self):
        return self.nombre
    
class Reserva(models.Model):
    sala = models.ForeignKey(Sala, on_delete=models.CASCADE)
    rut_usuario = models.CharField(
        max_length=10,
        validators=[validar_rut]
    )
    hora_inicio = models.DateTimeField()
    hora_fin = models.DateTimeField()

    def __str__(self):
        return f"Reserva en la sala {self.sala.nombre} por {self.rut_usuario}"