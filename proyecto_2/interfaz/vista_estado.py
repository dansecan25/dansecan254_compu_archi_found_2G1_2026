"""Tablas de registros y de memoria (especificación 11d y 11e, tarea D8).

Solo actualizan las filas que cambiaron: la memoria puede tener miles de
palabras (la pila empieza al final) y redibujarla entera en cada ciclo
volvería lenta la ejecución a ritmo.
"""

import tkinter as tk
from tkinter import ttk

from constants.registros import BANCO_ENTERO, BANCO_FLOTANTE, NOMBRES_ABI_ENTEROS, NOMBRES_ABI_FLOTANTES
from simulador.nucleo.memoria import Memoria
from utils.bits import con_signo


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


class TablaRegistros(_TablaIncremental):
    def __init__(self, padre: tk.Misc):
        super().__init__(padre, (("Registro", 70), ("ABI", 50), ("Hex", 95), ("Decimal", 105)))

    def mostrar(self, enteros: list[int], flotantes: list[int]) -> None:
        for i, valor in enumerate(enteros):
            self._poner(f"{BANCO_ENTERO}{i}", (f"{BANCO_ENTERO}{i}", NOMBRES_ABI_ENTEROS[i],
                                               f"0x{valor:08x}", con_signo(valor)))
        for i, valor in enumerate(flotantes):
            # Patrón de bits de 64; la interpretación como float/double llega con F/D (Y3).
            self._poner(f"{BANCO_FLOTANTE}{i}", (f"{BANCO_FLOTANTE}{i}", NOMBRES_ABI_FLOTANTES[i],
                                                 f"0x{valor:016x}", ""))


class TablaMemoria(_TablaIncremental):
    """Palabras de 32 bits desde la dirección 0 hasta la última celda escrita."""

    def __init__(self, padre: tk.Misc):
        super().__init__(padre, (("Dirección", 90), ("Hex", 95), ("Decimal", 105)))
        self._memoria: Memoria | None = None
        self._crudos: dict[int, int] = {}   # para no formatear miles de filas sin cambios

    def limpiar(self) -> None:
        super().limpiar()
        self._crudos.clear()

    def mostrar(self, memoria: Memoria) -> None:
        if memoria is not self._memoria:   # programa nuevo o reiniciado
            self.limpiar()
            self._memoria = memoria
        for direccion, valor in memoria.palabras(0, memoria.ultima_direccion):
            if self._crudos.get(direccion) != valor:
                self._crudos[direccion] = valor
                self._poner(str(direccion), (f"0x{direccion:08x}", f"0x{valor:08x}", con_signo(valor)))
