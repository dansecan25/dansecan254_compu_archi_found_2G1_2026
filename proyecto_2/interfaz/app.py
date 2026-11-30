"""Ventana principal (tareas D10 y D11).

Migra la idea de proyecto_2/Front/mainMenu.py (editor + selector de dos
procesadores + paleta oscura) sin sus problemas: allá la simulación corría
entera al compilar, escribía logs y la ventana los releía; los únicos modos
eran "todo" y el editor perdía los números de línea de los errores. Aquí la
ventana maneja una Sesion y dibuja las Instantanea ciclo a ciclo, con los
tres modos de la especificación (punto 9) más "hasta evento".
"""

import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

from constants.interfaz import (
    ANCHO_EDITOR,
    ANCHO_NUMEROS_LINEA,
    BLOQUE,
    BORDE,
    CAMPO,
    CARPETA_EJEMPLOS,
    EJEMPLO_INICIAL,
    ERROR,
    FONDO,
    FONDO_BARRA,
    FRACCION_PANTALLA,
    FUENTE_CODIGO,
    FUENTE_MARCO,
    FUENTE_NORMAL,
    FUENTE_PEQUENA,
    FUENTE_TABLA,
    ALTO_FILA_TABLA,
    PS_POR_NS,
    RESALTADO,
    RITMO_INICIAL_MS,
    RITMO_MAX_MS,
    RITMO_MIN_MS,
    SELECCION,
    TEXTO,
    TEXTO_SECUNDARIO,
    TIPOS_ARCHIVO,
    TITULO_VENTANA,
)
from constants.procesadores import EVENTOS
from interfaz.panel_procesador import PanelProcesador
from interfaz.sesion import Sesion
from simulador.isa.errores import ErrorEnsamblador
from simulador.nucleo.memoria import ErrorMemoria

EJEMPLOS = Path(__file__).resolve().parent.parent / CARPETA_EJEMPLOS
# Errores de ejecución que se muestran al usuario en vez de cerrar la ventana.
ERRORES_DE_EJECUCION = (RuntimeError, ErrorMemoria, NotImplementedError)


def aplicar_estilo(raiz: tk.Tk) -> None:
    estilo = ttk.Style(raiz)
    estilo.theme_use("clam")
    estilo.configure(".", background=FONDO, foreground=TEXTO, fieldbackground=CAMPO, font=FUENTE_NORMAL)
    estilo.configure("TButton", background=BLOQUE, padding=(8, 3), lightcolor=BLOQUE, darkcolor=BLOQUE,
                     bordercolor=BORDE)
    estilo.map("TButton", background=[("active", SELECCION), ("disabled", FONDO)])
    estilo.configure("Treeview", background=CAMPO, fieldbackground=CAMPO, foreground=TEXTO,
                     font=FUENTE_TABLA, rowheight=ALTO_FILA_TABLA)
    estilo.configure("Treeview.Heading", background=BLOQUE, foreground=TEXTO, relief="flat", font=FUENTE_MARCO,
                     lightcolor=BLOQUE, darkcolor=BLOQUE, bordercolor=BORDE)
    estilo.map("Treeview.Heading", background=[("active", SELECCION)])
    estilo.map("Treeview", background=[("selected", SELECCION)])
    estilo.configure("TCheckbutton", background=FONDO_BARRA, foreground=TEXTO, font=FUENTE_PEQUENA,
                     indicatorbackground=CAMPO, indicatorforeground=TEXTO)
    estilo.map("TCheckbutton", background=[("active", FONDO_BARRA)],
               indicatorbackground=[("selected", SELECCION)])
    estilo.configure("TNotebook", background=FONDO)
    estilo.configure("TNotebook.Tab", background=BLOQUE, foreground=TEXTO, padding=(10, 3))
    estilo.map("TNotebook.Tab", background=[("selected", SELECCION)])
    estilo.configure("TCombobox", fieldbackground=CAMPO, background=BLOQUE, foreground=TEXTO,
                     arrowcolor=TEXTO, bordercolor=BORDE, lightcolor=BLOQUE, darkcolor=BLOQUE)
    estilo.map("TCombobox", fieldbackground=[("readonly", CAMPO)], foreground=[("readonly", TEXTO)],
               selectbackground=[("readonly", CAMPO)], selectforeground=[("readonly", RESALTADO)])
    raiz.option_add("*TCombobox*Listbox.background", CAMPO)
    raiz.option_add("*TCombobox*Listbox.foreground", TEXTO)


class App:
    def __init__(self):
        self.raiz = tk.Tk()
        self.raiz.title(TITULO_VENTANA)
        self.raiz.configure(bg=FONDO)
        ancho = int(self.raiz.winfo_screenwidth() * FRACCION_PANTALLA)
        alto = int(self.raiz.winfo_screenheight() * FRACCION_PANTALLA)
        self.raiz.geometry(f"{ancho}x{alto}+20+20")
        aplicar_estilo(self.raiz)

        self.sesion = Sesion()
        self._ritmo_id: str | None = None
        self._automatico = False
        self._poniendo_codigo = False

        self.raiz.columnconfigure((1, 2), weight=1, uniform="procesador")
        self.raiz.rowconfigure(1, weight=1)
        self._crear_controles()
        self._crear_editor()
        nombres = list(self.sesion.catalogo)
        self.paneles = [PanelProcesador(self.raiz, nombres, nombre) for nombre in nombres[:2]]
        for columna, panel in enumerate(self.paneles, start=1):
            panel.grid(row=1, column=columna, sticky="nsew")
            panel.selector.bind("<<ComboboxSelected>>", lambda _evento, p=panel: self._cambiar_procesador(p))
        self._crear_historial()
        self._habilitar_ejecucion(False)

        inicial = EJEMPLOS / EJEMPLO_INICIAL
        if inicial.exists():
            self._poner_codigo(inicial.read_text())

    def iniciar(self) -> None:
        self.raiz.mainloop()

    # --- Construcción ----------------------------------------------------------

    def _crear_controles(self) -> None:
        barra = tk.Frame(self.raiz, bg=FONDO_BARRA, pady=5, padx=6)
        barra.grid(row=0, column=0, columnspan=3, sticky="ew")
        ttk.Button(barra, text="Abrir .s", command=self._abrir).pack(side="left")
        ttk.Button(barra, text="Ensamblar y cargar", command=self._cargar).pack(side="left", padx=(4, 4))
        # Extensión C: clang con rv32gc comprime lo que puede; se puede apagar para ver todo en 32 bits.
        self.comprimir = tk.BooleanVar(value=True)
        ttk.Checkbutton(barra, text="Comprimir (C)", variable=self.comprimir,
                        command=self._cargar_si_hay_programa).pack(side="left", padx=(4, 16))

        self._botones = [
            ttk.Button(barra, text="◀ Atrás", command=self._retroceder),
            ttk.Button(barra, text="Paso ▶", command=lambda: self._ejecutar(self.sesion.paso)),
            ttk.Button(barra, text="A ritmo", command=self._alternar_ritmo),
        ]
        for boton in self._botones:
            boton.pack(side="left", padx=2)
        self.boton_ritmo = self._botones[-1]
        valor_ritmo = tk.Label(barra, bg=FONDO_BARRA, fg=TEXTO, font=FUENTE_PEQUENA, width=16, anchor="w")
        self.ritmo = tk.Scale(barra, from_=RITMO_MIN_MS, to=RITMO_MAX_MS, orient="horizontal",
                              length=140, showvalue=False, bg=FONDO_BARRA, highlightthickness=0,
                              troughcolor=CAMPO,
                              command=lambda ms: valor_ritmo.config(text=f"{ms} ms por ciclo"))
        self.ritmo.set(RITMO_INICIAL_MS)
        self.ritmo.pack(side="left", padx=(4, 0))
        valor_ritmo.pack(side="left")

        todo = ttk.Button(barra, text="Todo", command=lambda: self._ejecutar(self.sesion.ejecutar_todo))
        todo.pack(side="left", padx=(12, 2))
        self.evento = tk.StringVar(value=EVENTOS[0])
        ttk.Combobox(barra, textvariable=self.evento, values=EVENTOS, state="readonly",
                     width=16).pack(side="left", padx=(12, 2))
        hasta = ttk.Button(barra, text="Hasta evento", command=self._hasta_evento)
        hasta.pack(side="left", padx=2)
        reiniciar = ttk.Button(barra, text="Reiniciar", command=self._reiniciar)
        reiniciar.pack(side="left", padx=(12, 2))
        self._botones += [todo, hasta, reiniciar]
        self.modo = tk.Label(barra, bg=FONDO_BARRA, fg=TEXTO_SECUNDARIO, font=FUENTE_PEQUENA)
        self.modo.pack(side="left", padx=14)

    def _crear_editor(self) -> None:
        marco = tk.Frame(self.raiz, bg=FONDO, padx=6)
        marco.grid(row=1, column=0, rowspan=2, sticky="nsew")
        marco.rowconfigure(0, weight=1)
        self.editor = tk.Text(marco, width=ANCHO_EDITOR, bg=CAMPO, fg=TEXTO, insertbackground=TEXTO,
                              font=FUENTE_CODIGO, undo=True, wrap="none")
        # Números de línea: los errores del ensamblador se reportan por línea.
        self.numeros = tk.Canvas(marco, width=ANCHO_NUMEROS_LINEA, bg=FONDO_BARRA, highlightthickness=0)
        barra = ttk.Scrollbar(marco, orient="vertical", command=self.editor.yview)

        def desplazar(*posicion):
            barra.set(*posicion)
            self._dibujar_numeros()

        self.editor.configure(yscrollcommand=desplazar)
        self.numeros.grid(row=0, column=0, sticky="ns")
        self.editor.grid(row=0, column=1, sticky="nsew")
        barra.grid(row=0, column=2, sticky="ns")
        marco.columnconfigure(1, weight=1)
        self.editor.tag_configure("error", background=ERROR)
        self.editor.bind("<<Modified>>", self._codigo_cambiado)
        self.editor.bind("<Configure>", lambda _evento: self._dibujar_numeros())
        self.mensaje = tk.Label(marco, bg=FONDO, fg=ERROR, font=FUENTE_NORMAL, anchor="w",
                                justify="left", wraplength=ANCHO_EDITOR * 8)
        self.mensaje.grid(row=1, column=0, columnspan=3, sticky="ew")

    def _dibujar_numeros(self) -> None:
        self.numeros.delete("all")
        indice = self.editor.index("@0,0")
        while (linea := self.editor.dlineinfo(indice)) is not None:
            numero = indice.split(".")[0]
            self.numeros.create_text(ANCHO_NUMEROS_LINEA - 4, linea[1], anchor="ne", text=numero,
                                     fill=TEXTO_SECUNDARIO, font=FUENTE_CODIGO)
            indice = self.editor.index(f"{indice}+1line")
            if self.editor.compare(indice, ">=", "end"):
                break

    def _codigo_cambiado(self, _evento=None) -> None:
        if not self.editor.edit_modified():
            return
        self.editor.edit_modified(False)
        self._dibujar_numeros()
        if self.sesion.cargada and not self._poniendo_codigo:
            self.mensaje.config(text="El código cambió: presione «Ensamblar y cargar» para simularlo.",
                                fg=TEXTO_SECUNDARIO)

    def _crear_historial(self) -> None:
        marco = tk.Frame(self.raiz, bg=FONDO, padx=6, pady=6)
        marco.grid(row=2, column=1, columnspan=2, sticky="ew")
        tk.Label(marco, text="Historial (últimas ejecuciones)", bg=FONDO, fg=TEXTO,
                 font=FUENTE_NORMAL).pack(anchor="w")
        columnas = ("#", "Procesador", "Ciclos", "Instrucciones", "CPI", "Tiempo")
        self.historial = ttk.Treeview(marco, columns=columnas, show="headings", height=3)
        for columna in columnas:
            self.historial.heading(columna, text=columna)
            self.historial.column(columna, width=110, anchor="e")
        self.historial.pack(fill="x")

    # --- Acciones --------------------------------------------------------------

    def _poner_codigo(self, texto: str) -> None:
        self._poniendo_codigo = True
        self.editor.delete("1.0", "end")
        self.editor.insert("1.0", texto)
        self.editor.update_idletasks()
        self._codigo_cambiado()
        self._poniendo_codigo = False

    def _abrir(self) -> None:
        ruta = filedialog.askopenfilename(initialdir=EJEMPLOS, filetypes=TIPOS_ARCHIVO)
        if ruta:
            self._poner_codigo(Path(ruta).read_text())
            self._cargar()

    def _cargar_si_hay_programa(self) -> None:
        if self.sesion.cargada:
            self._cargar()

    def _cambiar_procesador(self, panel: PanelProcesador) -> None:
        panel.cambiar_vista()
        self._cargar()

    def _cargar(self) -> None:
        self._detener_ritmo()
        self.editor.tag_remove("error", "1.0", "end")
        self.mensaje.config(text="")
        nombres = tuple(panel.nombre.get() for panel in self.paneles)
        try:
            self.sesion.cargar(self.editor.get("1.0", "end-1c"), nombres, self.comprimir.get())
        except ErrorEnsamblador as error:
            self.sesion.procesadores = []
            self.editor.tag_add("error", f"{error.numero_linea}.0", f"{error.numero_linea}.end")
            self.editor.see(f"{error.numero_linea}.0")
            self.mensaje.config(text=str(error), fg=ERROR)
            for panel in self.paneles:
                panel.limpiar()
            self._habilitar_ejecucion(False)
            return
        self._habilitar_ejecucion(True)
        self._refrescar()

    def _retroceder(self) -> None:
        self._detener_ritmo()
        self._ejecutar(self.sesion.retroceder)

    def _reiniciar(self) -> None:
        self._detener_ritmo()
        self.sesion.reiniciar()
        self._refrescar()

    def _ejecutar(self, accion) -> bool:
        """Corre una acción de la sesión y redibuja; False si hubo error de ejecución."""
        try:
            accion()
        except ERRORES_DE_EJECUCION as error:
            self._detener_ritmo()
            self._refrescar()
            messagebox.showerror("Error de ejecución", str(error), parent=self.raiz)
            return False
        self._refrescar()
        return True

    def _hasta_evento(self) -> None:
        resultado = {}
        evento = self.evento.get()
        if self._ejecutar(lambda: resultado.update(visto=self.sesion.ejecutar_hasta(evento))):
            if not resultado["visto"]:
                messagebox.showinfo("Hasta evento", f"El programa terminó sin '{evento}'.",
                                    parent=self.raiz)

    def _alternar_ritmo(self) -> None:
        if self._ritmo_id is None:
            self.boton_ritmo.config(text="Pausa")
            self._automatico = True
            self._tic()
        else:
            self._detener_ritmo()

    def _tic(self) -> None:
        if self.sesion.terminada or not self._ejecutar(self.sesion.paso):
            self._detener_ritmo()
            return
        self._ritmo_id = self.raiz.after(self.ritmo.get(), self._tic)

    def _detener_ritmo(self) -> None:
        if self._ritmo_id is not None:
            self.raiz.after_cancel(self._ritmo_id)
            self._ritmo_id = None
        self._automatico = False
        self.boton_ritmo.config(text="A ritmo")
        self._actualizar_modo()

    # --- Dibujo ----------------------------------------------------------------

    def _actualizar_modo(self) -> None:
        if not self.sesion.cargada:
            texto = ""
        elif self.sesion.terminada:
            texto = "Modo: completado ✓"
        elif self._automatico:
            texto = "Modo: automático"
        else:
            texto = "Modo: paso a paso"
        self.modo.config(text=texto)

    def _habilitar_ejecucion(self, habilitar: bool) -> None:
        for boton in self._botones:
            boton.state(["!disabled"] if habilitar else ["disabled"])

    def _refrescar(self) -> None:
        for panel, cpu, instantanea in zip(self.paneles, self.sesion.procesadores, self.sesion.instantaneas):
            panel.mostrar(cpu, instantanea)
        self._actualizar_modo()
        self.historial.delete(*self.historial.get_children())
        for numero, fila in enumerate(self.sesion.historial, start=1):
            for resumen in fila:
                self.historial.insert("", "end", values=(
                    numero, resumen.procesador, resumen.ciclos, resumen.instrucciones,
                    f"{resumen.cpi:.2f}", f"{resumen.tiempo_ps / PS_POR_NS:,.1f} ns"))
