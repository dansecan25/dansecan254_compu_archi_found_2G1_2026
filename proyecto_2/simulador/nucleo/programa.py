"""Programa ensamblado: lo que el ensamblador entrega a cualquier procesador.

Mapa de memoria (espacio de direcciones único):

    0x00000000  segmento de texto (instrucciones codificadas)
    base_datos  segmento de datos (.data/.rodata/.bss), alineado a 16
    ...         libre
    tope        pila (sp arranca aquí y crece hacia abajo)
"""

from dataclasses import dataclass, field

from simulador.isa.instruccion import Instruccion

TAMANO_MEMORIA = 64 * 1024

# Valor inicial de ra: cuando main hace 'ret' el PC llega aquí y el programa
# termina. Así se ejecuta el código de GodBolt tal cual, sin agregar nada.
DIRECCION_FIN = 0xFFFFFFFC


@dataclass
class Programa:
    instrucciones: dict[int, Instruccion]   # pc -> instrucción
    imagen_texto: bytes                     # codificación binaria del texto
    imagen_datos: bytes
    base_datos: int
    entrada: int                            # dirección de 'main' (o 0)
    simbolos: dict[str, int] = field(default_factory=dict)
