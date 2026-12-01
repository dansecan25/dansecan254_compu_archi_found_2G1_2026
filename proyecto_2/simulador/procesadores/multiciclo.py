"""Procesador multiciclo (especificación 5b): una fase por ciclo de reloj.

Cada clase de instrucción recorre solo las fases que necesita
(constants.procesadores.FASES_POR_CLASE) y cada fase guarda su resultado en
un registro interno (IR, A, B, ALUOut, MDR) para la siguiente, como en la
ruta de datos multiciclo de Patterson & Hennessy. Las unidades largas
(mul/div) ocupan varios ciclos en EX en vez de alargar el reloj.

Migrado de proyecto_2/Simulador/cpuMulticiclo.py del semestre anterior.
Además de los errores que compartía con el uniciclo (registros ABI, PC por
instrucción, inmediatos, 32 bits, límite de 64 instrucciones, reloj de
Python), corrige:
  * jal escribía rd y el PC en EX y no pasaba por WB (CPI 3 en vez de 4);
  * 'la' y 'nop' eran instrucciones propias con su propia temporización,
    en vez de expandirse a addi/lui como las demás pseudoinstrucciones;
  * líneas vacías y directivas consumían ciclos de FETCH/DECODE;
  * el fin del programa se detectaba con un FETCH extra que sumaba un ciclo;
  * solo soportaba add, sub, addi, lw, sw, beq, blt, jal y la.
Y de la versión de este proyecto: si una fase fallaba (p. ej. un acceso fuera
de memoria) ya había descontado su ciclo y la máquina quedaba desfasada.
"""

from constants.procesadores import (
    CLASES_CON_DATO_DE_MEMORIA,
    EX,
    FASES_POR_CLASE,
    ID,
    IF,
    MEM,
    REGISTRO_A,
    REGISTRO_B,
    REGISTRO_DATO_MEMORIA,
    REGISTRO_INSTRUCCION,
    REGISTRO_SALIDA_ALU,
    REGISTROS_INTERNOS,
    WB,
)
from simulador.isa.instruccion import Instruccion
from simulador.isa.semantica import objetivo_salto
from simulador.nucleo.programa import Programa
from simulador.nucleo.ruta_datos import unidades_de_fase_multiciclo
from simulador.nucleo.temporizacion import ciclos_de_fase, periodo_multiciclo
from simulador.procesadores.base import EstadoFSM, Instantanea, Procesador


class Multiciclo(Procesador):
    nombre = "Multiciclo"

    def __init__(self):
        super().__init__()
        self.periodo_ps = periodo_multiciclo()
        self._reiniciar_estado()

    def cargar(self, programa: Programa) -> None:
        super().cargar(programa)
        self._reiniciar_estado()

    def _reiniciar_estado(self) -> None:
        self.ins: Instruccion | None = None   # None = la próxima fase es el IF de otra instrucción
        self.indice_fase = 0
        self.ciclos_restantes = 0             # de la fase actual
        self.internos = dict.fromkeys(REGISTROS_INTERNOS, 0)
        # rs3 (solo fmadd y familia): la ruta de P&H no tiene registro C, no se dibuja.
        self.operando_c = 0

    @property
    def fase(self) -> str:
        """Estado de la máquina de estados (lo dibuja la vista de la FSM)."""
        if self.ins is None:
            return IF
        return FASES_POR_CLASE[self.ins.clase][self.indice_fase]

    def _ciclo(self) -> Instantanea:
        if self.ins is None:
            self._comenzar(self._instruccion_en(self.pc))
        ins, fase = self.ins, self.fase
        ciclos = ciclos_de_fase(ins.clase, fase)
        estado = EstadoFSM(fase, ins.clase, ciclos - self.ciclos_restantes + 1, ciclos)

        if self.ciclos_restantes == 1:
            # Los registros internos se escriben al final de la fase. Si la fase
            # falla (p. ej. acceso fuera de memoria) el estado queda como estaba.
            self._EJECUTAR[fase](self, ins)
            self._avanzar()
        else:
            self.ciclos_restantes -= 1

        self.metricas.tiempo_ps += self.periodo_ps
        etapas = {fase: ins.texto}
        return self._instantanea(etapas, unidades_de_fase_multiciclo(ins.clase, fase),
                                 internos=self.internos, fsm=estado)

    def _comenzar(self, ins: Instruccion) -> None:
        self.ins = ins
        self.indice_fase = 0
        self.ciclos_restantes = ciclos_de_fase(ins.clase, IF)

    def _avanzar(self) -> None:
        ins = self.ins
        fases = FASES_POR_CLASE[ins.clase]
        self.indice_fase += 1
        if self.indice_fase < len(fases):
            self.ciclos_restantes = ciclos_de_fase(ins.clase, fases[self.indice_fase])
            return
        self.metricas.instrucciones += 1
        self.terminado = self._termina(ins, self.pc)
        self.ins = None

    # --- Trabajo de cada fase ---------------------------------------------

    def _fase_if(self, ins: Instruccion) -> None:
        self.internos[REGISTRO_INSTRUCCION] = ins.codificacion
        self.pc = ins.pc + ins.tamano

    def _fase_id(self, ins: Instruccion) -> None:
        self.internos[REGISTRO_A], self.internos[REGISTRO_B], self.operando_c = self._operandos(ins)

    def _fase_ex(self, ins: Instruccion) -> None:
        a, b = self.internos[REGISTRO_A], self.internos[REGISTRO_B]
        resultado = self._calcular(ins, a, b, self.operando_c)
        self.internos[REGISTRO_SALIDA_ALU] = resultado
        if ins.clase == "jump" or (ins.clase == "branch" and resultado):
            self.pc = objetivo_salto(ins, a)

    def _fase_mem(self, ins: Instruccion) -> None:
        leido = self._acceder_memoria(ins, self.internos[REGISTRO_SALIDA_ALU], self.internos[REGISTRO_B])
        if leido is not None:
            self.internos[REGISTRO_DATO_MEMORIA] = leido

    def _fase_wb(self, ins: Instruccion) -> None:
        fuente = REGISTRO_DATO_MEMORIA if ins.clase in CLASES_CON_DATO_DE_MEMORIA else REGISTRO_SALIDA_ALU
        self._escribir_destino(ins, self.internos[fuente])

    _EJECUTAR = {IF: _fase_if, ID: _fase_id, EX: _fase_ex, MEM: _fase_mem, WB: _fase_wb}
