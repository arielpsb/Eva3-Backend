import re
from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _

# Expresión regular para el formato xxxxxxxx-x
REGEX_RUT = r'^\d{7,8}-[\dkK]$'

def validar_rut(valor):
    """
    Valida que el formato sea números, guion y dígito (o K).
    """
    if not re.match(REGEX_RUT, valor):
        raise ValidationError(
            _('El RUT %(valor)s no tiene el formato válido (Ej: 12345678-K).'),
            params={'valor': valor},
            code='formato_rut_invalido'
        )
    # Retorna el valor en mayúsculas
    return valor.upper()