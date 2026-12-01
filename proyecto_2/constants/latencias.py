"""Latencia de cada elemento de hardware, en picosegundos (especificación, punto 10).

El periodo de reloj sale de aquí, no de un número fijo de ciclos:
  * uniciclo:   la ruta más lenta de todas las clases de instrucción.
  * multiciclo: la fase más lenta de la ruta de datos base; las unidades
                largas (mul/div y FPU) ocupan varios ciclos en EX.
  * segmentado: la etapa más lenta + el registro de segmentación.

Valores base: Patterson & Hennessy, "Computer Organization and Design,
RISC-V Edition", sección 4.6 (tiempos por unidad funcional).
PENDIENTE (tarea D7): justificar cada valor con el estado del arte.
"""

from constants.procesadores import ID, IF, MEM, WB

MEMORIA_INSTRUCCIONES = "memoria_instrucciones"
LECTURA_REGISTROS = "banco_registros_lectura"
ALU = "alu"
MUL_DIV = "mul_div"
FPU = "fpu"
MEMORIA_DATOS = "memoria_datos"
ESCRITURA_REGISTROS = "banco_registros_escritura"

LATENCIAS_PS = {
    MEMORIA_INSTRUCCIONES: 200,
    LECTURA_REGISTROS: 100,
    ALU: 200,
    # PROVISIONAL: igual a la ALU hasta tener la referencia del multiplicador/divisor (D7).
    MUL_DIV: 200,
    # PROVISIONAL: igual a la ALU hasta tener la referencia de la FPU (D7).
    FPU: 200,
    MEMORIA_DATOS: 200,
    ESCRITURA_REGISTROS: 100,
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
    "mul": MUL_DIV,
    "div": MUL_DIV,
    "load": ALU,
    "store": ALU,
    "branch": ALU,
    "jump": ALU,
    "fpu": FPU,
    "amo": ALU,      # la ALU calcula la dirección; la operación atómica ocurre en MEM
    "csr": ALU,
}

# No fijan el reloj multiciclo: si tardan más que el periodo, ocupan varios
# ciclos en EX, como en los procesadores multiciclo reales.
UNIDADES_LARGAS = (MUL_DIV, FPU)
