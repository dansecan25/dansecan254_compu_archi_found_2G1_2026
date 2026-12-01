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

from constants.isa import ACCESO_MEMORIA, TAMANO_ATOMICA
from constants.memoria import DIRECCION_FIN, PILA_INICIAL, TAMANO_MEMORIA
from constants.procesadores import LIMITE_CICLOS, MNEMONICOS_FIN
from constants.registros import BANCO_FLOTANTE, REGISTRO_RA, REGISTRO_SP, SIN_BANCO
from simulador.isa import rv32a, semantica, zicsr
from simulador.isa.instruccion import Instruccion
from simulador.isa.punto_flotante import CAJA_NAN
from simulador.nucleo.csr import ArchivoCSR
from simulador.nucleo.memoria import ErrorMemoria, Memoria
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
    # Solo segmentados: etapa -> clase de la instrucción que la ocupa (None si está vacía).
    clases: dict[str, str | None] = field(default_factory=dict)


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
        self.csr = ArchivoCSR(self.metricas)
        self.reserva: int | None = None   # dirección reservada por lr.w
        self.pc = 0
        self.terminado = True   # hasta que se cargue un programa

    def cargar(self, programa: Programa) -> None:
        self.programa = programa
        self.regs = BancoRegistros()
        self.memoria = Memoria(TAMANO_MEMORIA)
        self.memoria.cargar_imagen(0, programa.imagen_texto)
        self.memoria.cargar_imagen(programa.base_datos, programa.imagen_datos)
        self.metricas = Metricas()
        self.csr = ArchivoCSR(self.metricas)
        self.reserva = None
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

    def _leer_registro(self, banco: str, indice: int) -> int:
        if banco == SIN_BANCO:
            return 0
        return self.regs.leer_f(indice) if banco == BANCO_FLOTANTE else self.regs.leer(indice)

    def _operandos(self, ins: Instruccion) -> tuple[int, int, int]:
        """Valores de rs1, rs2 y rs3, cada uno de su banco (x o f)."""
        _, banco1, banco2, banco3 = ins.bancos
        return (self._leer_registro(banco1, ins.rs1), self._leer_registro(banco2, ins.rs2),
                self._leer_registro(banco3, ins.rs3))

    def _calcular(self, ins: Instruccion, a: int, b: int, c: int = 0) -> int:
        """Etapa EX. Las de punto flotante acumulan sus banderas en fflags;
        las de Zicsr leen y escriben aquí su CSR (el resultado es el valor anterior)."""
        resultado, banderas = semantica.calcular_con_banderas(ins, a, b, c, self.csr.frm)
        self.csr.acumular(banderas)
        if ins.clase == "csr":
            anterior = self.csr.leer(ins.imm)
            nuevo = zicsr.nuevo_valor(ins, anterior, resultado)
            if nuevo is not None:
                self.csr.escribir(ins.imm, nuevo)
            return anterior
        return resultado

    def _acceder_memoria(self, ins: Instruccion, direccion: int, dato: int) -> int | None:
        """Etapa MEM: lee (load), escribe (store) o las dos (amo). Devuelve el valor leído o None."""
        if ins.clase == "amo":
            return self._atomica(ins, direccion, dato)
        n_bytes, con_signo = ACCESO_MEMORIA[ins.mnemonico]
        if ins.clase == "load":
            valor = self.memoria.leer(direccion, n_bytes, con_signo)
            # Un float simple en un registro f de 64 bits va con NaN-boxing.
            return valor | CAJA_NAN if ins.bancos[0] == BANCO_FLOTANTE and n_bytes < 8 else valor
        self.memoria.escribir(direccion, dato, n_bytes)
        return None

    def _atomica(self, ins: Instruccion, direccion: int, dato: int) -> int:
        """Lee, opera y escribe en el mismo acceso; rd recibe el valor anterior (rv32a.py)."""
        if direccion % TAMANO_ATOMICA:
            raise ErrorMemoria(f"Acceso atómico desalineado: 0x{direccion:08x}")
        anterior = self.memoria.leer(direccion, TAMANO_ATOMICA)
        if ins.mnemonico == rv32a.LR:
            self.reserva = direccion
            return anterior
        if ins.mnemonico == rv32a.SC:
            valida, self.reserva = self.reserva == direccion, None
            if valida:
                self.memoria.escribir(direccion, dato, TAMANO_ATOMICA)
            return rv32a.SC_EXITO if valida else rv32a.SC_FALLO
        self.memoria.escribir(direccion, rv32a.OPERACIONES_AMO[ins.mnemonico](anterior, dato),
                              TAMANO_ATOMICA)
        return anterior

    def _escribir_destino(self, ins: Instruccion, valor: int) -> None:
        """Etapa WB. Las escrituras a x0 ya se descartan en el decodificador (destino=None)."""
        if ins.destino is None:
            return
        banco, indice = ins.destino
        if banco == BANCO_FLOTANTE:
            self.regs.escribir_f(indice, valor)
        else:
            self.regs.escribir(indice, valor)

    def _es_fin(self, pc: int) -> bool:
        """main hizo 'ret' o la ejecución pasó la última instrucción."""
        return pc == DIRECCION_FIN or pc == self.programa.fin_texto

    def _termina(self, ins: Instruccion, siguiente: int) -> bool:
        """Al completar ins: ¿se detiene la simulación?"""
        return self._es_fin(siguiente) or ins.mnemonico in MNEMONICOS_FIN

    def _instantanea(self, etapas: dict[str, str | None], unidades: frozenset[str],
                     eventos: tuple[str, ...] = (),
                     internos: dict[str, int] | None = None,
                     fsm: EstadoFSM | None = None,
                     clases: dict[str, str | None] | None = None) -> Instantanea:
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
            clases=dict(clases or {}),
        )
