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

Los segmentados usan VistaSegmentado (diagrama_segmentado.py).
"""

import tkinter as tk
from functools import partial

from constants.interfaz import (
    FONDO_PANEL,
    FUENTE_MARCO,
    FUENTE_PEQUENA,
    NARANJA,
    TEXTO,
    TEXTO_SECUNDARIO,
)
from constants.procesadores import (
    REGISTRO_A,
    REGISTRO_B,
    REGISTRO_DATO_MEMORIA,
    REGISTRO_INSTRUCCION,
    REGISTRO_SALIDA_ALU,
)
from interfaz.diagrama_fsm import DiagramaFSM
from interfaz.diagrama_ruta_datos import DiagramaRutaDatos
from interfaz.componentes_graficos import LienzoEscalable
from interfaz.diagrama_segmentado import DiagramaSegmentado
from simulador.isa.punto_flotante import texto_flotante
from simulador.procesadores.base import Instantanea
from simulador.procesadores.multiciclo import Multiciclo
from simulador.procesadores.segmentado_adelantamiento import SegmentadoAdelantamiento
from simulador.procesadores.segmentado_stalls import SegmentadoStalls
from simulador.procesadores.uniciclo import Uniciclo
from utils.bits import MASCARA_32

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


class Vista(tk.Frame):
    """Base de las vistas: sus diagramas (lienzos) se achican si no cabe lo de abajo."""

    def __init__(self, padre: tk.Misc):
        super().__init__(padre, bg=FONDO_PANEL)
        self.lienzos: list[LienzoEscalable] = []

    def limitar_alto(self, alto: int) -> None:
        """Reparte entre los lienzos el alto que dejan libre los títulos y notas de la vista."""
        self.update_idletasks()   # que los tamaños pedidos estén al día antes de medir
        fijo = self.winfo_reqheight() - sum(lienzo.winfo_reqheight() for lienzo in self.lienzos)
        total = sum(lienzo.ALTO for lienzo in self.lienzos)
        for lienzo in self.lienzos:
            lienzo.limitar_alto((alto - fijo) * lienzo.ALTO / total)


class VistaUniciclo(Vista):
    def __init__(self, padre: tk.Misc):
        super().__init__(padre)
        caja = marco(self, "Diagrama del procesador uniciclo  (módulos activos resaltados)")
        caja.pack(fill="x")
        self.diagrama = DiagramaRutaDatos(caja)
        self.diagrama.pack(fill="x", padx=4, pady=4)
        self.lienzos = [self.diagrama]
        nota(caja, ("Cada instrucción se completa en un solo ciclo",
                    "Los módulos activos cambian según la instrucción")).pack(anchor="w", pady=(0, 4))

    def mostrar(self, instantanea: Instantanea | None) -> None:
        self.diagrama.mostrar(instantanea.unidades_activas if instantanea else frozenset())


class VistaMulticiclo(Vista):
    def __init__(self, padre: tk.Misc):
        super().__init__(padre)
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
        self.lienzos = [self.diagrama, self.fsm]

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
            etiqueta.config(text=_texto_temporal(valor), fg=NARANJA if unidad in activas else TEXTO)


def _texto_temporal(valor: int | None) -> str:
    """Un temporal guarda 32 bits, salvo que venga de la FPU o del banco f (64 bits)."""
    if valor is None:
        return "-"
    return f"0x{valor:08x}" if valor <= MASCARA_32 else texto_flotante(valor)


class VistaSegmentado(Vista):
    def __init__(self, padre: tk.Misc, con_adelantamiento: bool):
        super().__init__(padre)
        titulo = "con unidad de forwarding" if con_adelantamiento else "con stalls"
        caja = marco(self, f"Pipeline de 5 etapas {titulo}  (módulos activos resaltados)")
        caja.pack(fill="x")
        self.diagrama = DiagramaSegmentado(caja, con_adelantamiento)
        self.diagrama.pack(fill="x", padx=4, pady=4)
        self.lienzos = [self.diagrama]

    def mostrar(self, instantanea: Instantanea | None) -> None:
        self.diagrama.mostrar(instantanea)


VISTAS = {
    Uniciclo.nombre: VistaUniciclo,
    Multiciclo.nombre: VistaMulticiclo,
    SegmentadoStalls.nombre: partial(VistaSegmentado, con_adelantamiento=False),
    SegmentadoAdelantamiento.nombre: partial(VistaSegmentado, con_adelantamiento=True),
}


def crear_vista(padre: tk.Misc, procesador: str) -> Vista:
    return VISTAS[procesador](padre)
