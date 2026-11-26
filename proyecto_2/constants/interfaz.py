"""Paleta y tipografía de la interfaz (heredada del proyecto anterior)."""

FONDO = "#1A1A1A"
BLOQUE = "#3A3A3A"
BLOQUE_ACTIVO = "#4A6A4A"
BORDE = "#5A5A5A"
CABLE = "#4A4A4A"
RESALTADO = "#6ADA6A"
TEXTO = "#FFFFFF"
TEXTO_PUERTO = "#888888"

FUENTE_BLOQUE = ("Arial", 9, "bold")
FUENTE_PUERTO = ("Arial", 6)
TEXTO_SECUNDARIO = "#AAAAAA"
ERROR = "#E06060"
ETAPA_VACIA = "#2A2A2A"
CAMPO = "#252525"            # fondo del editor y de las tablas
SELECCION = "#3A5A7A"

FUENTE_TITULO = ("Arial", 13, "bold")
FUENTE_NORMAL = ("Arial", 10)
FUENTE_CODIGO = ("DejaVu Sans Mono", 10)

# Ventana principal
TITULO_VENTANA = "Simulador RISC-V RV32GC"
FRACCION_PANTALLA = 0.9      # la ventana ocupa este porcentaje de la pantalla
ANCHO_EDITOR = 48            # en caracteres
TIPOS_ARCHIVO = (("Ensamblador RISC-V", "*.s *.S *.asm"), ("Todos", "*"))

# Ejecución a ritmo (especificación 9b): milisegundos reales entre ciclos.
RITMO_MIN_MS = 20
RITMO_MAX_MS = 2000
RITMO_INICIAL_MS = 300

HISTORIAL_EJECUCIONES = 10   # x 2 procesadores = 20 filas (especificación, punto 6)
PS_POR_NS = 1000
CARPETA_EJEMPLOS = "ejemplos"                     # relativa a proyecto_2/
EJEMPLO_INICIAL = "ordenar_enteros_godbolt_O1.s"  # se abre al iniciar para probar rápido
