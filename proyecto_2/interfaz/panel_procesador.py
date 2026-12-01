"""Una de las dos columnas de la ventana: un procesador y todo lo que se ve de él.

Sigue la disposición de las vistas del proyecto anterior: barra de estado
(ciclo, PC, tiempo, instrucción), el diagrama del procesador, y registros y
memoria. Muestra los elementos del punto 11 de la especificación y las
métricas del punto 6.
"""

import tkinter as tk
from tkinter import ttk

from constants.interfaz import (
    FONDO,
    FONDO_BARRA,
    FONDO_PANEL,
    FUENTE_PEQUENA,
    FUENTE_TITULO,
    FUENTE_VALOR,
    MARGENES_PANEL,
    NOMBRES_EVENTO,
    PS_POR_NS,
    RESALTADO,
    TEXTO_SECUNDARIO,
)
from interfaz.vista_estado import TablaMemoria, rejilla_enteros, rejilla_flotantes
from interfaz.vistas import crear_vista
from simulador.procesadores.base import Instantanea, Procesador

ESTADO = (("Ciclo", 6), ("PC", 10), ("Tiempo", 11), ("Instrucción", 20))
METRICAS = ("Ciclos", "Instrucciones", "CPI", "Tiempo total", "Stalls", "Flushes", "Forwardings")
COLUMNAS_METRICAS = 4


def _ns(ps: int) -> str:
    return f"{ps / PS_POR_NS:,.2f} ns"


def _instruccion(instantanea: Instantanea | None) -> str:
    """La instrucción del ciclo; en un segmentado hay varias y se ven en su vista."""
    textos = {texto for texto in instantanea.etapas.values() if texto} if instantanea else set()
    return textos.pop() if len(textos) == 1 else ""


class PanelProcesador(tk.Frame):
    def __init__(self, padre: tk.Misc, nombres: list[str], inicial: str):
        super().__init__(padre, bg=FONDO, padx=4, pady=4)
        self.columnconfigure(0, weight=1)

        cabecera = tk.Frame(self, bg=FONDO)
        cabecera.grid(row=0, column=0, sticky="ew", pady=(0, 3))
        self.nombre = tk.StringVar(value=inicial)
        self.selector = ttk.Combobox(cabecera, textvariable=self.nombre, values=nombres,
                                     state="readonly", width=22, font=FUENTE_TITULO)
        self.selector.pack(side="left")
        self.periodo = tk.Label(cabecera, bg=FONDO, fg=TEXTO_SECUNDARIO, font=FUENTE_PEQUENA)
        self.periodo.pack(side="left", padx=10)

        barra = tk.Frame(self, bg=FONDO_BARRA, pady=3)
        barra.grid(row=1, column=0, sticky="ew")
        self._estado = {titulo: self._dato(barra, titulo, ancho) for titulo, ancho in ESTADO}

        self.lugar_vista = tk.Frame(self, bg=FONDO)
        self.lugar_vista.grid(row=2, column=0, sticky="ew", pady=4)
        self.vista = crear_vista(self.lugar_vista, inicial)
        self.vista.pack(fill="x")

        self.eventos = tk.Label(self, bg=FONDO, fg=RESALTADO, font=FUENTE_PEQUENA, anchor="w")
        self.eventos.grid(row=3, column=0, sticky="ew")
        self._metricas = self._crear_metricas(4)
        self._crear_pestanas(5)
        self.rowconfigure(5, weight=1)
        # El diagrama se achica para que métricas y registros siempre quepan completos.
        self.bind("<Configure>", lambda _evento: self._limitar_vista())

    @staticmethod
    def _dato(barra: tk.Frame, titulo: str, ancho: int) -> tk.Label:
        marco = tk.Frame(barra, bg=FONDO_BARRA)
        marco.pack(side="left", padx=4)
        tk.Label(marco, text=f"{titulo}:", bg=FONDO_BARRA, fg=TEXTO_SECUNDARIO,
                 font=FUENTE_PEQUENA).pack(side="left")
        valor = tk.Label(marco, text="-", bg=FONDO_BARRA, fg=RESALTADO, font=FUENTE_VALOR,
                         width=ancho, anchor="w")
        valor.pack(side="left")
        return valor

    def _crear_metricas(self, fila: int) -> dict[str, tk.Label]:
        marco = tk.LabelFrame(self, text=" Métricas ", bg=FONDO_PANEL, fg=TEXTO_SECUNDARIO,
                              font=FUENTE_PEQUENA, bd=1, relief="flat")
        marco.grid(row=fila, column=0, sticky="ew", pady=(2, 4))
        valores = {}
        for i, titulo in enumerate(METRICAS):
            f, c = divmod(i, COLUMNAS_METRICAS)
            tk.Label(marco, text=f"{titulo}:", bg=FONDO_PANEL, fg=TEXTO_SECUNDARIO,
                     font=FUENTE_PEQUENA).grid(row=f, column=2 * c, sticky="e", padx=(6, 0))
            valores[titulo] = tk.Label(marco, text="-", bg=FONDO_PANEL, fg=RESALTADO, font=FUENTE_VALOR)
            valores[titulo].grid(row=f, column=2 * c + 1, sticky="w", padx=(2, 8))
        return valores

    def _limitar_vista(self) -> None:
        ocupado = sum(hijo.winfo_reqheight() for hijo in self.grid_slaves()
                      if hijo not in (self.lugar_vista, self.pestanas))
        libre = (self.winfo_height() - ocupado - self.pestanas.winfo_reqheight()
                 - MARGENES_PANEL)
        self.vista.limitar_alto(libre)

    def _crear_pestanas(self, fila: int) -> None:
        self.pestanas = pestanas = ttk.Notebook(self)
        pestanas.grid(row=fila, column=0, sticky="nsew")
        self.enteros = rejilla_enteros(pestanas)
        self.flotantes = rejilla_flotantes(pestanas)
        marco = tk.Frame(pestanas, bg=FONDO_PANEL)
        self.memoria = TablaMemoria(marco)
        barra = ttk.Scrollbar(marco, orient="vertical", command=self.memoria.yview)
        self.memoria.configure(yscrollcommand=barra.set)
        self.memoria.pack(side="left", fill="both", expand=True)
        barra.pack(side="right", fill="y")
        pestanas.add(self.enteros, text="Registros")
        pestanas.add(self.flotantes, text="Flotantes")
        pestanas.add(marco, text="Memoria")

    # --- Actualización ------------------------------------------------------

    def cambiar_vista(self) -> None:
        """El selector cambió de procesador: su diagrama es otro."""
        self.vista.destroy()
        self.vista = crear_vista(self.lugar_vista, self.nombre.get())
        self.vista.pack(fill="x")
        self.after_idle(self._limitar_vista)

    def mostrar(self, cpu: Procesador, instantanea: Instantanea | None) -> None:
        """Instantanea None = recién cargado, antes del primer ciclo."""
        m = cpu.metricas
        self.periodo.config(text=f"periodo de reloj: {cpu.periodo_ps} ps")
        self._estado["Ciclo"].config(text=str(m.ciclos))
        self._estado["PC"].config(text=f"0x{cpu.pc:08x}")
        self._estado["Tiempo"].config(text=_ns(m.tiempo_ps))
        texto = _instruccion(instantanea)
        self._estado["Instrucción"].config(
            text="(fin del programa)" if cpu.terminado else texto or "(sin ejecutar)")
        self.vista.mostrar(instantanea)
        eventos = instantanea.eventos if instantanea else ()
        self.eventos.config(text=" · ".join(NOMBRES_EVENTO[evento] for evento in eventos))

        valores = (m.ciclos, m.instrucciones, f"{m.cpi:.2f}", _ns(m.tiempo_ps),
                   m.stalls, m.flushes, m.adelantamientos)
        for titulo, valor in zip(METRICAS, valores):
            self._metricas[titulo].config(text=str(valor))

        self.enteros.mostrar(cpu.regs.enteros)
        self.flotantes.mostrar(cpu.regs.flotantes)
        self.memoria.mostrar(cpu.memoria)

    def limpiar(self) -> None:
        self.periodo.config(text="")
        for etiqueta in (*self._estado.values(), *self._metricas.values()):
            etiqueta.config(text="-")
        self.vista.mostrar(None)
        self.eventos.config(text="")
        self.enteros.limpiar()
        self.flotantes.limpiar()
        self.memoria.limpiar()
