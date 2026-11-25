"""Latencia de cada elemento de hardware, en picosegundos (especificación, punto 10).

El periodo de reloj sale de aquí, no de un número fijo de ciclos:
  * uniciclo:   suma de los elementos de la ruta más lenta (lw).
  * multiciclo: el elemento más lento de una fase.
  * segmentado: la etapa más lenta + el registro de segmentación.

Valores base: Patterson & Hennessy, "Computer Organization and Design,
RISC-V Edition", sección 4.6 (tabla de tiempos por unidad funcional).
PENDIENTE: justificar cada valor con el estado del arte y completar las
unidades de M, F, D y A antes de la defensa (ver docs/PLAN_DE_TRABAJO.md).
"""

LATENCIAS_PS = {
    "memoria_instrucciones": 200,
    "banco_registros_lectura": 100,
    "alu": 200,
    "memoria_datos": 200,
    "banco_registros_escritura": 100,
}
