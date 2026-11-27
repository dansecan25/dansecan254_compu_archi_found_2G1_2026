"""Interfaz común de los cuatro procesadores (especificación, punto 5).

Cada modelo implementa solo _ciclo(): avanzar un ciclo de SU reloj
(un ciclo uniciclo ejecuta una instrucción completa; uno multiciclo, una
fase; uno segmentado, un desplazamiento del pipeline). La interfaz gráfica
solo consume Instantanea y Metricas: nunca lee archivos de log.

Las operaciones que todos los modelos hacen igual (leer operandos, acceder
a memoria, escribir el resultado) viven aquí para no repetirlas.
"""

from abc import ABC, abstractmethod
from collections.abc import Callable
from dataclasses import dataclass, field

from constants.isa import ACCESO_MEMORIA
from constants.memoria import DIRECCION_FIN, PILA_INICIAL, TAMANO_MEMORIA
from constants.procesadores import LIMITE_CICLOS, MNEMONICOS_FIN
from constants.registros import REGISTRO_RA, REGISTRO_SP
from simulador.isa.instruccion import Instruccion
from simulador.nucleo.memoria import Memoria
from simulador.nucleo.programa import Programa
from simulador.nucleo.registros import BancoRegistros


@dataclass(frozen=True)
class EstadoFSM:
    """Solo multiciclo: en qué estado está la máquina y cuánto le falta (lo dibuja la FSM)."""
    fase: str
    clase: str          # define el camino por la FSM (constants.procesadores.FASES_POR_CLASE)
    ciclo: int          # ciclo dentro de la fase, desde 1
    ciclos: int         # ciclos que dura la fase (más de 1 en unidades largas)


@dataclass
class Instantanea:
    """Todo lo visible al usuario después de un ciclo (especificación, punto 11)."""
    ciclo: int
    tiempo_ps: int                        # desde la primera instrucción
    pc: int
    registros: list[int]
    registros_f: list[int]
    # Etapa -> texto de la instrucción que la ocupa (None si está vacía).
    etapas: dict[str, str | None]
    unidades_activas: frozenset[str]      # bloques del diagrama a resaltar (punto 4)
    eventos: tuple[str, ...] = ()
    # Solo multiciclo: IR, A, B, ALUOut y MDR (nombre del bloque -> valor).
    registros_internos: dict[str, int] = field(default_factory=dict)
    fsm: EstadoFSM | None = None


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
    periodo_ps = 0   # lo fija cada subclase a partir de constants.latencias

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
        self.regs.escribir(REGISTRO_SP, PILA_INICIAL)
        self.regs.escribir(REGISTRO_RA, DIRECCION_FIN)   # 'ret' de main termina el programa

    def paso(self) -> Instantanea:
        """Un ciclo (modo 'step by step', especificación 9a)."""
        if self.terminado:
            raise RuntimeError("El programa ya terminó")
        self.metricas.ciclos += 1
        return self._ciclo()

    def ejecutar_hasta(self, condicion: Callable[[Instantanea], bool] | None = None,
                       limite_ciclos: int = LIMITE_CICLOS) -> Instantanea | None:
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
        """Avanza un ciclo; actualiza metricas (salvo ciclos), self.pc y self.terminado."""

    # --- Operaciones compartidas por todos los modelos ---------------------

    def _instruccion_en(self, pc: int) -> Instruccion:
        try:
            return self.programa.instrucciones[pc]
        except KeyError:
            raise RuntimeError(f"El PC 0x{pc:08x} no apunta a una instrucción del programa") from None

    def _operandos(self, ins: Instruccion) -> tuple[int, int]:
        return self.regs.leer(ins.rs1), self.regs.leer(ins.rs2)

    def _acceder_memoria(self, ins: Instruccion, direccion: int, dato: int) -> int | None:
        """Etapa MEM: lee (load) o escribe (store). Devuelve el valor leído o None."""
        n_bytes, con_signo = ACCESO_MEMORIA[ins.mnemonico]
        if ins.clase == "load":
            return self.memoria.leer(direccion, n_bytes, con_signo)
        self.memoria.escribir(direccion, dato, n_bytes)
        return None

    def _escribir_destino(self, ins: Instruccion, valor: int) -> None:
        """Etapa WB. Las escrituras a x0 ya se descartan en el decodificador (destino=None)."""
        if ins.destino is not None:
            self.regs.escribir(ins.rd, valor)

    def _es_fin(self, pc: int) -> bool:
        """main hizo 'ret' o la ejecución pasó la última instrucción."""
        return pc == DIRECCION_FIN or pc == self.programa.fin_texto

    def _termina(self, ins: Instruccion, siguiente: int) -> bool:
        """Al completar ins: ¿se detiene la simulación?"""
        return self._es_fin(siguiente) or ins.mnemonico in MNEMONICOS_FIN

    def _instantanea(self, etapas: dict[str, str | None], unidades: frozenset[str],
                     eventos: tuple[str, ...] = (),
                     internos: dict[str, int] | None = None,
                     fsm: EstadoFSM | None = None) -> Instantanea:
        return Instantanea(
            ciclo=self.metricas.ciclos,
            tiempo_ps=self.metricas.tiempo_ps,
            pc=self.pc,
            registros=self.regs.enteros.copy(),
            registros_f=self.regs.flotantes.copy(),
            etapas=etapas,
            unidades_activas=unidades,
            eventos=eventos,
            registros_internos=dict(internos or {}),
            fsm=fsm,
        )
