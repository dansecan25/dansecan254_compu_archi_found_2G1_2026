"""Latencia de cada elemento de hardware, en picosegundos (especificación, punto 10).

El periodo de reloj sale de aquí, no de un número fijo de ciclos:
  * uniciclo:   la ruta más lenta de todas las clases de instrucción.
  * multiciclo: el elemento más lento de una fase.
  * segmentado: la etapa más lenta + el registro de segmentación.

Valores base: Patterson & Hennessy, "Computer Organization and Design,
RISC-V Edition", sección 4.6 (tiempos por unidad funcional).
PENDIENTE (tarea D7): justificar cada valor con el estado del arte.
"""

MEMORIA_INSTRUCCIONES = "memoria_instrucciones"
LECTURA_REGISTROS = "banco_registros_lectura"
ALU = "alu"
MUL_DIV = "mul_div"
MEMORIA_DATOS = "memoria_datos"
ESCRITURA_REGISTROS = "banco_registros_escritura"

LATENCIAS_PS = {
    MEMORIA_INSTRUCCIONES: 200,
    LECTURA_REGISTROS: 100,
    ALU: 200,
    # PROVISIONAL: igual a la ALU hasta tener la referencia del multiplicador/divisor (D7).
    MUL_DIV: 200,
    MEMORIA_DATOS: 200,
    ESCRITURA_REGISTROS: 100,
}

# Elementos en serie que recorre cada clase de instrucción (ruta crítica).
RUTA_POR_CLASE = {
    "alu":    (MEMORIA_INSTRUCCIONES, LECTURA_REGISTROS, ALU, ESCRITURA_REGISTROS),
    "mul":    (MEMORIA_INSTRUCCIONES, LECTURA_REGISTROS, MUL_DIV, ESCRITURA_REGISTROS),
    "div":    (MEMORIA_INSTRUCCIONES, LECTURA_REGISTROS, MUL_DIV, ESCRITURA_REGISTROS),
    "load":   (MEMORIA_INSTRUCCIONES, LECTURA_REGISTROS, ALU, MEMORIA_DATOS, ESCRITURA_REGISTROS),
    "store":  (MEMORIA_INSTRUCCIONES, LECTURA_REGISTROS, ALU, MEMORIA_DATOS),
    "branch": (MEMORIA_INSTRUCCIONES, LECTURA_REGISTROS, ALU),
    "jump":   (MEMORIA_INSTRUCCIONES, LECTURA_REGISTROS, ALU, ESCRITURA_REGISTROS),
    "system": (MEMORIA_INSTRUCCIONES, LECTURA_REGISTROS),
}
