"""Vista del hardware de cada procesador, dentro de su columna de la ventana.

Migrado de VistaUniciclo (Front/vista_uniciclo.py) y VistaMulticiclo
(Front/vista_multiciclo.py). Allá cada vista era una ventana aparte con sus
propios botones Step/Run/Reset que avanzaban por un log ya escrito; aquí los
controles son los de la ventana principal (los dos procesadores avanzan
juntos) y cada vista dibuja la Instantanea del ciclo. Además:
  * el tiempo se calculaba como ciclo * 2.25 ns (uniciclo) o * 1.1 ns
    (multiciclo); ahora es Instantanea.tiempo_ps, que sale de las latencias;
  * los registros temporales del multiciclo se leían del texto del log y se
    resaltaban según una tabla fija que no coincidía con el procesador (A y B
    en EX, MDR en WB); ahora se resalta el que la fase acaba de escribir.

Los segmentados (Y8) agregan su vista a VISTAS; mientras, usan VistaEtapas.
"""

import tkinter as tk

from constants.interfaz import (
    BLOQUE_ACTIVO,
    ETAPA_VACIA,
    FONDO_PANEL,
    FUENTE_CODIGO,
    FUENTE_MARCO,
    FUENTE_PEQUENA,
    NARANJA,
    TEXTO,
    TEXTO_SECUNDARIO,
)
from constants.procesadores import (
    ETAPAS,
    REGISTRO_A,
    REGISTRO_B,
    REGISTRO_DATO_MEMORIA,
    REGISTRO_INSTRUCCION,
    REGISTRO_SALIDA_ALU,
)
from interfaz.diagrama_fsm import DiagramaFSM
from interfaz.diagrama_ruta_datos import DiagramaRutaDatos
from simulador.procesadores.base import Instantanea
from simulador.procesadores.multiciclo import Multiciclo
from simulador.procesadores.uniciclo import Uniciclo

NOMBRES_INTERNOS = {
    REGISTRO_INSTRUCCION: "IR",
    REGISTRO_A: "A",
    REGISTRO_B: "B",
    REGISTRO_SALIDA_ALU: "ALUOut",
    REGISTRO_DATO_MEMORIA: "MDR",
}


def marco(padre: tk.Misc, titulo: str) -> tk.LabelFrame:
    return tk.LabelFrame(padre, text=f" {titulo} ", bg=FONDO_PANEL, fg=TEXTO_SECUNDARIO,
                         font=FUENTE_MARCO, bd=1, relief="flat")


def nota(padre: tk.Misc, lineas: tuple[str, ...]) -> tk.Label:
    return tk.Label(padre, text="\n".join(f"  • {linea}" for linea in lineas), bg=FONDO_PANEL,
                    fg=TEXTO_SECUNDARIO, font=FUENTE_PEQUENA, justify="left")


class VistaUniciclo(tk.Frame):
    def __init__(self, padre: tk.Misc):
        super().__init__(padre, bg=FONDO_PANEL)
        caja = marco(self, "Diagrama del procesador uniciclo  (módulos activos resaltados)")
        caja.pack(fill="x")
        self.diagrama = DiagramaRutaDatos(caja)
        self.diagrama.pack(fill="x", padx=4, pady=4)
        nota(caja, ("Cada instrucción se completa en un solo ciclo",
                    "Los módulos activos cambian según la instrucción")).pack(anchor="w", pady=(0, 4))

    def mostrar(self, instantanea: Instantanea | None) -> None:
        self.diagrama.mostrar(instantanea.unidades_activas if instantanea else frozenset())


class VistaMulticiclo(tk.Frame):
    def __init__(self, padre: tk.Misc):
        super().__init__(padre, bg=FONDO_PANEL)
        caja = marco(self, "Procesador multiciclo  (estado activo)")
        caja.pack(fill="x")
        self.diagrama = DiagramaRutaDatos(caja, con_registros_internos=True)
        self.diagrama.pack(fill="x", padx=4, pady=4)

        abajo = tk.Frame(self, bg=FONDO_PANEL)
        abajo.pack(fill="x", pady=(4, 0))
        caja_fsm = marco(abajo, "Estado actual de la FSM")
        caja_fsm.pack(side="left", fill="both", expand=True, padx=(0, 4))
        self.fsm = DiagramaFSM(caja_fsm)
        self.fsm.pack(fill="x", padx=4, pady=4)

        caja_internos = marco(abajo, "Temporales")
        caja_internos.pack(side="left", fill="y")
        nota(caja_internos, ("1 ciclo = 1 estado", "2 a 5 estados por",
                             "instrucción")).grid(row=len(NOMBRES_INTERNOS), column=0, columnspan=2,
                                                  sticky="w", pady=(6, 0))
        self.internos: dict[str, tk.Label] = {}
        for fila, (unidad, nombre) in enumerate(NOMBRES_INTERNOS.items()):
            tk.Label(caja_internos, text=f"{nombre}:", bg=FONDO_PANEL, fg=TEXTO_SECUNDARIO,
                     font=FUENTE_PEQUENA, width=7, anchor="e").grid(row=fila, column=0, pady=1)
            self.internos[unidad] = tk.Label(caja_internos, text="-", bg=FONDO_PANEL, fg=TEXTO,
                                             font=FUENTE_PEQUENA, width=11, anchor="w")
            self.internos[unidad].grid(row=fila, column=1, padx=(2, 6))

    def mostrar(self, instantanea: Instantanea | None) -> None:
        activas = instantanea.unidades_activas if instantanea else frozenset()
        self.diagrama.mostrar(activas)
        self.fsm.mostrar(instantanea.fsm if instantanea else None)
        valores = instantanea.registros_internos if instantanea else {}
        for unidad, etiqueta in self.internos.items():
            valor = valores.get(unidad)
            etiqueta.config(text="-" if valor is None else f"0x{valor:08x}",
                            fg=NARANJA if unidad in activas else TEXTO)


class VistaEtapas(tk.Frame):
    """Provisional para los segmentados: la instrucción en cada etapa y los bloques activos."""

    def __init__(self, padre: tk.Misc):
        super().__init__(padre, bg=FONDO_PANEL)
        caja = marco(self, "Ubicación de cada instrucción en el pipeline")
        caja.pack(fill="x")
        fila = tk.Frame(caja, bg=FONDO_PANEL)
        fila.pack(fill="x", padx=4, pady=4)
        self.etapas: dict[str, tk.Label] = {}
        for i, etapa in enumerate(ETAPAS):
            fila.columnconfigure(i, weight=1, uniform="etapa")
            tk.Label(fila, text=etapa, bg=FONDO_PANEL, fg=TEXTO_SECUNDARIO,
                     font=FUENTE_PEQUENA).grid(row=0, column=i)
            self.etapas[etapa] = tk.Label(fila, bg=ETAPA_VACIA, fg=TEXTO, font=FUENTE_CODIGO,
                                          height=2, wraplength=110)
            self.etapas[etapa].grid(row=1, column=i, sticky="ew", padx=1)
        self.unidades = tk.Label(caja, bg=FONDO_PANEL, fg=TEXTO_SECUNDARIO, font=FUENTE_PEQUENA,
                                 justify="left", wraplength=520, anchor="w")
        self.unidades.pack(fill="x", padx=4, pady=(0, 4))

    def mostrar(self, instantanea: Instantanea | None) -> None:
        etapas = instantanea.etapas if instantanea else {}
        for etapa, etiqueta in self.etapas.items():
            texto = etapas.get(etapa)
            etiqueta.config(text=texto or "", bg=BLOQUE_ACTIVO if texto else ETAPA_VACIA)
        unidades = ", ".join(sorted(instantanea.unidades_activas)) if instantanea else ""
        self.unidades.config(text=f"Bloques activos: {unidades}" if unidades else "")


VISTAS = {Uniciclo.nombre: VistaUniciclo, Multiciclo.nombre: VistaMulticiclo}


def crear_vista(padre: tk.Misc, procesador: str) -> VistaUniciclo | VistaMulticiclo | VistaEtapas:
    return VISTAS.get(procesador, VistaEtapas)(padre)
