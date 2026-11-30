"""Ruta de datos segmentada de 5 etapas para los dos procesadores segmentados.

Los mismos bloques del uniciclo (PC, memorias, control, banco de registros,
extensor, ALU, MUL/DIV, FPU, sumadores y muxes), separados por los registros
IF/ID, ID/EX, EX/MEM y MEM/WB, más la unidad de riesgos (los dos) y la de
adelantamiento con sus muxes (solo el segmentado con adelantamiento).

Arriba de cada etapa se escribe la instrucción que la ocupa. Un cable se
resalta cuando sus bloques están activos y, si lo pide, cuando la etapa que
recorre tiene una instrucción de cierta clase (un store lleva rs2 a la
memoria, una carga devuelve su dato por MEM/WB...) o hubo cierto evento.

Los muxes de adelantamiento se encienden los dos cuando hubo adelantamiento:
la instantánea no dice a cuál operando se le adelantó.
"""

import tkinter as tk

from constants.interfaz import (
    CONTROL_GUIONES,
    FUENTE_PEQUENA,
    FUENTE_PUERTO,
    RESALTADO,
    TEXTO_INACTIVO,
    TEXTO_SECUNDARIO,
)
from constants.procesadores import (
    ALU as UNIDAD_ALU,
    BANCO_REGISTROS,
    CLASES_CON_DATO_DE_MEMORIA,
    CLASES_CON_RESULTADO_DE_EX,
    CONTROL,
    EX,
    EXTENSOR_SIGNO,
    FPU,
    ID,
    IF,
    MEM,
    MEMORIA_DATOS,
    MEMORIA_INSTRUCCIONES,
    MUL_DIV,
    MUX_ADELANTO_A,
    MUX_ADELANTO_B,
    MUX_ALU,
    MUX_PC,
    MUX_WB,
    PC,
    REGISTRO_EX_MEM,
    REGISTRO_ID_EX,
    REGISTRO_IF_ID,
    REGISTRO_MEM_WB,
    REGISTRO_QUE_LEE,
    SUMADOR_PC,
    SUMADOR_SALTO,
    UNIDAD_ADELANTAMIENTO,
    UNIDAD_RIESGOS,
    WB,
)
from interfaz.componentes_graficos import (
    ALU,
    Bloque,
    BloqueBancoRegistros,
    BloqueMemoria,
    Cable,
    LienzoEscalable,
    Multiplexor,
    RegistroSegmentacion,
    Sumador,
)
from simulador.procesadores.base import Instantanea

CUALQUIERA = None                       # requisito de etapa: basta con que esté ocupada
CLASES_STORE = ("store", "amo")         # llevan rs2 hasta la memoria de datos
EVENTO = "evento"

# Cables: (puntos, bloques que deben estar activos, requisito).
# El requisito es None, (etapa, clases o CUALQUIERA) o (EVENTO, nombre).
CABLES = (
    # IF: PC -> memoria de instrucciones -> IF/ID; PC + 4 vuelve al mux del PC
    (((30, 205), (40, 205)), {MUX_PC, PC}, None),
    (((74, 205), (90, 205)), {PC, MEMORIA_INSTRUCCIONES}, None),
    (((166, 205), (178, 205)), {MEMORIA_INSTRUCCIONES}, None),
    (((80, 205), (80, 80), (100, 80)), {PC, SUMADOR_PC}, None),
    (((88, 95), (101, 95)), {SUMADOR_PC}, None),
    (((130, 87), (145, 87), (145, 58), (6, 58), (6, 195), (12, 195)), {SUMADOR_PC, MUX_PC}, None),
    (((80, 80), (80, 46), (178, 46)), {PC}, None),
    # ID: el PC sigue; los campos de la instrucción van a control, banco, extensor y riesgos
    (((190, 46), (410, 46)), set(), (ID, CUALQUIERA)),
    (((190, 205), (215, 205), (215, 77), (205, 77)), {CONTROL}, None),
    (((190, 205), (215, 205), (215, 175), (255, 175)), {BANCO_REGISTROS}, (ID, CUALQUIERA)),
    (((190, 205), (215, 205), (215, 195), (255, 195)), {BANCO_REGISTROS}, (ID, CUALQUIERA)),
    (((190, 205), (215, 205), (215, 316), (270, 316)), set(), (ID, CUALQUIERA)),
    (((215, 125), (345, 125), (345, 94)), {UNIDAD_RIESGOS}, (ID, CUALQUIERA)),
    (((355, 175), (410, 175)), {BANCO_REGISTROS}, (ID, CUALQUIERA)),
    (((355, 195), (410, 195)), {BANCO_REGISTROS}, (ID, CUALQUIERA)),
    (((340, 316), (410, 316)), set(), (ID, CUALQUIERA)),
    (((416, 77), (390, 77)), {UNIDAD_RIESGOS}, (EX, CUALQUIERA)),
    # EX: operandos -> (adelantamiento) -> ALU, MUL/DIV o FPU; salto = PC + inmediato
    (((422, 175), (505, 175), (505, 166), (525, 166)), {UNIDAD_ALU}, None),
    (((422, 195), (442, 195), (442, 220), (490, 220)), {MUX_ALU}, None),
    (((422, 316), (480, 316), (480, 235), (490, 235)), {EXTENSOR_SIGNO, MUX_ALU}, None),
    (((506, 228), (515, 228), (515, 214), (525, 214)), {MUX_ALU, UNIDAD_ALU}, None),
    (((505, 175), (505, 252), (525, 252)), {MUL_DIV}, None),
    (((475, 220), (475, 268), (525, 268)), {MUL_DIV}, None),
    (((505, 175), (505, 292), (525, 292)), {FPU}, None),
    (((475, 220), (475, 304), (525, 304)), {FPU}, None),
    (((585, 190), (665, 190)), {UNIDAD_ALU}, None),
    (((585, 260), (605, 260), (605, 190), (665, 190)), {MUL_DIV}, None),
    (((585, 298), (605, 298), (605, 190), (665, 190)), {FPU}, None),
    (((442, 220), (475, 220), (475, 335), (665, 335)), set(), (EX, CLASES_STORE)),
    (((422, 46), (540, 46), (540, 62), (550, 62)), {SUMADOR_SALTO}, None),
    (((422, 316), (430, 316), (430, 78), (550, 78)), {SUMADOR_SALTO}, None),
    (((580, 70), (600, 70), (600, 36), (2, 36), (2, 215), (12, 215)), {SUMADOR_SALTO, MUX_PC},
     (EVENTO, "flush")),
    # MEM: dirección y dato a la memoria; el resultado de EX pasa de largo
    (((677, 190), (690, 190)), {MEMORIA_DATOS}, None),
    (((677, 335), (684, 335), (684, 240), (690, 240)), {MEMORIA_DATOS}, (MEM, CLASES_STORE)),
    (((677, 190), (682, 190), (682, 140), (790, 140)), set(), (MEM, CLASES_CON_RESULTADO_DE_EX)),
    (((770, 210), (790, 210)), {MEMORIA_DATOS}, (MEM, CLASES_CON_DATO_DE_MEMORIA)),
    # WB: el mux elige resultado de EX o dato leído y lo escribe en el banco (WR y WD)
    (((802, 140), (815, 140), (815, 173), (825, 173)), {MUX_WB}, (WB, CLASES_CON_RESULTADO_DE_EX)),
    (((802, 210), (815, 210), (815, 196), (825, 196)), {MUX_WB}, (WB, CLASES_CON_DATO_DE_MEMORIA)),
    (((843, 185), (860, 185), (860, 372), (240, 372), (240, 255), (255, 255)), {MUX_WB, BANCO_REGISTROS}, None),
    (((802, 355), (234, 355), (234, 235), (255, 235)), {MUX_WB, BANCO_REGISTROS}, None),
)

# Solo con adelantamiento: de EX/MEM y de MEM/WB de vuelta a los muxes de los operandos.
CABLES_ADELANTAMIENTO = (
    (((682, 190), (682, 148), (446, 148), (446, 165), (450, 165)), {UNIDAD_ADELANTAMIENTO}, (MEM, CUALQUIERA)),
    (((446, 165), (446, 210), (450, 210)), {UNIDAD_ADELANTAMIENTO}, (MEM, CUALQUIERA)),
    (((438, 372), (438, 185), (450, 185)), {UNIDAD_ADELANTAMIENTO}, (WB, CUALQUIERA)),
    (((438, 185), (438, 230), (450, 230)), {UNIDAD_ADELANTAMIENTO}, (WB, CUALQUIERA)),
    (((665, 109), (530, 109)), {UNIDAD_ADELANTAMIENTO}, (MEM, CUALQUIERA)),
    (((790, 117), (530, 117)), {UNIDAD_ADELANTAMIENTO}, (WB, CUALQUIERA)),
)

# Señales de control (punteadas): (puntos, bloque que las enciende, evento que hace falta).
SENALES = (
    (((245, 94), (245, 108), (410, 108)), CONTROL, None),
    (((300, 77), (292, 77), (292, 135), (57, 135), (57, 180)), UNIDAD_RIESGOS, "stall"),
    (((292, 135), (190, 135)), UNIDAD_RIESGOS, "stall"),
)
SENALES_ADELANTAMIENTO = (
    (((458, 123), (458, 159)), UNIDAD_ADELANTAMIENTO, None),
    (((470, 123), (470, 206), (462, 206)), UNIDAD_ADELANTAMIENTO, None),
)

# Registros de segmentación: (bloque, x, nombre).
REGISTROS = (
    (REGISTRO_IF_ID, 178, "IF\n/\nID"),
    (REGISTRO_ID_EX, 410, "ID\n/\nEX"),
    (REGISTRO_EX_MEM, 665, "EX\n/\nMEM"),
    (REGISTRO_MEM_WB, 790, "MEM\n/\nWB"),
)
Y_REGISTRO, ANCHO_REGISTRO, ALTO_REGISTRO = 40, 12, 340

# Columnas de cada etapa (x inicial, x final) para rotularlas arriba.
COLUMNAS = {IF: (0, 178), ID: (190, 410), EX: (422, 665), MEM: (677, 790), WB: (802, 880)}
Y_NOMBRE_ETAPA, Y_INSTRUCCION = 9, 24
PX_POR_CARACTER = 6          # Courier 8 a escala 1, para recortar el texto a su columna
Y_EVENTOS = 391

TEXTOS_EVENTO = {
    "stall": "stall: ID espera y EX recibe una burbuja",
    "flush": "flush: salto tomado, se descartan IF e ID",
    "adelantamiento": "forwarding: el dato llega a EX sin esperar a WB",
}


class RegistroEtapa(RegistroSegmentacion):
    """Registro de segmentación angosto: su nombre va en letra chica también al activarse."""

    def activar(self, activo: bool) -> None:
        super().activar(activo)
        self.canvas.itemconfig(self.id_texto, font=FUENTE_PUERTO)


class DiagramaSegmentado(LienzoEscalable):
    ANCHO = 880
    ALTO = 400

    def __init__(self, padre: tk.Misc, con_adelantamiento: bool):
        super().__init__(padre)
        cables = CABLES + (CABLES_ADELANTAMIENTO if con_adelantamiento else ())
        senales = SENALES + (SENALES_ADELANTAMIENTO if con_adelantamiento else ())
        self.cables = [(Cable(self, list(puntos)), frozenset(unidades), requisito)
                       for puntos, unidades, requisito in cables]
        self.senales = [(Cable(self, list(puntos), guiones=CONTROL_GUIONES), unidad, evento)
                        for puntos, unidad, evento in senales]
        self.create_text(84, 95, text="4", fill=TEXTO_SECUNDARIO, font=FUENTE_PEQUENA)

        self.bloques = {
            MUX_PC: Multiplexor(self, 12, 175, 18, 60),
            PC: Bloque(self, 40, 180, 34, 50, "PC"),
            MEMORIA_INSTRUCCIONES: BloqueMemoria(self, 90, 160, 76, 90, "Memoria\nde instr."),
            SUMADOR_PC: Sumador(self, 100, 72, 30),
            CONTROL: Bloque(self, 205, 60, 80, 34, "Control\n(decodif.)"),
            UNIDAD_RIESGOS: Bloque(self, 300, 60, 90, 34, "Unidad de\nhazards"),
            BANCO_REGISTROS: BloqueBancoRegistros(self, 255, 150),
            EXTENSOR_SIGNO: Bloque(self, 270, 300, 70, 32, "Extensor\nde signo"),
            MUX_ALU: Multiplexor(self, 490, 206, 16, 44),
            UNIDAD_ALU: ALU(self, 525, 150),
            MUL_DIV: Bloque(self, 525, 245, 60, 30, "MUL/DIV"),
            FPU: Bloque(self, 525, 285, 60, 26, "FPU"),
            SUMADOR_SALTO: Sumador(self, 550, 55, 30),
            MEMORIA_DATOS: BloqueMemoria(self, 690, 160, 80, 100, "Memoria\nde datos"),
            MUX_WB: Multiplexor(self, 825, 150, 18, 70),
        }
        if con_adelantamiento:
            self.bloques.update({
                MUX_ADELANTO_A: Multiplexor(self, 450, 155, 16, 40, entradas=3),
                MUX_ADELANTO_B: Multiplexor(self, 450, 200, 16, 40, entradas=3),
                UNIDAD_ADELANTAMIENTO: Bloque(self, 440, 95, 90, 28, "Unidad de\nforwarding"),
            })
        for unidad, x, nombre in REGISTROS:
            self.bloques[unidad] = RegistroEtapa(self, x, Y_REGISTRO, ANCHO_REGISTRO, ALTO_REGISTRO, nombre)
            self.bloques[unidad].activar(False)

        self.instrucciones = {}
        for etapa, (inicio, fin) in COLUMNAS.items():
            centro = (inicio + fin) // 2
            self.create_text(centro, Y_NOMBRE_ETAPA, text=etapa, fill=TEXTO_SECUNDARIO, font=FUENTE_PEQUENA)
            self.instrucciones[etapa] = self.create_text(centro, Y_INSTRUCCION, text="",
                                                         fill=RESALTADO, font=FUENTE_PEQUENA)
        self.eventos = self.create_text(4, Y_EVENTOS, text="", anchor="w", fill=TEXTO_SECUNDARIO,
                                        font=FUENTE_PEQUENA)

    def mostrar(self, instantanea: Instantanea | None) -> None:
        textos = instantanea.etapas if instantanea else {}
        clases = instantanea.clases if instantanea else {}
        eventos = instantanea.eventos if instantanea else ()
        activas = set(instantanea.unidades_activas) if instantanea else set()
        activas.update(registro for etapa, registro in REGISTRO_QUE_LEE.items() if clases.get(etapa))
        if UNIDAD_ADELANTAMIENTO in activas:
            activas.update((MUX_ADELANTO_A, MUX_ADELANTO_B))

        for unidad, bloque in self.bloques.items():
            bloque.activar(unidad in activas)
        for cable, unidades, requisito in self.cables:
            cable.activar(unidades <= activas and _cumple(requisito, clases, eventos))
        for cable, unidad, evento in self.senales:
            cable.activar(unidad in activas and (evento is None or evento in eventos))
        for etapa, (inicio, fin) in COLUMNAS.items():
            self.itemconfig(self.instrucciones[etapa], text=_recortar(textos.get(etapa), fin - inicio))
        avisos = [texto for evento, texto in TEXTOS_EVENTO.items() if evento in eventos]
        self.itemconfig(self.eventos, text="   ·   ".join(avisos),
                        fill=RESALTADO if avisos else TEXTO_INACTIVO)


def _cumple(requisito: tuple | None, clases: dict[str, str | None], eventos: tuple[str, ...]) -> bool:
    if requisito is None:
        return True
    tipo, valor = requisito
    if tipo == EVENTO:
        return valor in eventos
    clase = clases.get(tipo)
    return clase is not None and (valor is CUALQUIERA or clase in valor)


def _recortar(texto: str | None, ancho: int) -> str:
    if not texto:
        return "—"
    caracteres = ancho // PX_POR_CARACTER
    return texto if len(texto) <= caracteres else texto[:caracteres - 1] + "…"

