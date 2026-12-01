"""Diagrama de la ruta de datos RV32 para uniciclo y multiciclo (tareas D5 y D6).

Migrado de UnicleDiagram (Front/vista_uniciclo.py) y MultiDiagram
(Front/vista_multiciclo.py). Corrige lo que tenían:
  * los bloques activos se adivinaban buscando subcadenas en el texto de la
    instrucción ("lw" in instr...); ahora llegan del simulador
    (Instantanea.unidades_activas), con los mismos nombres que usa constants;
  * faltaban el mux de la ALU, el de escritura, el del PC, el sumador de saltos
    MUL/DIV y la FPU; +4 volvía al PC sin pasar por el mux, así que un salto no tenía
    por dónde llegar al PC;
  * el multiciclo era otro dibujo, sin muxes ni extensor ni control y sin cables
    entre los registros internos y la ruta.

Ambos procesadores usan este mismo dibujo; el multiciclo agrega encima los
registros internos (IR, A, B, ALUOut, MDR) en los puntos donde corta la ruta.
Las coordenadas son de un lienzo de ANCHO x ALTO que se escala al espacio libre.
"""

import tkinter as tk

from constants.interfaz import CONTROL_GUIONES, FUENTE_PEQUENA, TEXTO_SECUNDARIO
from constants.procesadores import (
    ALU as UNIDAD_ALU,
    BANCO_REGISTROS,
    CONTROL,
    ETAPAS,
    EXTENSOR_SIGNO,
    FPU,
    MEMORIA_DATOS,
    MEMORIA_INSTRUCCIONES,
    MUL_DIV,
    MUX_ALU,
    MUX_PC,
    MUX_WB,
    PC,
    REGISTRO_A,
    REGISTRO_B,
    REGISTRO_DATO_MEMORIA,
    REGISTRO_INSTRUCCION,
    REGISTRO_SALIDA_ALU,
    SUMADOR_PC,
    SUMADOR_SALTO,
)
from interfaz.componentes_graficos import (
    ALU,
    Bloque,
    BloqueBancoRegistros,
    BloqueMemoria,
    Cable,
    LienzoEscalable,
    Multiplexor,
    RegistroInterno,
    Sumador,
)

# Cables: (puntos, unidades que deben estar activas para resaltarlo).
CABLES = (
    # IF
    (((40, 180), (55, 180)), {PC}),
    (((95, 180), (115, 180)), {PC, MEMORIA_INSTRUCCIONES}),
    (((75, 155), (75, 67), (130, 67)), {SUMADOR_PC}),
    (((147, 104), (147, 84)), {SUMADOR_PC}),
    (((164, 67), (185, 67), (185, 30), (12, 30), (12, 170), (20, 170)), {SUMADOR_PC}),
    (((75, 155), (75, 20), (507, 20), (507, 40)), {SUMADOR_SALTO}),
    (((524, 57), (580, 57), (580, 8), (4, 8), (4, 190), (20, 190)), {SUMADOR_SALTO, MUX_PC}),
    # ID: el campo de la instrucción reparte a control, registros y extensor
    (((205, 180), (245, 180), (245, 58), (260, 58)), {CONTROL}),
    (((205, 180), (245, 180), (245, 165), (285, 165)), {BANCO_REGISTROS}),
    (((205, 180), (245, 180), (245, 185), (285, 185)), {BANCO_REGISTROS}),
    (((205, 180), (245, 180), (245, 225), (285, 225)), {BANCO_REGISTROS}),
    (((205, 180), (245, 180), (245, 298), (295, 298)), {EXTENSOR_SIGNO}),
    # EX
    (((385, 165), (485, 165)), {UNIDAD_ALU}),
    (((385, 165), (466, 165), (466, 255), (485, 255)), {MUL_DIV}),
    (((385, 185), (420, 185), (420, 205), (440, 205)), {MUX_ALU}),
    (((385, 185), (420, 185), (420, 271), (485, 271)), {MUL_DIV}),
    (((365, 298), (432, 298), (432, 221), (440, 221)), {EXTENSOR_SIGNO, MUX_ALU}),
    (((365, 298), (477, 298), (477, 57), (490, 57)), {EXTENSOR_SIGNO, SUMADOR_SALTO}),
    (((460, 213), (485, 213)), {MUX_ALU, UNIDAD_ALU}),
    # MEM
    (((545, 189), (585, 189), (585, 165), (600, 165)), {MEMORIA_DATOS}),
    (((385, 185), (420, 185), (420, 325), (590, 325), (590, 215), (600, 215)), {MEMORIA_DATOS}),
    # WB
    (((545, 189), (585, 189), (585, 130), (722, 130), (722, 170), (730, 170)), {UNIDAD_ALU, MUX_WB}),
    (((690, 190), (730, 190)), {MEMORIA_DATOS, MUX_WB}),
    (((545, 263), (722, 263), (722, 210), (730, 210)), {MUL_DIV, MUX_WB}),
    # FPU (F/D): lee los mismos puertos del banco y entrega por la misma entrada del mux
    (((385, 165), (466, 165), (466, 300), (485, 300)), {FPU}),
    (((385, 185), (420, 185), (420, 311), (485, 311)), {FPU}),
    (((545, 305), (722, 305), (722, 210), (730, 210)), {FPU, MUX_WB}),
    (((750, 190), (770, 190), (770, 345), (262, 345), (262, 245), (285, 245)), {MUX_WB, BANCO_REGISTROS}),
)

# Señales de control (punteadas) hacia los muxes, la memoria y la escritura de registros.
SENALES_CONTROL = (
    ((295, 76), (295, 100), (740, 100), (740, 160)),
    ((335, 100), (335, 140)),
    ((450, 100), (450, 192)),
    ((645, 100), (645, 140)),
)

# Registros internos del multiciclo: (unidad, x, y, ancho, alto, nombre, etiqueta abajo).
REGISTROS_INTERNOS = (
    (REGISTRO_INSTRUCCION, 215, 150, 16, 60, "IR", False),
    (REGISTRO_A, 395, 154, 16, 20, "A", False),
    (REGISTRO_B, 395, 177, 16, 18, "B", True),
    (REGISTRO_SALIDA_ALU, 555, 165, 16, 110, "ALUOut", True),
    (REGISTRO_DATO_MEMORIA, 698, 175, 16, 30, "MDR", False),
)

# Rótulos de etapa al pie del diagrama.
POSICION_ETAPAS = dict(zip(ETAPAS, (110, 320, 500, 645, 740)))
Y_ETAPAS = 358


class DiagramaRutaDatos(LienzoEscalable):
    ANCHO = 790
    ALTO = 368

    def __init__(self, padre: tk.Misc, con_registros_internos: bool = False):
        super().__init__(padre)
        self.cables = [(Cable(self, list(puntos)), frozenset(unidades)) for puntos, unidades in CABLES]
        self.control = [Cable(self, list(puntos), guiones=CONTROL_GUIONES) for puntos in SENALES_CONTROL]
        self.create_text(147, 112, text="4", fill=TEXTO_SECUNDARIO, font=FUENTE_PEQUENA)
        self.bloques = {
            MUX_PC: Multiplexor(self, 20, 150, 20, 60),
            PC: Bloque(self, 55, 155, 40, 50, "PC"),
            MEMORIA_INSTRUCCIONES: BloqueMemoria(self, 115, 135, 90, 90, "Memoria\nde instr."),
            SUMADOR_PC: Sumador(self, 130, 50),
            CONTROL: Bloque(self, 260, 40, 70, 36, "Control"),
            BANCO_REGISTROS: BloqueBancoRegistros(self, 285, 140),
            EXTENSOR_SIGNO: Bloque(self, 295, 280, 70, 36, "Extensor\nde signo"),
            MUX_ALU: Multiplexor(self, 440, 188, 20, 50),
            UNIDAD_ALU: ALU(self, 485, 149),
            MUL_DIV: Bloque(self, 485, 245, 60, 36, "MUL/DIV"),
            FPU: Bloque(self, 485, 290, 60, 28, "FPU"),
            SUMADOR_SALTO: Sumador(self, 490, 40),
            MEMORIA_DATOS: BloqueMemoria(self, 600, 140, 90, 100, "Memoria\nde datos"),
            MUX_WB: Multiplexor(self, 730, 150, 20, 80, entradas=3),
        }
        if con_registros_internos:
            for unidad, x, y, ancho, alto, nombre, abajo in REGISTROS_INTERNOS:
                self.bloques[unidad] = RegistroInterno(self, x, y, ancho, alto, nombre, abajo)
        for etapa, x in POSICION_ETAPAS.items():
            self.create_text(x, Y_ETAPAS, text=etapa, fill=TEXTO_SECUNDARIO, font=FUENTE_PEQUENA)

    def mostrar(self, activas: frozenset[str]) -> None:
        for unidad, bloque in self.bloques.items():
            bloque.activar(unidad in activas)
        for cable, unidades in self.cables:
            cable.activar(unidades <= activas)
        for cable in self.control:
            cable.activar(CONTROL in activas)
