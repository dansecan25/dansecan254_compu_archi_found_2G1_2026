"""Interfaz común de los cuatro procesadores (especificación, punto 5).

Cada modelo implementa solo _ciclo(): avanzar un ciclo de SU reloj
(un ciclo uniciclo ejecuta una instrucción completa; uno multiciclo, una
fase; uno segmentado, un desplazamiento del pipeline). La interfaz gráfica
solo consume Instantanea y Metricas: nunca lee archivos de log.
"""

from abc import ABC, abstractmethod
from collections.abc import Callable
from dataclasses import dataclass

from simulador.nucleo.memoria import Memoria
from simulador.nucleo.programa import DIRECCION_FIN, TAMANO_MEMORIA, Programa
from simulador.nucleo.registros import BancoRegistros

ETAPAS = ("IF", "ID", "EX", "MEM", "WB")

# Eventos que un procesador puede reportar en un ciclo. La interfaz permite
# "ejecutar hasta" cualquiera de ellos (especificación, punto 9).
EVENTOS = (
    "riesgo_datos",
    "riesgo_control",
    "stall",
    "flush",
    "adelantamiento",
)


@dataclass
class Instantanea:
    """Todo lo visible al usuario después de un ciclo (especificación, punto 11)."""
    ciclo: int
    tiempo_ps: int                        # desde la primera instrucción
    pc: int
    registros: list[int]
    registros_f: list[int]
    # Etapa -> texto de la instrucción que la ocupa (None si está vacía).
    # Uniciclo/multiciclo reportan solo las etapas que usan en ese ciclo.
    etapas: dict[str, str | None]
    unidades_activas: frozenset[str]      # bloques del diagrama a resaltar (punto 4)
    eventos: tuple[str, ...] = ()


@dataclass
class Metricas:
    ciclos: int = 0
    instrucciones: int = 0
    tiempo_ps: int = 0
    stalls: int = 0
    flushes: int = 0
    adelantamientos: int = 0

    @property
    def cpi(self) -> float:
        return self.ciclos / self.instrucciones if self.instrucciones else 0.0


class Procesador(ABC):
    nombre = ""   # lo define cada subclase; se muestra en el selector de la interfaz

    def __init__(self):
        self.programa: Programa | None = None
        self.regs = BancoRegistros()
        self.memoria = Memoria(TAMANO_MEMORIA)
        self.metricas = Metricas()
        self.pc = 0
        self.terminado = True   # hasta que se cargue un programa

    def cargar(self, programa: Programa) -> None:
        self.programa = programa
        self.regs = BancoRegistros()
        self.memoria = Memoria(TAMANO_MEMORIA)
        self.memoria.cargar_imagen(0, programa.imagen_texto)
        self.memoria.cargar_imagen(programa.base_datos, programa.imagen_datos)
        self.metricas = Metricas()
        self.pc = programa.entrada
        self.terminado = False
        self.regs.escribir(2, TAMANO_MEMORIA - 16)   # sp: tope de la pila, alineado a 16
        self.regs.escribir(1, DIRECCION_FIN)         # ra: 'ret' de main termina el programa

    def paso(self) -> Instantanea:
        """Un ciclo (modo 'step by step', especificación 9a)."""
        if self.terminado:
            raise RuntimeError("El programa ya terminó")
        instantanea = self._ciclo()
        self.metricas.ciclos += 1
        return instantanea

    def ejecutar_hasta(self, condicion: Callable[[Instantanea], bool] | None = None,
                       limite_ciclos: int = 1_000_000) -> Instantanea | None:
        """Ejecución completa (9c) o hasta que ocurra un evento (p. ej. riesgo de control)."""
        ultima = None
        while not self.terminado:
            if self.metricas.ciclos >= limite_ciclos:
                raise RuntimeError(f"Se superó el límite de {limite_ciclos} ciclos")
            ultima = self.paso()
            if condicion and condicion(ultima):
                break
        return ultima

    @abstractmethod
    def _ciclo(self) -> Instantanea:
        """Avanza un ciclo, actualiza metricas.instrucciones/tiempo_ps y self.terminado."""
