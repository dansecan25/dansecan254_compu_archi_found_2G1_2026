"""Programa ensamblado: lo que el ensamblador entrega a cualquier procesador.

El mapa de memoria está en constants/memoria.py.
"""

from dataclasses import dataclass, field

from simulador.isa.instruccion import Instruccion


@dataclass
class Programa:
    instrucciones: dict[int, Instruccion]   # pc -> instrucción
    imagen_texto: bytes                     # codificación binaria del texto
    imagen_datos: bytes
    base_datos: int
    entrada: int                            # dirección de 'main' (o 0)
    simbolos: dict[str, int] = field(default_factory=dict)

    @property
    def fin_texto(self) -> int:
        """Dirección siguiente a la última instrucción: llegar aquí termina el programa."""
        return len(self.imagen_texto)
