"""Bloques y cables para dibujar rutas de datos en un tk.Canvas.

Migrado de proyecto_2/Front/processor_components.py (semestre anterior).
Lo usan los diagramas de los cuatro procesadores; cada bloque se puede
resaltar cuando está activo en el ciclo actual (especificación, punto 4).
"""

import tkinter as tk

from constants.interfaz import (
    BLOQUE,
    BLOQUE_ACTIVO,
    BORDE,
    CABLE,
    FUENTE_BLOQUE,
    FUENTE_PUERTO,
    RESALTADO,
    TEXTO,
    TEXTO_PUERTO,
)

Punto = tuple[int, int]


class Cable:
    def __init__(self, canvas: tk.Canvas, puntos: list[Punto], nombre: str = "", ancho: int = 2):
        self.canvas = canvas
        self.ancho = ancho
        self.ids = [
            canvas.create_line(*puntos[i], *puntos[i + 1], fill=CABLE, width=ancho, tags=("cable", nombre))
            for i in range(len(puntos) - 1)
        ]

    def activar(self, activo: bool) -> None:
        for id_linea in self.ids:
            self.canvas.itemconfig(id_linea, fill=RESALTADO if activo else CABLE,
                                   width=self.ancho + 1 if activo else self.ancho)


class Bloque:
    """Rectángulo con etiqueta; las subclases cambian la forma en _dibujar()."""

    def __init__(self, canvas: tk.Canvas, x: int, y: int, ancho: int, alto: int, etiqueta: str):
        self.canvas = canvas
        self.x, self.y, self.ancho, self.alto = x, y, ancho, alto
        self.etiqueta = etiqueta
        self.id_forma = self._dibujar()
        canvas.create_text(x + ancho // 2, y + alto // 2, text=etiqueta, fill=TEXTO,
                           font=FUENTE_BLOQUE, justify="center")

    def _dibujar(self) -> int:
        return self.canvas.create_rectangle(self.x, self.y, self.x + self.ancho, self.y + self.alto,
                                            fill=BLOQUE, outline=BORDE, width=2)

    def activar(self, activo: bool) -> None:
        self.canvas.itemconfig(self.id_forma, fill=BLOQUE_ACTIVO if activo else BLOQUE,
                               outline=RESALTADO if activo else BORDE)

    def puerto(self, lado: str) -> Punto:
        """Punto de conexión: 'arriba', 'abajo', 'izquierda' o 'derecha'."""
        cx, cy = self.x + self.ancho // 2, self.y + self.alto // 2
        return {
            "arriba": (cx, self.y),
            "abajo": (cx, self.y + self.alto),
            "izquierda": (self.x, cy),
            "derecha": (self.x + self.ancho, cy),
        }[lado]

    def _etiquetar_puerto(self, x: int, y: int, texto: str) -> None:
        self.canvas.create_text(x, y, text=texto, fill=TEXTO_PUERTO, font=FUENTE_PUERTO)


class ALU(Bloque):
    def __init__(self, canvas, x, y, ancho=80, alto=100, etiqueta="ALU"):
        super().__init__(canvas, x, y, ancho, alto, etiqueta)

    def _dibujar(self) -> int:
        sangria = 15
        return self.canvas.create_polygon(
            self.x + sangria, self.y, self.x + self.ancho - sangria, self.y,
            self.x + self.ancho, self.y + self.alto, self.x, self.y + self.alto,
            fill=BLOQUE, outline=BORDE, width=2)


class Multiplexor(Bloque):
    def __init__(self, canvas, x, y, ancho=30, alto=60, entradas=2):
        self.entradas = entradas
        super().__init__(canvas, x, y, ancho, alto, "M\nU\nX")

    def _dibujar(self) -> int:
        return self.canvas.create_polygon(
            self.x, self.y + self.alto // 4, self.x + self.ancho, self.y,
            self.x + self.ancho, self.y + self.alto, self.x, self.y + 3 * self.alto // 4,
            fill=BLOQUE, outline=BORDE, width=2)

    def entrada(self, indice: int) -> Punto:
        separacion = self.alto / (self.entradas + 1)
        return self.x, int(self.y + separacion * (indice + 1))


class Sumador(Bloque):
    def __init__(self, canvas, x, y, tamano=40):
        super().__init__(canvas, x, y, tamano, tamano, "+")

    def _dibujar(self) -> int:
        return self.canvas.create_oval(self.x, self.y, self.x + self.ancho, self.y + self.alto,
                                       fill=BLOQUE, outline=BORDE, width=2)


class BloqueBancoRegistros(Bloque):
    PUERTOS = {"RR1": 25, "RR2": 45, "WR": 85, "WD": 105}

    def __init__(self, canvas, x, y, ancho=100, alto=120):
        super().__init__(canvas, x, y, ancho, alto, "Banco de\nregistros")
        for nombre, dy in self.PUERTOS.items():
            self._etiquetar_puerto(x - 15, y + dy, nombre)
        self._etiquetar_puerto(x + ancho + 15, y + 25, "RD1")
        self._etiquetar_puerto(x + ancho + 15, y + 45, "RD2")

    def puerto(self, lado: str) -> Punto:
        if lado in self.PUERTOS:
            return self.x, self.y + self.PUERTOS[lado]
        if lado in ("RD1", "RD2"):
            return self.x + self.ancho, self.y + (25 if lado == "RD1" else 45)
        return super().puerto(lado)


class BloqueMemoria(Bloque):
    def __init__(self, canvas, x, y, ancho=100, alto=120, etiqueta="Memoria"):
        super().__init__(canvas, x, y, ancho, alto, etiqueta)


class RegistroSegmentacion(Bloque):
    """Registro entre etapas (IF/ID, ID/EX, EX/MEM, MEM/WB) con símbolo de reloj."""

    def __init__(self, canvas, x, y, ancho=20, alto=300, nombre="IF/ID"):
        super().__init__(canvas, x, y, ancho, alto, nombre)
        cx, base = x + ancho // 2, y + alto - 15
        canvas.create_polygon(cx - 5, base, cx + 5, base, cx, base - 8, fill=TEXTO_PUERTO, outline=BORDE)


def ruta_ortogonal(inicio: Punto, fin: Punto, horizontal_primero: bool = True) -> list[Punto]:
    """Ruta en ángulo recto entre dos puertos."""
    esquina = (fin[0], inicio[1]) if horizontal_primero else (inicio[0], fin[1])
    return [inicio, esquina, fin]
