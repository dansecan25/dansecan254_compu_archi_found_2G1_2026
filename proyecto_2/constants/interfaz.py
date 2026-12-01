"""Paleta y tipografía de la interfaz.

Una sola paleta para toda la interfaz: la de Front/vista_uniciclo.py y
Front/vista_multiciclo.py del proyecto anterior (cada archivo tenía su copia).
"""

# Fondos
FONDO = "#1A1A1A"
FONDO_PANEL = "#222222"      # marcos del diagrama, registros y memoria
FONDO_BARRA = "#2A2A2A"      # barras de estado y de controles
CAMPO = "#252525"            # editor y tablas

# Bloques y cables del diagrama
BLOQUE = "#2E2E2E"
BLOQUE_ACTIVO = "#2D5A8A"
BORDE = "#3A3A3A"
CABLE = "#4A4A4A"
RESALTADO = "#5AADDD"        # borde de bloques activos, cables activos, valores destacados
CONTROL_GUIONES = (3, 3)     # líneas de señales de control

# Texto
TEXTO = "#DDDDDD"
TEXTO_ACTIVO = "#FFFFFF"
TEXTO_INACTIVO = "#777777"
TEXTO_SECUNDARIO = "#999999"
TEXTO_PUERTO = "#888888"
VERDE = "#5ACD8A"            # registros distintos de cero
NARANJA = "#E0934A"          # registro interno escrito en este ciclo
ERROR = "#E06060"
SELECCION = "#3A5A7A"

FUENTE_BLOQUE = ("Courier", 9)
FUENTE_BLOQUE_ACTIVO = ("Courier", 9, "bold")
FUENTE_PUERTO = ("Courier", 7)
FUENTE_PEQUENA = ("Courier", 8)
FUENTE_VALOR = ("Courier", 9, "bold")
FUENTE_MARCO = ("Courier", 9, "bold")
FUENTE_TITULO = ("Courier", 12, "bold")
FUENTE_NORMAL = ("Courier", 10)
FUENTE_CODIGO = ("DejaVu Sans Mono", 10)
FUENTE_TABLA = ("DejaVu Sans Mono", 9)
ALTO_FILA_TABLA = 17

# Ventana principal
TITULO_VENTANA = "Simulador RISC-V RV32GC"
FRACCION_PANTALLA = 0.92     # la ventana ocupa este porcentaje de la pantalla
ANCHO_EDITOR = 40            # en caracteres
ANCHO_NUMEROS_LINEA = 36     # en píxeles
TIPOS_ARCHIVO = (("Ensamblador RISC-V", "*.s *.S *.asm"), ("Todos", "*"))

# Ejecución a ritmo (especificación 9b): milisegundos reales entre ciclos.
RITMO_MIN_MS = 20
RITMO_MAX_MS = 2000
RITMO_INICIAL_MS = 300
TIEMPO_CIERRE_LISTAS_MS = 100   # espera tras perder el foco antes de cerrar listas abiertas

ANCHO_COLUMNA_HISTORIAL = {"#": 40, "Procesador": 230}   # el resto, 90 px
MARGENES_PANEL = 28          # px de pady entre las filas de una columna de procesador
HISTORIAL_EJECUCIONES = 10   # x 2 procesadores = 20 filas (especificación, punto 6)
PS_POR_NS = 1000
CARPETA_EJEMPLOS = "ejemplos"                     # relativa a proyecto_2/
EJEMPLO_INICIAL = "ordenar_enteros_godbolt_O1.s"  # se abre al iniciar para probar rápido

# Cómo se llama cada evento en pantalla (hazard y forwarding como en clase).
NOMBRES_EVENTO = {
    "riesgo_datos": "Data hazard",
    "riesgo_control": "Control hazard (salto)",
    "salto_tomado": "Salto tomado",
    "salto_no_tomado": "Salto no tomado",
    "stall": "Stall (burbuja)",
    "flush": "Flush (descarta IF e ID)",
    "adelantamiento": "Forwarding",
}
