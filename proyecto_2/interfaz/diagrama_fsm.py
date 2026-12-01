"""Máquina de estados del multiciclo (tarea D6).

Migrado de FSMCanvas (Front/vista_multiciclo.py). Corrige:
  * solo dibujaba el camino de lw: faltaban las vueltas a IF de branch (tras EX),
    store (tras MEM) y ecall/fence (tras ID), así que la FSM no coincidía con
    lo que ejecutaba el procesador;
  * EX -> MEM se dibujaba del borde derecho de EX al izquierdo de MEM, que
    estaba a la izquierda y abajo, y la flecha cruzaba los nodos;
  * las aristas eran una lista escrita a mano; ahora salen de
    FASES_POR_CLASE, la misma tabla que ejecuta el simulador.

Además de resaltar el estado, resalta el camino de la clase de la
instrucción en curso y cuántos ciclos lleva la fase (mul/div largos).
"""

import tkinter as tk

from constants.interfaz import BLOQUE, BORDE, FUENTE_PEQUENA, FUENTE_PUERTO, RESALTADO, TEXTO_SECUNDARIO
from constants.procesadores import ETAPAS, IF
from interfaz.componentes_graficos import Bloque, Cable, LienzoEscalable
from simulador.nucleo.ruta_datos import transiciones_fsm
from simulador.procesadores.base import EstadoFSM

RADIO = 22
Y_ESTADOS = 72
X_ESTADOS = dict(zip(ETAPAS, (45, 160, 275, 390, 505)))
# Las vueltas a IF bajan más cuanto más lejos está el origen, para no encimarse.
PROFUNDIDAD_VUELTA = 14
ALTURA_SALTO = 44                # arco de las aristas que se saltan una fase (EX -> WB)
# IF -> ID y ID -> EX las usan (casi) todas las clases: no se rotulan.
MAXIMO_CLASES_ROTULO = 2


class NodoEstado(Bloque):
    def __init__(self, canvas, fase):
        x = X_ESTADOS[fase]
        super().__init__(canvas, x - RADIO, Y_ESTADOS - RADIO, 2 * RADIO, 2 * RADIO, fase)

    def _dibujar(self) -> int:
        return self.canvas.create_oval(self.x, self.y, self.x + self.ancho, self.y + self.alto,
                                       fill=BLOQUE, outline=BORDE, width=1)


class DiagramaFSM(LienzoEscalable):
    ANCHO = 680
    ALTO = 175

    def __init__(self, padre: tk.Misc):
        super().__init__(padre)
        self.aristas: dict[tuple[str, str], tuple[Cable, tuple[str, ...]]] = {}
        orden = {fase: i for i, fase in enumerate(ETAPAS)}
        for (origen, destino), clases in transiciones_fsm().items():
            if destino == IF:
                puntos, rotulo = self._vuelta(origen, orden[origen])
            elif orden[destino] == orden[origen] + 1:
                puntos, rotulo = self._siguiente(origen, destino)
            else:
                puntos, rotulo = self._salto(origen, destino)
            self.aristas[(origen, destino)] = (Cable(self, puntos, suave=destino != IF), clases)
            x, y, ancla, separador = rotulo
            if len(clases) <= MAXIMO_CLASES_ROTULO or destino == IF or y < Y_ESTADOS - RADIO:
                self.create_text(x, y, text=separador.join(clases), fill=TEXTO_SECUNDARIO,
                                 font=FUENTE_PUERTO, anchor=ancla, justify="center")
        self.nodos = {fase: NodoEstado(self, fase) for fase in ETAPAS}
        self.detalle = self.create_text(self.ANCHO // 2, self.ALTO - 8, text="", fill=RESALTADO,
                                        font=FUENTE_PEQUENA)

    @staticmethod
    def _siguiente(origen: str, destino: str):
        x0, x1 = X_ESTADOS[origen] + RADIO, X_ESTADOS[destino] - RADIO
        # El texto no se escala con el lienzo: una clase por línea para que quepa entre los nodos.
        return [(x0, Y_ESTADOS), (x1, Y_ESTADOS)], ((x0 + x1) // 2, Y_ESTADOS - 2, "s", ",\n")

    @staticmethod
    def _salto(origen: str, destino: str):
        x0, x1 = X_ESTADOS[origen], X_ESTADOS[destino]
        arriba = Y_ESTADOS - RADIO
        cima = arriba - ALTURA_SALTO
        return [(x0, arriba), ((x0 + x1) // 2, cima), (x1, arriba)], ((x0 + x1) // 2, cima + 6, "center", ", ")

    @staticmethod
    def _vuelta(origen: str, numero: int):
        """numero = distancia a IF; los arcos quedan anidados y no se cruzan."""
        x0, x_if = X_ESTADOS[origen], X_ESTADOS[IF]
        abajo = Y_ESTADOS + RADIO
        fondo = abajo + PROFUNDIDAD_VUELTA * numero
        # Entra a IF por abajo, un poco corrido para que las flechas no se tapen.
        entrada = x_if - RADIO // 2 + 4 * numero
        puntos = [(x0, abajo), (x0, fondo), (entrada, fondo), (entrada, abajo + 1)]
        # La última vuelta se rotula a la izquierda de su bajada para no salirse del lienzo.
        ultima = origen == ETAPAS[-1]
        return puntos, (x0 - 4 if ultima else x0 + 4, fondo - 6, "e" if ultima else "w", ", ")

    def mostrar(self, estado: EstadoFSM | None) -> None:
        for fase, nodo in self.nodos.items():
            nodo.activar(estado is not None and fase == estado.fase)
        for (origen, destino), (cable, clases) in self.aristas.items():
            cable.activar(estado is not None and estado.clase in clases)
        if estado is None:
            self.itemconfig(self.detalle, text="")
            return
        ciclos = f" · ciclo {estado.ciclo} de {estado.ciclos}" if estado.ciclos > 1 else ""
        self.itemconfig(self.detalle, text=f"Estado {estado.fase} · clase {estado.clase}{ciclos}")
