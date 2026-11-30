"""Bloques y cables para dibujar rutas de datos en un tk.Canvas.

Migrado de proyecto_2/Front/processor_components.py (semestre anterior).
Lo usan los diagramas de los cuatro procesadores; cada bloque y cada cable
se puede resaltar cuando está activo en el ciclo actual (especificación, punto 4).
"""

import tkinter as tk

from constants.interfaz import (
    BLOQUE,
    BLOQUE_ACTIVO,
    BORDE,
    CABLE,
    FONDO_PANEL,
    FUENTE_BLOQUE,
    FUENTE_BLOQUE_ACTIVO,
    FUENTE_PUERTO,
    RESALTADO,
    TEXTO_ACTIVO,
    TEXTO_INACTIVO,
    TEXTO_PUERTO,
)

Punto = tuple[int, int]
FORMA_FLECHA = (5, 7, 3)
ANCHO_MINIMO = 1
TAMANO_LETRA_MINIMO = 6
ESCALA_MINIMA = 0.3       # aunque falte alto, el diagrama no se achica más que esto


class Cable:
    def __init__(self, canvas: tk.Canvas, puntos: list[Punto], ancho: int = 1,
                 guiones: tuple[int, int] | None = None, flecha: bool = True, suave: bool = False):
        self.canvas = canvas
        self.ancho = ancho
        opciones = {"arrow": tk.LAST, "arrowshape": FORMA_FLECHA} if flecha else {}
        if guiones:
            opciones["dash"] = guiones
        if suave:
            opciones["smooth"] = True
        self.id = canvas.create_line(*(c for p in puntos for c in p), fill=CABLE, width=ancho, **opciones)

    def activar(self, activo: bool) -> None:
        self.canvas.itemconfig(self.id, fill=RESALTADO if activo else CABLE,
                               width=self.ancho + 1 if activo else self.ancho)
        if not activo:
            # Al fondo: en tramos compartidos manda el cable activo, y los
            # bloques (dibujados después) siguen encima de todos los cables.
            self.canvas.tag_lower(self.id)


class Bloque:
    """Rectángulo con etiqueta; las subclases cambian la forma en _dibujar()."""

    def __init__(self, canvas: tk.Canvas, x: int, y: int, ancho: int, alto: int, etiqueta: str):
        self.canvas = canvas
        self.x, self.y, self.ancho, self.alto = x, y, ancho, alto
        self.etiqueta = etiqueta
        self.id_forma = self._dibujar()
        self.id_texto = self._rotular()

    def _dibujar(self) -> int:
        return self.canvas.create_rectangle(self.x, self.y, self.x + self.ancho, self.y + self.alto,
                                            fill=BLOQUE, outline=BORDE, width=1)

    def _rotular(self) -> int:
        return self.canvas.create_text(self.x + self.ancho // 2, self.y + self.alto // 2,
                                       text=self.etiqueta, fill=TEXTO_INACTIVO,
                                       font=FUENTE_BLOQUE, justify="center")

    def activar(self, activo: bool) -> None:
        self.canvas.itemconfig(self.id_forma, fill=BLOQUE_ACTIVO if activo else BLOQUE,
                               outline=RESALTADO if activo else BORDE, width=2 if activo else 1)
        self.canvas.itemconfig(self.id_texto, fill=TEXTO_ACTIVO if activo else TEXTO_INACTIVO,
                               font=FUENTE_BLOQUE_ACTIVO if activo else FUENTE_BLOQUE)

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
    """Forma clásica de la ALU: dos entradas a la izquierda (20 % y 80 % del alto), salida al centro."""

    def __init__(self, canvas, x, y, ancho=60, alto=80, etiqueta="ALU"):
        super().__init__(canvas, x, y, ancho, alto, etiqueta)

    def _dibujar(self) -> int:
        x, y, w, h = self.x, self.y, self.ancho, self.alto
        return self.canvas.create_polygon(
            x, y, x + w, y + h // 4, x + w, y + 3 * h // 4, x, y + h,
            x, y + 3 * h // 5, x + w // 4, y + h // 2, x, y + 2 * h // 5,
            fill=BLOQUE, outline=BORDE, width=1)

    def _rotular(self) -> int:
        return self.canvas.create_text(self.x + 3 * self.ancho // 5, self.y + self.alto // 2,
                                       text=self.etiqueta, fill=TEXTO_INACTIVO, font=FUENTE_BLOQUE)

    def entrada(self, indice: int) -> Punto:
        return self.x, self.y + (self.alto // 5 if indice == 0 else 4 * self.alto // 5)


class Multiplexor(Bloque):
    def __init__(self, canvas, x, y, ancho=20, alto=60, entradas=2):
        self.entradas = entradas
        super().__init__(canvas, x, y, ancho, alto, "M\nU\nX")

    def _dibujar(self) -> int:
        return self.canvas.create_polygon(
            self.x, self.y, self.x + self.ancho, self.y + self.alto // 4,
            self.x + self.ancho, self.y + 3 * self.alto // 4, self.x, self.y + self.alto,
            fill=BLOQUE, outline=BORDE, width=1)

    def _rotular(self) -> int:
        return self.canvas.create_text(self.x + self.ancho // 2, self.y + self.alto // 2,
                                       text=self.etiqueta, fill=TEXTO_INACTIVO, font=FUENTE_PUERTO)

    def entrada(self, indice: int) -> Punto:
        separacion = self.alto / (self.entradas + 1)
        return self.x, int(self.y + separacion * (indice + 1))


class Sumador(Bloque):
    def __init__(self, canvas, x, y, tamano=34):
        super().__init__(canvas, x, y, tamano, tamano, "+")

    def _dibujar(self) -> int:
        return self.canvas.create_oval(self.x, self.y, self.x + self.ancho, self.y + self.alto,
                                       fill=BLOQUE, outline=BORDE, width=1)


class BloqueBancoRegistros(Bloque):
    PUERTOS = {"RR1": 25, "RR2": 45, "WR": 85, "WD": 105}
    SALIDAS = {"RD1": 25, "RD2": 45}
    SANGRIA_ETIQUETA = 14

    def __init__(self, canvas, x, y, ancho=100, alto=120):
        super().__init__(canvas, x, y, ancho, alto, "Banco de\nregistros")
        for nombre, dy in self.PUERTOS.items():
            self._etiquetar_puerto(x + self.SANGRIA_ETIQUETA, y + dy, nombre)
        for nombre, dy in self.SALIDAS.items():
            self._etiquetar_puerto(x + ancho - self.SANGRIA_ETIQUETA, y + dy, nombre)

    def puerto(self, lado: str) -> Punto:
        if lado in self.PUERTOS:
            return self.x, self.y + self.PUERTOS[lado]
        if lado in self.SALIDAS:
            return self.x + self.ancho, self.y + self.SALIDAS[lado]
        return super().puerto(lado)


class BloqueMemoria(Bloque):
    def __init__(self, canvas, x, y, ancho=90, alto=100, etiqueta="Memoria"):
        super().__init__(canvas, x, y, ancho, alto, etiqueta)


class RegistroInterno(Bloque):
    """Registro angosto del multiciclo (IR, A, B, ALUOut, MDR), con su nombre afuera."""
    SEPARACION_ETIQUETA = 8

    def __init__(self, canvas, x, y, ancho, alto, nombre, etiqueta_abajo=False):
        self.etiqueta_abajo = etiqueta_abajo
        super().__init__(canvas, x, y, ancho, alto, nombre)
        cx, base = x + ancho // 2, y + alto - 2
        canvas.create_polygon(cx - 4, base, cx + 4, base, cx, base - 6, fill=TEXTO_PUERTO, outline=BORDE)

    def _rotular(self) -> int:
        y = (self.y + self.alto + self.SEPARACION_ETIQUETA if self.etiqueta_abajo
             else self.y - self.SEPARACION_ETIQUETA)
        return self.canvas.create_text(self.x + self.ancho // 2, y, text=self.etiqueta,
                                       fill=TEXTO_INACTIVO, font=FUENTE_PUERTO)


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


def repintar(widget: tk.Misc) -> None:
    """Pide a cada widget que se redibuje.

    Cuando un diagrama cambia de alto, tkinter mueve los widgets de abajo
    (métricas, registros) pero en X11 no siempre los vuelve a pintar: quedaban
    rectángulos negros. Reconfigurar el fondo con el mismo color los repinta.
    """
    for hijo in widget.winfo_children():
        try:
            hijo.configure(bg=hijo.cget("bg"))
        except tk.TclError:
            pass   # los ttk no tienen bg; sus hijos sí
        repintar(hijo)


class LienzoEscalable(tk.Canvas):
    """Canvas dibujado en coordenadas fijas (ANCHO x ALTO) que se escala al espacio disponible.

    Canvas.scale() mueve coordenadas pero no cambia el tamaño de letra ni el
    ancho de ajuste de los textos, que entonces se salían de sus bloques al
    achicarse la ventana. Aquí cada texto recuerda su letra base y se escala
    con el resto del dibujo.

    La escala la pone el ancho, salvo que limitar_alto() pida menos: entonces
    el dibujo queda centrado y deja lugar a lo que va debajo.
    """
    ANCHO = 100
    ALTO = 100

    def __init__(self, padre: tk.Misc, **opciones):
        # Ancho pedido mínimo: el lienzo toma el que le dé su contenedor y se escala.
        super().__init__(padre, width=ANCHO_MINIMO, height=self.ALTO, bg=FONDO_PANEL,
                         highlightthickness=0, **opciones)
        self._escala = 1.0
        self._desplazamiento = 0.0        # x del dibujo centrado
        self._ancho_disponible = 0
        self._alto_maximo: float | None = None
        self._textos: dict[int, dict] = {}   # id -> opciones base (font, width) sin escalar
        self.bind("<Configure>", self._ajustar)

    def _escalar(self, base: dict) -> dict:
        escaladas = {}
        if "font" in base:
            familia, tamano, *estilo = base["font"]
            escaladas["font"] = (familia, max(TAMANO_LETRA_MINIMO, round(tamano * self._escala)), *estilo)
        if "width" in base:
            escaladas["width"] = round(base["width"] * self._escala)
        return escaladas

    def create_text(self, *args, **opciones) -> int:
        base = {clave: opciones[clave] for clave in ("font", "width") if clave in opciones}
        identificador = super().create_text(*args, **{**opciones, **self._escalar(base)})
        if base:
            self._textos[identificador] = base
        return identificador

    def itemconfigure(self, item, cnf=None, **opciones):
        if item in self._textos and any(clave in opciones for clave in ("font", "width")):
            base = self._textos[item]
            base.update({clave: opciones[clave] for clave in ("font", "width") if clave in opciones})
            opciones.update(self._escalar(base))
        return super().itemconfigure(item, cnf, **opciones)

    itemconfig = itemconfigure

    def limitar_alto(self, alto: float | None) -> None:
        self._alto_maximo = alto
        self._redibujar()

    def _ajustar(self, evento: tk.Event) -> None:
        self._ancho_disponible = evento.width
        self._redibujar()

    def _redibujar(self) -> None:
        if self._ancho_disponible <= ANCHO_MINIMO:
            return
        escala = self._ancho_disponible / self.ANCHO
        if self._alto_maximo is not None:
            escala = max(ESCALA_MINIMA, min(escala, self._alto_maximo / self.ALTO))
        desplazamiento = (self._ancho_disponible - self.ANCHO * escala) / 2
        if abs(escala - self._escala) < 1e-3 and abs(desplazamiento - self._desplazamiento) < 1:
            return
        self.move("all", -self._desplazamiento, 0)
        self.scale("all", 0, 0, escala / self._escala, escala / self._escala)
        self.move("all", desplazamiento, 0)
        self._escala, self._desplazamiento = escala, desplazamiento
        for identificador, base in self._textos.items():
            super().itemconfigure(identificador, **self._escalar(base))
        alto = int(self.ALTO * escala)
        if alto != self.winfo_reqheight():
            self.configure(height=alto)
            _repintar_ventana_luego(self.winfo_toplevel())


def _repintar_ventana_luego(ventana: tk.Misc) -> None:
    """Un solo repintado aunque varios lienzos cambien de alto a la vez."""
    if getattr(ventana, "_repintado_pendiente", False):
        return
    ventana._repintado_pendiente = True

    def repintar_ahora():
        ventana._repintado_pendiente = False
        repintar(ventana)

    ventana.after_idle(repintar_ahora)
