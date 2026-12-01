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
    ANCHO_COLUMNA_HISTORIAL,
    BLOQUE,
    BORDE,
    CAMPO,
    CARPETA_EJEMPLOS,
    EJEMPLO_INICIAL,
    ERROR,
    FONDO,
    FONDO_BARRA,
    FRACCION_PANTALLA,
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
    NOMBRES_EVENTO,
    TIEMPO_CIERRE_LISTAS_MS,
    TIPOS_ARCHIVO,
    TITULO_VENTANA,
)
from constants.procesadores import EVENTOS
from interfaz.editor_codigo import EditorCodigo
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

        self.raiz.columnconfigure(0, weight=1)
        self.raiz.rowconfigure(1, weight=1)
        self._crear_controles()
        # Pestañas: los dos procesadores a todo el ancho, y aparte el código y el historial.
        self.pestanas = ttk.Notebook(self.raiz)
        self.pestanas.grid(row=1, column=0, sticky="nsew")
        self.pestana_simulacion = tk.Frame(self.pestanas, bg=FONDO)
        self.pestana_codigo = tk.Frame(self.pestanas, bg=FONDO, padx=6, pady=6)
        self.pestanas.add(self.pestana_simulacion, text="Simulación")
        self.pestanas.add(self.pestana_codigo, text="Código e historial")
        # El modo (paso a paso, automático, completado) va a la derecha de las pestañas: en la barra no cabe.
        self.modo = tk.Label(self.raiz, bg=FONDO, fg=TEXTO_SECUNDARIO, font=FUENTE_PEQUENA)
        self.modo.place(in_=self.pestanas, relx=1.0, x=-8, y=4, anchor="ne")

        self.pestana_simulacion.columnconfigure((0, 1), weight=1, uniform="procesador")
        self.pestana_simulacion.rowconfigure(0, weight=1)
        nombres = list(self.sesion.catalogo)
        self.paneles = [PanelProcesador(self.pestana_simulacion, nombres, nombre) for nombre in nombres[:2]]
        for columna, panel in enumerate(self.paneles):
            panel.grid(row=0, column=columna, sticky="nsew")
            panel.selector.bind("<<ComboboxSelected>>", lambda _evento, p=panel: self._cambiar_procesador(p))

        self.pestana_codigo.columnconfigure(0, weight=3, uniform="codigo")
        self.pestana_codigo.columnconfigure(1, weight=2, uniform="codigo")
        self.pestana_codigo.rowconfigure(0, weight=1)
        self._crear_editor()
        self._crear_historial()
        self._historial_dibujado: tuple = ()
        self._ver_codigo_actual()
        self._habilitar_ejecucion(False)
        # Si la ventana pierde el foco (alt+tab) con una lista desplegable abierta, la lista
        # quedaba flotando encima de las otras aplicaciones.
        self.raiz.bind_all("<FocusOut>", lambda _evento: self.raiz.after(TIEMPO_CIERRE_LISTAS_MS,
                                                                         self._cerrar_listas_sin_foco))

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
        tk.Label(barra, text="Correr hasta el evento:", bg=FONDO_BARRA, fg=TEXTO_SECUNDARIO,
                 font=FUENTE_PEQUENA).pack(side="left", padx=(12, 2))
        self.evento = tk.StringVar(value=NOMBRES_EVENTO[EVENTOS[0]])
        self.selector_evento = ttk.Combobox(barra, textvariable=self.evento, state="readonly", width=23,
                                            values=[NOMBRES_EVENTO[evento] for evento in EVENTOS])
        self.selector_evento.pack(side="left", padx=2)
        hasta = ttk.Button(barra, text="Hasta evento", command=self._hasta_evento)
        hasta.pack(side="left", padx=2)
        reiniciar = ttk.Button(barra, text="Reiniciar", command=self._reiniciar)
        reiniciar.pack(side="left", padx=(12, 2))
        self._botones += [todo, hasta, reiniciar]

    def _crear_editor(self) -> None:
        marco = tk.Frame(self.pestana_codigo, bg=FONDO)
        marco.grid(row=0, column=0, sticky="nsew", padx=(0, 8))
        marco.rowconfigure(1, weight=1)
        marco.columnconfigure(0, weight=1)

        cabecera = tk.Frame(marco, bg=FONDO)
        cabecera.grid(row=0, column=0, sticky="ew", pady=(0, 4))
        self.titulo_codigo = tk.Label(cabecera, bg=FONDO, fg=TEXTO, font=FUENTE_NORMAL, anchor="w")
        self.titulo_codigo.pack(side="left")
        self.boton_codigo_actual = ttk.Button(cabecera, text="Volver al código actual",
                                              command=self._ver_codigo_actual)

        # El editor (lo que se ensambla) y el visor de una ejecución pasada ocupan el mismo lugar.
        self.cuadro_editor = EditorCodigo(marco)
        self.cuadro_editor.grid(row=1, column=0, sticky="nsew")
        self.visor = EditorCodigo(marco, solo_lectura=True)
        self.visor.grid(row=1, column=0, sticky="nsew")
        self.visor.grid_remove()
        self.editor = self.cuadro_editor.texto
        self.editor.tag_configure("error", background=ERROR)
        self.editor.bind("<<Modified>>", self._codigo_cambiado)

        self.mensaje = tk.Label(marco, bg=FONDO, fg=ERROR, font=FUENTE_NORMAL, anchor="w", justify="left")
        self.mensaje.grid(row=2, column=0, sticky="ew")
        marco.bind("<Configure>", lambda evento: self.mensaje.config(wraplength=evento.width))

    def _codigo_cambiado(self, _evento=None) -> None:
        if not self.editor.edit_modified():
            return
        self.editor.edit_modified(False)
        self.cuadro_editor.dibujar_numeros()
        if self.sesion.cargada and not self._poniendo_codigo:
            self.mensaje.config(text="El código cambió: presione «Ensamblar y cargar» para simularlo.",
                                fg=TEXTO_SECUNDARIO)

    def _crear_historial(self) -> None:
        marco = tk.Frame(self.pestana_codigo, bg=FONDO)
        marco.grid(row=0, column=1, sticky="nsew")
        marco.rowconfigure(1, weight=1)
        marco.columnconfigure(0, weight=1)
        tk.Label(marco, text="Historial (últimas ejecuciones) · elija una para ver su código",
                 bg=FONDO, fg=TEXTO, font=FUENTE_NORMAL, anchor="w").grid(row=0, column=0, sticky="ew",
                                                                         pady=(0, 4))
        columnas = ("#", "Procesador", "Ciclos", "Instrucciones", "CPI", "Tiempo")
        self.historial = ttk.Treeview(marco, columns=columnas, show="headings", selectmode="browse")
        for columna in columnas:
            self.historial.heading(columna, text=columna)
            self.historial.column(columna, width=ANCHO_COLUMNA_HISTORIAL.get(columna, 90), anchor="e")
        self.historial.grid(row=1, column=0, sticky="nsew")
        self.historial.bind("<<TreeviewSelect>>", self._ver_ejecucion)

    def _ver_codigo_actual(self) -> None:
        self.historial.selection_remove(self.historial.selection())
        self.visor.grid_remove()
        self.cuadro_editor.grid()
        self.boton_codigo_actual.pack_forget()
        self.titulo_codigo.config(text="Código actual (el que se ensambla y corre)")

    def _ver_ejecucion(self, _evento=None) -> None:
        seleccion = self.historial.selection()
        if not seleccion:
            return
        numero = int(seleccion[0].split("-")[0])
        ejecucion = self.sesion.historial[numero]
        procesadores = " y ".join(resumen.procesador for resumen in ejecucion.resumenes)
        self.titulo_codigo.config(text=f"Ejecución #{numero + 1}: {procesadores}")
        self.visor.poner(ejecucion.fuente)
        self.cuadro_editor.grid_remove()
        self.visor.grid()
        self.boton_codigo_actual.pack(side="right")

    def _cerrar_listas_sin_foco(self) -> None:
        try:
            con_foco = self.raiz.focus_get() is not None
        except (KeyError, tk.TclError):   # el foco está en la lista desplegable misma
            con_foco = True
        if con_foco:
            return
        for selector in (self.selector_evento, *(panel.selector for panel in self.paneles)):
            self.raiz.tk.call("ttk::combobox::Unpost", str(selector))

    # --- Acciones --------------------------------------------------------------

    def _poner_codigo(self, texto: str) -> None:
        self._poniendo_codigo = True
        self.cuadro_editor.poner(texto)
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
            self._ver_codigo_actual()
            self.pestanas.select(self.pestana_codigo)
            self.editor.tag_add("error", f"{error.numero_linea}.0", f"{error.numero_linea}.end")
            self.editor.see(f"{error.numero_linea}.0")
            self.mensaje.config(text=str(error), fg=ERROR)
            for panel in self.paneles:
                panel.limpiar()
            self._habilitar_ejecucion(False)
            return
        self._habilitar_ejecucion(True)
        self.pestanas.select(self.pestana_simulacion)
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
        nombre = self.evento.get()
        evento = next(clave for clave, texto in NOMBRES_EVENTO.items() if texto == nombre)
        if self._ejecutar(lambda: resultado.update(visto=self.sesion.ejecutar_hasta(evento))):
            if not resultado["visto"]:
                messagebox.showinfo("Hasta evento", f"El programa terminó sin '{nombre}'.",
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
        self._dibujar_historial()

    def _dibujar_historial(self) -> None:
        """Solo cuando entra una ejecución nueva, para no perder la fila elegida en cada ciclo."""
        dibujado = tuple(map(id, self.sesion.historial))
        if dibujado == self._historial_dibujado:
            return
        self._historial_dibujado = dibujado
        self._ver_codigo_actual()
        self.historial.delete(*self.historial.get_children())
        for numero, ejecucion in enumerate(self.sesion.historial):
            for columna, resumen in enumerate(ejecucion.resumenes):
                self.historial.insert("", "end", iid=f"{numero}-{columna}", values=(
                    numero + 1, resumen.procesador, resumen.ciclos, resumen.instrucciones,
                    f"{resumen.cpi:.2f}", f"{resumen.tiempo_ps / PS_POR_NS:,.1f} ns"))
