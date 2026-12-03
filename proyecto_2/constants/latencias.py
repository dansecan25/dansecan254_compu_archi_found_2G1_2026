"""Latencia de cada elemento de hardware, en picosegundos (especificación, punto 10).

El periodo de reloj de cada procesador sale de aquí (simulador/nucleo/temporizacion.py):
  * uniciclo:   la ruta más lenta de todas las clases de instrucción.
  * multiciclo: la fase más lenta de la ruta de datos base; las unidades
                largas (multiplicador, divisor y FPU) ocupan varios ciclos en EX.
  * segmentado: la etapa más lenta de la ruta base, más el mux de forwarding
                si lo tiene; las unidades largas también ocupan varios ciclos en EX.

Ruta de datos base: Patterson & Hennessy, "Computer Organization and Design,
RISC-V Edition", sección 4.6 (tiempos por unidad funcional).

Unidades largas: la latencia se expresa como "cuántas veces una operación de ALU"
tarda en un procesador real (tablas de latencia de Intel y de Agner Fog: una suma
entera tarda 1 ciclo; ver JUSTIFICACION_LATENCIAS.md), multiplicado por la ALU de aquí.
"""

from constants.procesadores import ID, IF, MEM, WB

# --- Ruta de datos base (Patterson & Hennessy, sección 4.6) -------------------
LATENCIA_MEMORIA_INSTRUCCIONES_PS = 200
LATENCIA_LECTURA_BANCO_REGISTROS_PS = 100
LATENCIA_ALU_PS = 200
LATENCIA_MEMORIA_DATOS_PS = 200
LATENCIA_ESCRITURA_BANCO_REGISTROS_PS = 100

# --- Unidades largas: veces que tardan lo de una suma entera de ALU -----------
VECES_ALU_MULTIPLICACION_ENTERA = 3     # mul, mulh...: 3 ciclos contra 1 de la suma
VECES_ALU_DIVISION_ENTERA = 12          # div, rem...: divisor iterativo, ~12 ciclos
VECES_ALU_OPERACION_FLOTANTE = 4        # fadd, fmul, fmadd...: 4 ciclos

LATENCIA_MULTIPLICADOR_PS = VECES_ALU_MULTIPLICACION_ENTERA * LATENCIA_ALU_PS      # 600 ps
LATENCIA_DIVISOR_PS = VECES_ALU_DIVISION_ENTERA * LATENCIA_ALU_PS                  # 2400 ps
LATENCIA_FPU_PS = VECES_ALU_OPERACION_FLOTANTE * LATENCIA_ALU_PS                   # 800 ps

# --- Forwarding: el mux de 3 entradas que se pone delante de cada operando de EX -
# Dos niveles de compuertas. Con la ALU de 32 bits como ~16 niveles en 200 ps,
# cada nivel son ~12.5 ps: el mux suma 25 ps a EX y alarga el reloj del segmentado
# con forwarding respecto al de stalls (especificación, punto 10).
NIVELES_DE_COMPUERTA_ALU = 16
NIVELES_DE_COMPUERTA_MUX_FORWARDING = 2
LATENCIA_MUX_FORWARDING_PS = (LATENCIA_ALU_PS * NIVELES_DE_COMPUERTA_MUX_FORWARDING
                              // NIVELES_DE_COMPUERTA_ALU)                       # 25 ps

# --- Nombres de los elementos y tabla que usa el simulador --------------------
MEMORIA_INSTRUCCIONES = "memoria_instrucciones"
LECTURA_REGISTROS = "banco_registros_lectura"
ALU = "alu"
MULTIPLICADOR = "multiplicador"
DIVISOR = "divisor"
FPU = "fpu"
MEMORIA_DATOS = "memoria_datos"
ESCRITURA_REGISTROS = "banco_registros_escritura"

LATENCIAS_PS = {
    MEMORIA_INSTRUCCIONES: LATENCIA_MEMORIA_INSTRUCCIONES_PS,
    LECTURA_REGISTROS: LATENCIA_LECTURA_BANCO_REGISTROS_PS,
    ALU: LATENCIA_ALU_PS,
    MULTIPLICADOR: LATENCIA_MULTIPLICADOR_PS,
    DIVISOR: LATENCIA_DIVISOR_PS,
    FPU: LATENCIA_FPU_PS,
    MEMORIA_DATOS: LATENCIA_MEMORIA_DATOS_PS,
    ESCRITURA_REGISTROS: LATENCIA_ESCRITURA_BANCO_REGISTROS_PS,
}

# Elemento de hardware que determina la duración de cada fase.
ELEMENTO_POR_FASE = {
    IF: MEMORIA_INSTRUCCIONES,
    ID: LECTURA_REGISTROS,
    MEM: MEMORIA_DATOS,
    WB: ESCRITURA_REGISTROS,
}

ELEMENTO_EX_POR_CLASE = {
    "alu": ALU,
    "mul": MULTIPLICADOR,
    "div": DIVISOR,
    "load": ALU,
    "store": ALU,
    "branch": ALU,
    "jump": ALU,
    "fpu": FPU,
    "amo": ALU,      # la ALU calcula la dirección; la operación atómica ocurre en MEM
    "csr": ALU,
}

# No fijan el reloj multiciclo ni el segmentado: ocupan varios ciclos en EX,
# como en los procesadores reales. Sí alargan el reloj uniciclo.
UNIDADES_LARGAS = (MULTIPLICADOR, DIVISOR, FPU)
