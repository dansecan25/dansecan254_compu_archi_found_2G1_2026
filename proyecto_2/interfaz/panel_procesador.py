"""Una de las dos columnas de la ventana: un procesador y todo lo que se ve de él.

Muestra los elementos del punto 11 de la especificación (ciclo, tiempo, PC,
registros, memoria, instrucción en cada etapa) y las métricas del punto 6.
El espacio del diagrama lo ocupará la vista de cada modelo (D5, D6, Y8);
mientras tanto se listan los bloques activos del ciclo.
"""

import tkinter as tk
from tkinter import ttk

from constants.interfaz import (
    BLOQUE_ACTIVO,
    ETAPA_VACIA,
    FONDO,
    FUENTE_CODIGO,
    FUENTE_NORMAL,
    FUENTE_TITULO,
    PS_POR_NS,
    RESALTADO,
    TEXTO,
    TEXTO_SECUNDARIO,
)
from constants.procesadores import ETAPAS
from interfaz.vista_estado import TablaMemoria, TablaRegistros
from simulador.procesadores.base import Instantanea, Procesador

METRICAS = ("Ciclos", "Instrucciones", "CPI", "Tiempo total", "Stalls", "Flushes", "Adelantamientos")


def _ns(ps: int) -> str:
    return f"{ps / PS_POR_NS:,.1f} ns"


def _etiqueta(padre: tk.Misc, texto: str = "", **opciones) -> tk.Label:
    opciones = {"bg": FONDO, "fg": TEXTO, "font": FUENTE_NORMAL, "anchor": "w", **opciones}
    return tk.Label(padre, text=texto, **opciones)


class PanelProcesador(tk.Frame):
    def __init__(self, padre: tk.Misc, nombres: list[str], inicial: str):
        super().__init__(padre, bg=FONDO, padx=6, pady=6)
        self.columnconfigure(0, weight=1)

        cabecera = tk.Frame(self, bg=FONDO)
        cabecera.grid(row=0, column=0, sticky="ew")
        self.nombre = tk.StringVar(value=inicial)
        self.selector = ttk.Combobox(cabecera, textvariable=self.nombre, values=nombres,
                                     state="readonly", width=24, font=FUENTE_TITULO)
        self.selector.pack(side="left")
        self.periodo = _etiqueta(cabecera, fg=TEXTO_SECUNDARIO)
        self.periodo.pack(side="left", padx=10)

        self._estado = self._fila_de_valores(1, ("Ciclo", "Tiempo", "PC"))
        self._crear_etapas(2)
        self.unidades = _etiqueta(self, fg=TEXTO_SECUNDARIO, justify="left", wraplength=520)
        self.unidades.grid(row=3, column=0, sticky="ew", pady=(4, 0))
        self.internos = _etiqueta(self, fg=TEXTO_SECUNDARIO, font=FUENTE_CODIGO)
        self.internos.grid(row=4, column=0, sticky="ew")
        self.eventos = _etiqueta(self, fg=RESALTADO)
        self.eventos.grid(row=5, column=0, sticky="ew")
        self._metricas = self._fila_de_valores(6, METRICAS, columnas=4)
        self._crear_tablas(7)
        self.rowconfigure(7, weight=1)

    def _fila_de_valores(self, fila: int, titulos: tuple[str, ...], columnas: int = 0) -> dict[str, tk.Label]:
        marco = tk.Frame(self, bg=FONDO)
        marco.grid(row=fila, column=0, sticky="ew", pady=4)
        columnas = columnas or len(titulos)
        valores = {}
        for i, titulo in enumerate(titulos):
            f, c = divmod(i, columnas)
            _etiqueta(marco, f"{titulo}:", fg=TEXTO_SECUNDARIO).grid(row=f, column=2 * c, sticky="w")
            valores[titulo] = _etiqueta(marco, "-", font=FUENTE_CODIGO)
            valores[titulo].grid(row=f, column=2 * c + 1, sticky="w", padx=(2, 14))
        return valores

    def _crear_etapas(self, fila: int) -> None:
        marco = tk.Frame(self, bg=FONDO)
        marco.grid(row=fila, column=0, sticky="ew")
        self._etapas = {}
        for i, etapa in enumerate(ETAPAS):
            marco.columnconfigure(i, weight=1, uniform="etapa")
            _etiqueta(marco, etapa, anchor="center", fg=TEXTO_SECUNDARIO).grid(row=0, column=i)
            self._etapas[etapa] = _etiqueta(marco, "", bg=ETAPA_VACIA, anchor="center",
                                            font=FUENTE_CODIGO, height=2, wraplength=110)
            self._etapas[etapa].grid(row=1, column=i, sticky="ew", padx=1)

    def _crear_tablas(self, fila: int) -> None:
        pestanas = ttk.Notebook(self)
        pestanas.grid(row=fila, column=0, sticky="nsew", pady=(6, 0))
        self.registros = self._con_barra(pestanas, TablaRegistros)
        self.memoria = self._con_barra(pestanas, TablaMemoria)
        pestanas.add(self.registros.master, text="Registros")
        pestanas.add(self.memoria.master, text="Memoria")

    @staticmethod
    def _con_barra(padre: tk.Misc, tabla: type) -> TablaRegistros | TablaMemoria:
        marco = tk.Frame(padre, bg=FONDO)
        widget = tabla(marco)
        barra = ttk.Scrollbar(marco, orient="vertical", command=widget.yview)
        widget.configure(yscrollcommand=barra.set)
        widget.pack(side="left", fill="both", expand=True)
        barra.pack(side="right", fill="y")
        return widget

    # --- Actualización ------------------------------------------------------

    def mostrar(self, cpu: Procesador, instantanea: Instantanea | None) -> None:
        """Instantanea None = recién cargado, antes del primer ciclo."""
        m = cpu.metricas
        self.periodo.config(text=f"periodo {cpu.periodo_ps} ps")
        self._estado["Ciclo"].config(text=str(m.ciclos))
        self._estado["Tiempo"].config(text=_ns(m.tiempo_ps))
        self._estado["PC"].config(text=f"0x{cpu.pc:08x}" + ("  (terminado)" if cpu.terminado else ""))

        etapas = instantanea.etapas if instantanea else {}
        for etapa, etiqueta in self._etapas.items():
            texto = etapas.get(etapa)
            etiqueta.config(text=texto or "", bg=BLOQUE_ACTIVO if texto else ETAPA_VACIA)
        unidades = ", ".join(sorted(instantanea.unidades_activas)) if instantanea else ""
        self.unidades.config(text=f"Bloques activos: {unidades}" if unidades else "")
        internos = instantanea.registros_internos if instantanea else {}
        self.internos.config(text="  ".join(f"{n.removeprefix('registro_')}=0x{v:x}"
                                            for n, v in internos.items()))
        self.eventos.config(text=" · ".join(instantanea.eventos) if instantanea else "")

        valores = (m.ciclos, m.instrucciones, f"{m.cpi:.2f}", _ns(m.tiempo_ps),
                   m.stalls, m.flushes, m.adelantamientos)
        for titulo, valor in zip(METRICAS, valores):
            self._metricas[titulo].config(text=str(valor))

        self.registros.mostrar(cpu.regs.enteros, cpu.regs.flotantes)
        self.memoria.mostrar(cpu.memoria)

    def limpiar(self) -> None:
        self.periodo.config(text="")
        for etiqueta in (*self._estado.values(), *self._metricas.values()):
            etiqueta.config(text="-")
        for etiqueta in self._etapas.values():
            etiqueta.config(text="", bg=ETAPA_VACIA)
        for etiqueta in (self.unidades, self.internos, self.eventos):
            etiqueta.config(text="")
        self.registros.limpiar()
        self.memoria.limpiar()
