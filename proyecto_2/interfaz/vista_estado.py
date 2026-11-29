"""Registros y memoria (especificación 11d y 11e, tarea D8).

Migrado de _build_regs/_build_mem de Front/vista_uniciclo.py. Corrige:
  * solo mostraba x0-x31 por número, sin nombre ABI ni registros f;
  * los valores salían de buscar "= valor → xN" en el log, así que una
    escritura con otro formato (p. ej. lw) no aparecía;
  * la memoria se listaba por celda (addr*4), no por dirección de byte.

Solo se actualiza lo que cambió: la memoria puede tener miles de palabras
(la pila empieza al final) y redibujarla entera en cada ciclo volvería
lenta la ejecución a ritmo.
"""

import sys
import tkinter as tk
from array import array
from tkinter import ttk

from constants.interfaz import FONDO_PANEL, FUENTE_PEQUENA, TEXTO, TEXTO_SECUNDARIO, VERDE
from constants.registros import BANCO_ENTERO, BANCO_FLOTANTE, NOMBRES_ABI_ENTEROS, NOMBRES_ABI_FLOTANTES
from simulador.nucleo.memoria import Memoria
from utils.bits import alinear, con_signo

TIPO_PALABRA = "I"   # entero sin signo de 32 bits en array
BYTES_PALABRA = 4


class _TablaIncremental(ttk.Treeview):
    """Treeview cuyas filas se identifican por una clave y se reescriben solo si cambian."""

    def __init__(self, padre: tk.Misc, columnas: tuple[tuple[str, int], ...]):
        super().__init__(padre, columns=[nombre for nombre, _ in columnas], show="headings",
                         selectmode="browse")
        for nombre, ancho in columnas:
            self.heading(nombre, text=nombre)
            self.column(nombre, width=ancho, anchor="e", stretch=False)
        self._valores: dict[str, tuple] = {}

    def _poner(self, clave: str, valores: tuple) -> None:
        anterior = self._valores.get(clave)
        if anterior == valores:
            return
        if anterior is None:
            self.insert("", "end", iid=clave, values=valores)
        else:
            self.item(clave, values=valores)
        self._valores[clave] = valores

    def limpiar(self) -> None:
        self.delete(*self.get_children())
        self._valores.clear()


class RejillaRegistros(tk.Frame):
    """Un banco de 32 registros en columnas, como en las vistas del proyecto anterior.

    Los registros distintos de cero se pintan en verde.
    """
    FILAS = 8   # 4 columnas: los 32 caben sin barra de desplazamiento

    def __init__(self, padre: tk.Misc, banco: str, nombres_abi: tuple[str, ...], formato):
        super().__init__(padre, bg=FONDO_PANEL)
        self.formato = formato
        self._valores: list[int | None] = [None] * len(nombres_abi)
        self._etiquetas: list[tk.Label] = []
        for i, abi in enumerate(nombres_abi):
            columna, fila = divmod(i, self.FILAS)
            tk.Label(self, text=f"{banco}{i:02d} {abi:>4}=", bg=FONDO_PANEL, fg=TEXTO_SECUNDARIO,
                     font=FUENTE_PEQUENA, anchor="e").grid(row=fila, column=2 * columna, sticky="e")
            valor = tk.Label(self, text="", bg=FONDO_PANEL, fg=TEXTO, font=FUENTE_PEQUENA, anchor="w")
            valor.grid(row=fila, column=2 * columna + 1, sticky="w", padx=(2, 12))
            self._etiquetas.append(valor)

    def mostrar(self, valores: list[int]) -> None:
        for i, valor in enumerate(valores):
            if self._valores[i] != valor:
                self._valores[i] = valor
                self._etiquetas[i].config(text=self.formato(valor), fg=VERDE if valor else TEXTO)

    def limpiar(self) -> None:
        self._valores = [None] * len(self._valores)
        for etiqueta in self._etiquetas:
            etiqueta.config(text="", fg=TEXTO)


def rejilla_enteros(padre: tk.Misc) -> RejillaRegistros:
    return RejillaRegistros(padre, BANCO_ENTERO, NOMBRES_ABI_ENTEROS, lambda v: str(con_signo(v)))


def rejilla_flotantes(padre: tk.Misc) -> RejillaRegistros:
    # Patrón de bits de 64; la interpretación como float/double llega con F/D (Y3).
    return RejillaRegistros(padre, BANCO_FLOTANTE, NOMBRES_ABI_FLOTANTES, lambda v: f"0x{v:016x}")


class TablaMemoria(_TablaIncremental):
    """Palabras de 32 bits desde la dirección 0 hasta la última celda escrita."""

    def __init__(self, padre: tk.Misc):
        super().__init__(padre, (("Dirección", 90), ("Hex", 95), ("Decimal", 105)))
        self._memoria: Memoria | None = None
        self._copia = array(TIPO_PALABRA)   # lo último dibujado, para comparar en bloque

    def limpiar(self) -> None:
        super().limpiar()
        self._copia = array(TIPO_PALABRA)

    def mostrar(self, memoria: Memoria) -> None:
        if memoria is not self._memoria:   # programa nuevo o reiniciado
            self.limpiar()
            self._memoria = memoria
        fin = min(alinear(memoria.ultima_direccion + 1, BYTES_PALABRA), memoria.tamano)
        actual = array(TIPO_PALABRA, bytes(memoria.datos[:fin]))
        if sys.byteorder != "little":   # la memoria RISC-V es little-endian
            actual.byteswap()
        if actual == self._copia:       # comparación en C: lo común es que nada cambie
            return
        previa = self._copia
        for i, valor in enumerate(actual):
            if i >= len(previa) or previa[i] != valor:
                direccion = i * BYTES_PALABRA
                self._poner(str(direccion), (f"0x{direccion:08x}", f"0x{valor:08x}", con_signo(valor)))
        self._copia = actual
