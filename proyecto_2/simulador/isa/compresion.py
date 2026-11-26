"""Extensión C (RV32C): instrucciones de 16 bits.  PENDIENTE (tarea D4).

Puntos de enganche ya conectados:
  * ensamblador.py llama a tamano_codificado() al asignar direcciones y a
    comprimir() al codificar. Hoy todo se codifica en 32 bits (válido: la
    extensión C es opcional para el ensamblador, el procesador igual la soporta).
  * decodificador.py llama a expandir() cuando los 2 bits bajos no son 11.

Al implementarla: comprimir cambia tamaños, y eso cambia los desplazamientos
de los saltos, así que el ensamblador debe repetir la asignación de
direcciones hasta que ningún tamaño cambie (relajación).
"""

from constants.isa import MASCARA_NO_COMPRIMIDA, TAMANO_INSTRUCCION


def es_comprimida(media_palabra: int) -> bool:
    return media_palabra & MASCARA_NO_COMPRIMIDA != MASCARA_NO_COMPRIMIDA


def tamano_codificado(mnemonico: str, operandos: list[str]) -> int:
    """Bytes que ocupará la instrucción; 2 cuando exista forma comprimida."""
    return TAMANO_INSTRUCCION


def comprimir(palabra: int) -> int | None:
    """Forma de 16 bits equivalente a la instrucción de 32 bits, o None."""
    return None


def expandir(media_palabra: int) -> int:
    """Instrucción de 32 bits equivalente a una comprimida (tabla RVC de la greencard)."""
    raise NotImplementedError(
        f"Instrucción comprimida 0x{media_palabra:04x}: la extensión C aún no está implementada"
    )
