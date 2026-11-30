"""Lo que la ventana controla, sin tkinter: dos procesadores con el mismo programa.

La ventana solo llama a estos métodos y dibuja las Instantanea que devuelven,
así que todo el comportamiento de los botones se prueba sin pantalla
(tests/test_sesion.py).
"""

from collections import deque
from dataclasses import dataclass

from constants.interfaz import HISTORIAL_EJECUCIONES
from constants.procesadores import LIMITE_CICLOS
from simulador.isa.ensamblador import ensamblar
from simulador.nucleo.programa import Programa
from simulador.procesadores import PROCESADORES
from simulador.procesadores.base import Instantanea, Procesador


@dataclass(frozen=True)
class Resumen:
    """Una fila del historial (especificación, punto 6)."""
    procesador: str
    ciclos: int
    instrucciones: int
    cpi: float
    tiempo_ps: int

    @classmethod
    def de(cls, cpu: Procesador) -> "Resumen":
        m = cpu.metricas
        return cls(cpu.nombre, m.ciclos, m.instrucciones, m.cpi, m.tiempo_ps)


@dataclass(frozen=True)
class Ejecucion:
    """Una entrada del historial: el código que se corrió y un Resumen por procesador."""
    fuente: str
    resumenes: tuple[Resumen, ...]


class Sesion:
    def __init__(self, catalogo: dict[str, type[Procesador]] = PROCESADORES):
        self.catalogo = catalogo
        self.programa: Programa | None = None
        self.fuente = ""   # el código ensamblado que corre ahora
        self.procesadores: list[Procesador] = []
        self.instantaneas: list[Instantanea | None] = []
        self.historial: deque[Ejecucion] = deque(maxlen=HISTORIAL_EJECUCIONES)
        self._registrada = False
        self.pasos = 0   # llamadas a paso() desde que se cargó: "◀ Atrás" las repite menos una

    def cargar(self, fuente: str, nombres: tuple[str, ...], comprimir: bool = False) -> None:
        """Ensambla y carga en cada procesador. Lanza ErrorEnsamblador si el código falla.

        comprimir: usar instrucciones de 16 bits (extensión C) donde se pueda.
        """
        self.programa = ensamblar(fuente, comprimir)
        self.fuente = fuente
        self.procesadores = [self.catalogo[nombre]() for nombre in nombres]
        self.reiniciar()

    def reiniciar(self) -> None:
        self._volver_al_inicio()
        self._registrada = False

    def _volver_al_inicio(self) -> None:
        for cpu in self.procesadores:
            cpu.cargar(self.programa)
        self.instantaneas = [None] * len(self.procesadores)
        self.pasos = 0

    def retroceder(self) -> None:
        """Vuelve un paso atrás. La simulación es determinista:
        recargar y repetir pasos - 1 deja exactamente el estado anterior."""
        objetivo = self.pasos - 1
        if objetivo < 0:
            return
        self._volver_al_inicio()   # el historial ya registrado se conserva
        for _ in range(objetivo):
            self.paso()

    @property
    def cargada(self) -> bool:
        return bool(self.procesadores)

    @property
    def terminada(self) -> bool:
        return all(cpu.terminado for cpu in self.procesadores)

    def paso(self) -> list[Instantanea | None]:
        """Un ciclo de cada procesador que no haya terminado (9a).

        Los dos avanzan un ciclo de SU reloj; el tiempo de cada uno se lee
        en Instantanea.tiempo_ps.
        """
        if self.terminada:
            return self.instantaneas
        for i, cpu in enumerate(self.procesadores):
            if not cpu.terminado:
                self.instantaneas[i] = cpu.paso()
        self.pasos += 1
        self._registrar_si_termino()
        return self.instantaneas

    def ejecutar_todo(self, limite_ciclos: int = LIMITE_CICLOS) -> None:
        """Ejecución completa (9c)."""
        while not self.terminada:
            self._verificar_limite(limite_ciclos)
            self.paso()

    def ejecutar_hasta(self, evento: str, limite_ciclos: int = LIMITE_CICLOS) -> bool:
        """Avanza hasta que algún procesador reporte el evento. False si terminó antes."""
        while not self.terminada:
            self._verificar_limite(limite_ciclos)
            if any(evento in i.eventos for i in self._paso_nuevas()):
                return True
        return False

    def _paso_nuevas(self) -> list[Instantanea]:
        """paso(), devolviendo solo las instantáneas de los que avanzaron."""
        activos = [i for i, cpu in enumerate(self.procesadores) if not cpu.terminado]
        self.paso()
        return [self.instantaneas[i] for i in activos]

    def _verificar_limite(self, limite_ciclos: int) -> None:
        if any(cpu.metricas.ciclos >= limite_ciclos for cpu in self.procesadores):
            raise RuntimeError(f"Se superó el límite de {limite_ciclos} ciclos")

    def _registrar_si_termino(self) -> None:
        if self.terminada and not self._registrada:
            resumenes = tuple(Resumen.de(cpu) for cpu in self.procesadores)
            self.historial.appendleft(Ejecucion(self.fuente, resumenes))
            self._registrada = True
