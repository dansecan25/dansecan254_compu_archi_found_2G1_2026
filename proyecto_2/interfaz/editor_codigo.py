"""Cuadro de código con números de línea (los errores del ensamblador se reportan por línea).

Lo usan el editor del programa actual y el visor, de solo lectura, del código
de una ejecución del historial.
"""

import tkinter as tk
from tkinter import ttk

from constants.interfaz import (
    ANCHO_EDITOR,
    ANCHO_NUMEROS_LINEA,
    CAMPO,
    FONDO,
    FONDO_BARRA,
    FUENTE_CODIGO,
    TEXTO,
    TEXTO_SECUNDARIO,
)


class EditorCodigo(tk.Frame):
    def __init__(self, padre: tk.Misc, solo_lectura: bool = False):
        super().__init__(padre, bg=FONDO)
        self.solo_lectura = solo_lectura
        self.rowconfigure(0, weight=1)
        self.columnconfigure(1, weight=1)
        self.texto = tk.Text(self, width=ANCHO_EDITOR, bg=CAMPO, fg=TEXTO, insertbackground=TEXTO,
                             font=FUENTE_CODIGO, undo=not solo_lectura, wrap="none")
        self.numeros = tk.Canvas(self, width=ANCHO_NUMEROS_LINEA, bg=FONDO_BARRA, highlightthickness=0)
        vertical = ttk.Scrollbar(self, orient="vertical", command=self.texto.yview)
        horizontal = ttk.Scrollbar(self, orient="horizontal", command=self.texto.xview)

        def desplazar(*posicion):
            vertical.set(*posicion)
            self.dibujar_numeros()

        self.texto.configure(yscrollcommand=desplazar, xscrollcommand=horizontal.set)
        self.numeros.grid(row=0, column=0, sticky="ns")
        self.texto.grid(row=0, column=1, sticky="nsew")
        vertical.grid(row=0, column=2, sticky="ns")
        horizontal.grid(row=1, column=1, sticky="ew")
        self.texto.bind("<Configure>", lambda _evento: self.dibujar_numeros())
        if solo_lectura:
            self.texto.configure(state="disabled")

    def poner(self, contenido: str) -> None:
        self.texto.configure(state="normal")
        self.texto.delete("1.0", "end")
        self.texto.insert("1.0", contenido)
        if self.solo_lectura:
            self.texto.configure(state="disabled")
        self.texto.update_idletasks()
        self.dibujar_numeros()

    def contenido(self) -> str:
        return self.texto.get("1.0", "end-1c")

    def dibujar_numeros(self) -> None:
        self.numeros.delete("all")
        indice = self.texto.index("@0,0")
        while (linea := self.texto.dlineinfo(indice)) is not None:
            numero = indice.split(".")[0]
            self.numeros.create_text(ANCHO_NUMEROS_LINEA - 4, linea[1], anchor="ne", text=numero,
                                     fill=TEXTO_SECUNDARIO, font=FUENTE_CODIGO)
            indice = self.texto.index(f"{indice}+1line")
            if self.texto.compare(indice, ">=", "end"):
                break
